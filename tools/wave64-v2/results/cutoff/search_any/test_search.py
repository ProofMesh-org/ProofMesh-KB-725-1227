#!/usr/bin/env python3
"""Offline regression. Independent checker is optional, never imported into search."""
import argparse
import itertools
import json
import math
from pathlib import Path
import runpy
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SOLVER = ROOT / "search.py"
GEN = runpy.run_path(str(SOLVER))["certificate"]
MODES = ("real", "integer")


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def prime(x):
    return x > 1 and all(x % i for i in range(2, math.isqrt(x) + 1))


def brute(n):
    t = [x for x in range(1, n) if n < 3*x < 2*n and math.gcd(x, n) == 1 and prime(n-x)]
    c = [x for x in t if not prime(x)]
    if len(c) == len(t):
        return None
    if len(c) > 9:
        return "large"
    # Each weight table first fails at one divisor. Maximize that first failure.
    ds = [d for d in range(1, n+1) if any(x % d == 0 for x in t)]
    b = [sum(x % d == 0 for x in t) for d in ds]
    sub = [[i for i, x in enumerate(c) if x % d == 0] for d in ds]
    cutoff = 0
    for w in itertools.product((0, 1, 2), repeat=len(c)):
        for d, target, indices in zip(ds, b, sub):
            if sum(w[i] for i in indices) != target:
                cutoff = max(cutoff, d)
                break
        else:
            raise RuntimeError("unexpected full-prefix erasure")
    return cutoff


def generate(*args):
    p = subprocess.run([sys.executable,"-I","-B",str(SOLVER),*map(str,args)],
                       capture_output=True, check=False)
    return p.returncode, p.stdout


def verify(path, raw, n, mode, good):
    if path is None:
        return
    p = subprocess.run([sys.executable,"-I","-B",str(path),"-","--N",str(n),"--mode",mode],
                       input=raw, capture_output=True, check=False)
    check((p.returncode == 0) == good, (n, mode, good, p.stderr, p.stdout))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--verify", type=Path, help="independent verifier script")
    v = cli.parse_args().verify
    tested = skipped = 0
    for n in range(2, 251, 2):
        ans = brute(n)
        if ans == "large":
            skipped += 1
            continue
        for mode in MODES:
            r = GEN(n, mode)
            check(r["status"] == ("no_pairs" if ans is None else "proved")
                  and r.get("D") == ans, (n, mode, ans, r))
        tested += 1
    print("Small centres checked by trinary enumeration:", tested, "skipped (>9 free):", skipped)
    for n in (8, 10, 16, 1526, 3166, 7994, 16564):
        for mode in MODES:
            # Generate from N before reading saved bytes for comparison.
            code, raw = generate(n, "--mode", mode)
            check(code == 0, (n, mode, raw))
            r = json.loads(raw)
            check(raw == (ROOT / f"{n}-{mode}.json").read_bytes(), (n, mode, "repeat"))
            verify(v, raw, n, mode, True)
            print(n, mode, r["status"], r.get("D"), r.get("den"))
    for flag in ("--max-n", "--max-cells", "--max-steps", "--max-nodes"):
        code, raw = generate(3166, "--mode", "integer", flag, 0)
        r = json.loads(raw)
        check(code == 3 and r["status"] == "unknown" and r.get("reason")
              and set(r) == {"schema","N","mode","status","reason"}, (flag, raw))
        verify(v, raw, 3166, "integer", False)
    for n in (-8, 0, 15):
        code, raw = generate(n)
        check(code == 2 and not raw, (n, "invalid N"))
    print("Resource limits and invalid inputs passed.")
    if not v:
        print("Use --verify PATH for independent verification and tamper tests.")
        return
    code, raw = generate(3166)
    r = json.loads(raw)
    check(code == 0 and r["den"] > 1 and any(z % r["den"] for z in r["weights"]),
          "fractional regression sample required")
    for name in ("mode", "weight", "dual", "D", "status"):
        r = json.loads(raw)
        if name == "mode":
            r["mode"] = "integer"
        elif name == "weight":
            r["weights"][0] ^= 1
        elif name == "dual":
            r["dual"] = [[d,-a] for d,a in r["dual"]]
        elif name == "D":
            r["D"] += 1
        elif name == "status":
            r = dict(schema=r["schema"], N=3166, mode="real", status="no_pairs")
        verify(v, json.dumps(r).encode("ascii"), 3166, r["mode"], False)
        print("Tamper rejected:", name)


if __name__ == "__main__":
    main()
