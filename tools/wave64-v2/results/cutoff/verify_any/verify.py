#!/usr/bin/env python3
"""Offline exact verifier for s237-v1. No optimizer, external data or writes."""
import argparse
import hashlib
import json
import sys
from math import gcd, isqrt
from pathlib import Path


class Rejected(ValueError):
    """Input fails the protocol or a mathematical condition."""


def need(condition, message):
    if not condition:
        raise Rejected(message)


def unique_keys(items):
    obj = {}
    for name, value in items:
        need(name not in obj, "duplicate JSON key")
        obj[name] = value
    return obj


def forbid_number(_):
    raise Rejected("floats and non-finite numbers are forbidden")


def parse(blob):
    """Parse the actual bytes to catch duplicate keys also after unescaping."""
    return json.loads(blob.decode("utf-8"), object_pairs_hook=unique_keys,
                      parse_float=forbid_number, parse_constant=forbid_number)


def rows(n):
    """Return the ordered (x, is_prime(x)) rows, using only exact arithmetic."""
    high = (2 * n - 1) // 3
    live = bytearray([1]) * (high + 1)
    live[:2] = b"\0\0"
    for p in range(2, isqrt(high) + 1):
        if live[p]:
            live[p * p::p] = bytes(1 + (high - p * p) // p)
    # Reflection preserves the strict middle interval, so n-x <= high too.
    return [(x, bool(live[x])) for x in range(n // 3 + 1, high + 1)
            if live[n - x] and gcd(n, x) == 1]


def verify(cert, expected_n=None, expected_mode=None, max_n=None):
    """Return computed facts, or raise Rejected. Use parse() before calling."""
    need(type(cert) is dict, "certificate must be one JSON object")
    base = {"schema", "N", "mode", "status"}
    need(base <= set(cert), "missing header field")
    need(cert["schema"] == "s237-v1", "wrong schema")
    n, mode, status = cert["N"], cert["mode"], cert["status"]
    need(type(n) is int and n > 0 and n % 2 == 0, "N must be a positive even integer")
    need(mode in ("real", "integer"), "mode must be real or integer")
    need(expected_n is None or expected_n == n, "unexpected N")
    need(expected_mode is None or expected_mode == mode, "unexpected mode")
    if status == "unknown":
        raise Rejected("unknown is not a proof")
    need(status in ("proved", "no_pairs"), "unrecognized status")
    extra = {"D", "den", "weights", "dual"} if status == "proved" else set()
    need(set(cert) == base | extra, "unexpected or missing certificate field")
    need(max_n is None or n <= max_n, "local N budget exceeded, raise --max-n if appropriate")

    table = rows(n)
    primes = [x for x, good in table if good]
    report = {"schema": cert["schema"], "N": n, "mode": mode, "status": status,
              "rows": len(table), "prime_rows": len(primes)}
    if status == "no_pairs":
        need(not primes, "no_pairs contradicted by a prime row")
        # Unit weights are always feasible, including for an empty table.
        return dict(report, D=None, verified=True)

    need(primes, "no prime rows, a finite D is impossible")
    D, den, values, dual = (cert[k] for k in ("D", "den", "weights", "dual"))
    # For any prime row x, 2*x > 2*N/3, so the x-divisor row forces w_x=1.
    need(type(D) is int and 1 <= D <= primes[0], "invalid D or larger than first prime row")
    need(type(den) is int and den > 0, "den must be a positive integer")
    need(mode != "integer" or den == 1, "integer mode requires den=1")
    need(type(values) is list and len(values) == len(table), "wrong weights array length")
    delta = {}
    for (x, good), v in zip(table, values):
        need(type(v) is int and 0 <= v <= 2 * den, "bad weight numerator at x=%d" % x)
        need(not good or v == 0, "nonzero prime mass at x=%d" % x)
        delta[x] = v - den

    need(type(dual) is list and 1 <= len(dual) <= D, "bad dual array")
    coeff = {}
    previous = 0
    for pair in dual:
        need(type(pair) is list and len(pair) == 2, "expected a dual pair")
        d, a = pair
        need(type(d) is int and previous < d <= D, "dual indices must increase in [1,D]")
        need(type(a) is int and a != 0, "dual coefficients must be nonzero integers")
        coeff[d] = a
        previous = d
    need(previous == D, "last dual index must be D")

    z = dict.fromkeys(delta, 0)
    left, right = table[0][0], table[-1][0]
    for d in range(1, D + 1):
        deviation, alpha = 0, coeff.get(d, 0)
        for x in range(((left + d - 1) // d) * d, right + 1, d):
            if x in delta:
                deviation += delta[x]
                z[x] += alpha
        if d < D:
            need(deviation == 0, "witness violates divisor d=%d" % d)
        else:
            need(deviation != 0, "witness also works at D, separation impossible")

    prime_sum = sum(z[x] for x in primes)
    other_cost = sum(abs(z[x]) for x, good in table if not good)
    gap = prime_sum - other_cost
    need(gap > 0, "dual does not strictly separate")
    largest = max(z[x] for x in primes)
    # Every feasible w at D satisfies sum_P z_x*w_x >= gap. Thus P_w>=gap/largest.
    divisor = gcd(gap, largest)
    return dict(report, verified=True, D=D, checked_prefix=D - 1,
                real_cutoff=D, integer_cutoff=D if den == 1 else None,
                prime_sum=prime_sum, other_cost=other_cost, separation_gap=gap,
                prime_weight_lower=[gap // divisor, largest // divisor])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("file", metavar="FILE", help="UTF-8 JSON, or - for stdin")
    p.add_argument("--N", type=int, help="require this centre")
    p.add_argument("--mode", choices=("real", "integer"), help="require this mode")
    p.add_argument("--sha256", help="require this trusted SHA-256 of the exact file bytes")
    p.add_argument("--max-n", type=int, default=10_000_000, help="local resource limit")
    p.add_argument("--max-bytes", type=int, default=32 * 1024 * 1024, help="local resource limit")
    args = p.parse_args(argv)
    try:
        need(args.max_bytes > 0 and args.max_n > 0, "resource limits must be positive")
        if args.file == "-":
            blob = sys.stdin.buffer.read(args.max_bytes + 1)
        else:
            path = Path(args.file)
            need(path.is_file(), "expected a regular local file")
            with path.open("rb") as source:
                blob = source.read(args.max_bytes + 1)
        need(len(blob) <= args.max_bytes, "input budget exceeded, check --max-bytes")
        sha = hashlib.sha256(blob).hexdigest()
        if args.sha256 is not None:
            need(sha == args.sha256.lower(), "file digest mismatch")
        result = verify(parse(blob), args.N, args.mode, args.max_n)
        result["input_sha256"] = sha
        print(json.dumps(result, ensure_ascii=True, sort_keys=True))
        return 0
    except (OSError, ValueError, MemoryError, RecursionError, OverflowError) as e:
        print(json.dumps({"verified": False, "error": str(e) or type(e).__name__},
                         ensure_ascii=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
