"""Exact offline tests for rough-triples.md. Only prints the result."""
from array import array
from collections import Counter
from fractions import Fraction
from math import gcd, isqrt
import json


CENTERS = (
    8, 10, 12, 14, 16, 30, 42, 94, 98, 126, 128, 130, 194, 202, 206, 210,
    254, 256, 262, 510, 512, 1024, 1200, 2048, 2310, 4096, 8192, 16384,
    30030, 32768, 65536, 100000, 131072, 262144, 510510,
)


def root(n, k):
    """Floor of a positive integer root, including exact endpoints."""
    lo, hi = 0, 1 << ((n.bit_length() + k - 1) // k)
    while hi - lo > 1:
        mid = (hi + lo) // 2
        if mid**k <= n:
            lo = mid
        else:
            hi = mid
    return lo


def tables(limit):
    least = array("I", range(limit + 1))
    least[1] = limit + 1  # P^-(1) = infinity in all comparisons below.
    for p in range(2, isqrt(limit) + 1):
        if least[p] == p:
            for x in range(p * p, limit + 1, p):
                if least[x] == x:
                    least[x] = p
    mu = array("b", [1]) * (limit + 1)
    liouville = array("b", [1]) * (limit + 1)
    for x in range(2, limit + 1):
        p = least[x]
        u = x // p
        mu[x] = -mu[u] if u % p else 0
        liouville[x] = -liouville[u]
    return least, mu, liouville


def dyadic(a):
    return 1 << ((3 * a).bit_length() - 1)


def mask_count(n, j, z, first, last):
    """Independent progression sieve, without using the Mobius or least-factor tables."""
    keep = bytearray([1]) * (last - first + 1)

    def remove(r, modulus):
        i = (r - first) % modulus
        if i < len(keep):
            keep[i::modulus] = bytes((len(keep) - i + modulus - 1) // modulus)

    for p in (2, 3, 5, 7):
        if p <= z:
            remove(0, p)
            remove(n * pow(j, -1, p), p)
    # Taking every square also works. Composite squares add no new exclusions.
    for d in range(2, isqrt(last) + 1):
        remove(0, d * d)
    return sum(keep)


def fixed_weights(least, mu, liouville):
    count = total = 0
    witness = None
    for k in range(12, 22):
        n = 1 << k
        for z in (2, 3, 5, 7):
            for j in range(3, isqrt(isqrt(n)) + 1):
                if least[j] <= z:
                    continue
                first, last = (n + 3 * j - 1) // (3 * j), 2 * n // (3 * j)
                constant = two_args = one_arg = 0
                for c in range(first, last + 1):
                    a = n - j * c
                    if least[c] <= z or least[a] <= z:
                        continue
                    m = dyadic(a) - a
                    assert m == j * c
                    two_args += mu[m // j] * mu[c]
                    one_arg += liouville[m] * mu[c]
                    constant += mu[c]
                mass = mask_count(n, j, z, first, last)
                assert two_args == mass and one_arg == liouville[j] * mass
                count += 1
                total += mass
                if (k, z, j) == (21, 5, 11):
                    witness = [mass, one_arg, constant]
    assert (count, total, witness) == (222, 1042320, [6038, -6038, -20])
    return dict(rows=count, mass=total, k21_z5_j11=witness)


def probe(n, t, least, mu, liouville):
    """First enumerate (J,C), then scan m directly using a different support test."""
    z = root(n, t)
    q = n // 2
    test_quad = q % 4 == 3 and least[q] == q

    def quadratic(x):
        r = pow(x, (q - 1) // 2, q)
        assert r in (1, q - 1)
        return 1 if r == 1 else -1

    seen = set()
    rows, cells = Counter(), Counter()
    prime_mass = signed = quad = 0
    for j in range(root(n, 7) + 1, root(128 * n, 7) + 1):
        if least[j] != j:
            continue
        for c in range(n // (3 * j) + 1, (n - 1) // (2 * j) + 1):
            m = j * c
            a = n - m
            if least[c] <= j or least[a] <= z or not mu[c] * mu[a]:
                continue
            assert m not in seen and least[m] == j and gcd(j, c) == 1
            assert n < 3 * m and 2 * m < n and mu[m] == -mu[c]
            if (n & (n - 1)) == 0:
                assert liouville[dyadic(a) - a] * mu[c] == -1
            seen.add(m)
            prime_a = a > 1 and least[a] == a
            prime_mass += prime_a
            signed += mu[j] * mu[c] * mu[a]
            rows[j] += mu[a] * mu[c]
            cells[j, mu[a], prime_a] += mu[c]
            if test_quad:
                quad += quadratic(j) * quadratic(c) * quadratic(a)
    direct = {
        m for m in range(n // 3 + 1, (n - 1) // 2 + 1)
        if n < least[m]**7 <= 128 * n and mu[m] * mu[n - m] and least[n - m] > z
    }
    assert direct == seen
    assert sum(mu[m] * mu[n - m] for m in direct) == signed == -sum(rows.values())
    assert sum(least[n - m] == n - m for m in direct) == prime_mass
    w = sum(map(abs, rows.values()))
    u = sum(map(abs, cells.values()))
    assert abs(signed) <= w <= u <= len(seen)
    if test_quad:
        assert quad == -len(seen)
    ratio = str(Fraction(abs(signed), prime_mass)) if prime_mass else None
    return dict(N=n, z=z, B=len(seen), P=prime_mass, T=signed, W=w, U=u,
                ratio=ratio, quadratic=quad if test_quad else None)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O. Assertions are part of the tests.")
    tables_ = tables((2 << 21) // 3)
    report = {"fixed_weights": fixed_weights(*tables_)}
    for t in (2000, 14, 8):
        rows = [probe(n, t, *tables_) for n in CENTERS]
        empty = sum(row["P"] == 0 for row in rows)
        strict = sum(2 * abs(row["T"]) < row["P"] for row in rows)
        report[f"kappa=1/{t}"] = dict(
            samples=len(rows), no_denominator=empty,
            below_half=strict, other_defined=len(rows)-empty-strict,
            examples=[r for r in rows if r["N"] in (206, 1024, 2310, 16384, 510510)],
        )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
