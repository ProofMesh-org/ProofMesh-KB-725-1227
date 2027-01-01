#!/usr/bin/env python3
"""S237 exact prefix search. Python 3.10+, standard library, no answer files."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import reduce
import json
from math import gcd, isqrt, lcm
from pathlib import Path
import sys


class Unknown(Exception):
    """An explicit search limit or unsupported certificate, never a verdict."""


def require(test, message):
    if not test:
        raise ArithmeticError(message)


def sieve(n):
    p = bytearray(b'\1') * (n + 1)
    p[:2] = b'\0\0'
    for a in range(2, isqrt(n) + 1):
        if p[a]:
            p[a * a::a] = bytes(1 + (n - a * a) // a)
    return p


def rows(n):
    p = sieve(n)
    return [(x, bool(p[x])) for x in range(n // 3 + 1, (2 * n + 2) // 3)
            if gcd(x, n) == 1 and p[n - x]]


def divisors(x, cutoff):
    ds = []
    for a in range(1, min(cutoff, isqrt(x)) + 1):
        if x % a == 0:
            ds.append(a)
            b = x // a
            if a < b <= cutoff:
                ds.append(b)
    return tuple(sorted(ds))


class Search:
    def __init__(self, n, mode, max_cells, max_steps, max_nodes, trace):
        self.n, self.mode = n, mode
        self.max_cells = max_cells
        self.steps, self.nodes = max_steps, max_nodes
        self.trace = trace
        self.table = rows(n)

    def phase(self, cols, b, lo, hi):
        """Box simplex with integer tableau. Return (den, totals, separator)."""
        m, k = len(b), len(cols)
        cap = [h - l for h, l in zip(hi, lo)] + [None] * m
        rhs = b[:]
        for col, shift in zip(cols, lo):
            for i in col:
                rhs[i] -= shift
        if min(rhs) < 0:
            # Impossible under this set of lower bounds, internal integer node only.
            require(any(lo), "negative root RHS")
            return 0, [], []
        size = k + m
        a = [{} for _ in range(m)]
        for j, col in enumerate(cols):
            for i in col:
                a[i][j] = 1
        basis = list(range(k, size))
        for i, t in enumerate(basis):
            a[i][t] = 1
        # Maximize -sum of artificial slacks. Each row has its own denominator.
        denominators = [1] * m
        rcden = 1
        # Seed nonbasic groups at the unit-weight totals whenever possible.
        # A nonbasic interior group can move in either improving direction.
        pos = [0] * size
        if not any(lo):
            for j, col in enumerate(cols):
                pos[j] = cap[j] // 2
                for i in col:
                    rhs[i] -= pos[j]
            require(min(rhs) >= 0, "invalid seed")
        # Equations already satisfied can keep their artificial column fixed at 0.
        # Their dual multipliers are free. Other slacks carry unit penalty.
        penalty = [int(r > 0) for r in rhs]
        for i, cost in enumerate(penalty):
            if not cost:
                cap[k + i] = 0
        rc = {j: sum(penalty[i] for i in c) for j, c in enumerate(cols)}
        # Prefer interior variables, then use a fixed largest-divisor-first
        # signature (read each tuple backwards, order the tuples increasingly).
        order = [tuple(reversed(c)) for c in cols] + [()] * m
        order = [(v, i) for i, v in enumerate(order)]
        while True:
            self.steps -= 1
            if self.steps < 0:
                raise Unknown("exact simplex step budget exhausted")
            # Basic reduced costs are zero even when the position entry is stale.
            j = min((c for c, cost in rc.items()
                     if (cost < 0 and pos[c] > 0) or (cost > 0 and cap[c] != pos[c])),
                    key=lambda c: (pos[c] in (0, cap[c]), order[c]), default=None)
            if j is None:
                break
            direction = 1 if rc[j] > 0 else -1
            start = pos[j]
            # The limiting step is num / pivot, with no floating point ratios.
            distance = start if direction < 0 else None if cap[j] is None else cap[j] - start
            num, pivot, row = distance, 1, None
            for i, t in enumerate(basis):
                s = direction * a[i].get(j, 0)
                if s > 0:
                    u = rhs[i]
                elif s < 0 and cap[t] is not None:
                    u = cap[t] * denominators[i] - rhs[i]
                else:
                    continue
                v = abs(s)
                require(u >= 0, "basic bound violated")
                if (num is None or u * pivot < num * v or
                        (u * pivot == num * v and (row is None or t < basis[row]))):
                    num, pivot, row = u, v, i
            require(num is not None, "unexpected unbounded phase")
            if row is None:
                # A bound flip changes no basis column.
                for i, line in enumerate(a):
                    rhs[i] -= direction * line.get(j, 0) * num
                pos[j] += direction * num
                continue

            old = basis[row]
            pos[old] = cap[old] if direction * a[row][j] < 0 else 0
            pos[j] = 0
            basis[row] = j
            line = a[row]
            if line[j] < 0:
                line = {c: -x for c, x in line.items()}
            # Exact pivot on reduced integer rows. Unaffected rows keep their scale.
            def update(v, den, b=None):
                u = v[j]
                g = gcd(u, pivot)
                t, u = pivot // g, u // g
                den *= t
                b = 0 if b is None else t * b - direction * u * num
                vec = v if t == 1 else {c: t * x for c, x in v.items()}
                for c, y in line.items():
                    nxt = vec.get(c, 0) - u * y
                    if nxt:
                        vec[c] = nxt
                    else:
                        del vec[c]
                g = gcd(den, b)
                if g > 1:
                    g = reduce(gcd, vec.values(), g)
                    if g > 1:
                        return {c: x // g for c, x in vec.items()}, den // g, b // g
                return vec, den, b

            for i in range(m):
                if i != row and j in a[i]:
                    a[i], denominators[i], rhs[i] = update(a[i], denominators[i], rhs[i])
            rhs[row] = pivot * start + direction * num
            a[row] = line
            denominators[row] = pivot
            rc, rcden, _ = update(rc, rcden)

        if any(t >= k and rhs[i] for i, t in enumerate(basis)):
            # The reduced cost on slack i equals -penalty[i] - pi[i].
            dual = [rcden * cost + rc.get(k + i, 0) for i, cost in enumerate(penalty)]
            g = reduce(gcd, dual, 0)
            require(g > 0, "empty infeasibility witness")
            return 0, [], [s // g for s in dual]
        den = lcm(*denominators)
        total = [den * (lo[j] + pos[j]) for j in range(k)]
        for i, t in enumerate(basis):
            if t < k:
                total[t] += rhs[i] * (den // denominators[i])
        g = reduce(gcd, total, den)
        return den // g, [x // g for x in total], []

    def solve_prefix(self, cut, integer=False):
        if cut == 0:
            return 1, [0] * len(self.table), []
        counts = Counter()
        groups = defaultdict(list)
        for i, (x, isprime) in enumerate(self.table):
            ds = divisors(x, cut)
            counts.update(ds)
            if not isprime:
                groups[ds].append(i)
            if len(counts) * (len(groups) + len(counts)) > self.max_cells:
                raise Unknown(f"tableau cell budget exhausted at prefix {cut}")
        active = sorted(counts)
        index = {d: i for i, d in enumerate(active)}
        cols = [tuple(index[d] for d in cs) for cs in groups]
        b = [counts[d] for d in active]
        hi = [2 * len(v) for v in groups.values()]
        stack = [([0] * len(cols), hi)]
        while stack:
            lo, hi = stack.pop()
            self.nodes -= 1
            if self.nodes < 0:
                raise Unknown("LP node budget exhausted")
            den, totals, z = self.phase(cols, b, lo, hi)
            if not den:
                if integer:
                    continue
                dual = [[d, c] for d, c in zip(active, z) if c]
                self.check_dual(cut, dual)
                if self.trace:
                    print(f"{cut} separated by {len(dual)} terms", file=sys.stderr)
                return 0, [], dual
            if integer and den != 1:
                # Fix total weights on identical divisor classes, not individual rows.
                j = max(range(len(totals)), key=lambda i:
                        min(totals[i] % den, (-totals[i]) % den))
                f = totals[j] // den
                require(lo[j] <= f < hi[j], "illegal integer split")
                upper, lower = hi[:], lo[:]
                upper[j], lower[j] = f, f + 1
                stack.extend(((lower, hi), (lo, upper)))
                continue
            weights = [0] * len(self.table)
            for pos, val in zip(groups.values(), totals):
                for i in pos:
                    weights[i] = min(2 * den, val)
                    val -= weights[i]
                require(val == 0, "class overflow")
            self.check_primal(cut, den, weights)
            if self.trace:
                print(f"{cut} feasible, denominator {den}", file=sys.stderr)
            return den, weights, []
        raise Unknown("integer predecessor infeasible; a real separator cannot certify the integer gap")

    def check_primal(self, d, den, weights):
        require(len(weights) == len(self.table) and den > 0, "invalid weight vector")
        for (_, p), z in zip(self.table, weights):
            require(0 <= z <= 2 * den and not (p and z), "invalid primal entry")
        for k in range(1, d + 1):
            require(sum(z - den for (x, _), z in zip(self.table, weights) if x % k == 0) == 0,
                    "primal count mismatch")

    def check_dual(self, d, dual):
        require(dual and 1 <= dual[-1][0] <= d, "invalid dual support")
        margin = 0
        for x, isprime in self.table:
            z = sum(a for k, a in dual if x % k == 0)
            margin += z if isprime else -abs(z)
        require(margin > 0, "invalid dual margin")

    def solve(self):
        if not any(p for _, p in self.table):
            return {"status": "no_pairs"}
        lower, probe = 0, 1
        den, weights, _ = self.solve_prefix(0)
        while True:
            s, w, z = self.solve_prefix(probe)
            if not s:
                upper, dual = z[-1][0], z
                break
            lower, den, weights = probe, s, w
            require(lower < self.n, "full prefix unexpectedly feasible")
            probe = min(2 * lower, self.n)
        while upper > lower + 1:
            probe = (lower + upper) // 2
            s, w, z = self.solve_prefix(probe)
            if s:
                lower, den, weights = probe, s, w
            else:
                upper, dual = z[-1][0], z
        require(lower + 1 == upper, "search bracket inconsistent")
        if self.mode == "integer" and den != 1:
            den, weights, _ = self.solve_prefix(lower, integer=True)
        require(self.mode == "real" or den == 1, "integer mode needs an integral predecessor")
        self.check_primal(lower, den, weights)
        self.check_dual(upper, dual)
        return {"status": "proved", "D": upper, "den": den,
                "weights": weights, "dual": dual}


def certificate(n, mode="real", *, max_n=2000000, max_cells=1000000,
                max_steps=50000, max_nodes=2048, trace=False):
    if type(n) is not int or n < 2 or n % 2 or mode not in ("real", "integer"):
        raise ValueError("expected a positive even integer and real or integer mode")
    result = {"schema": "s237-v1", "N": n, "mode": mode}
    try:
        if n > max_n:
            raise Unknown("centre exceeds configured --max-n")
        result.update(Search(n, mode, max_cells, max_steps, max_nodes, trace).solve())
    except (Unknown, ArithmeticError, MemoryError) as e:
        result.update(status="unknown", reason=str(e) or type(e).__name__)
    return result


def main():
    cli = ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("N", type=int)
    cli.add_argument("--mode", choices=("real", "integer"), default="real")
    cli.add_argument("-o", "--output", default="-", help="file or - for stdout")
    cli.add_argument("--trace", action="store_true", help="prefix probes to stderr")
    cli.add_argument("--max-n", type=int, default=2000000)
    cli.add_argument("--max-cells", type=int, default=1000000)
    cli.add_argument("--max-steps", type=int, default=50000)
    cli.add_argument("--max-nodes", type=int, default=2048)
    args = cli.parse_args()
    if args.N < 2 or args.N % 2:
        cli.error("N must be a positive even integer")
    item = certificate(args.N, args.mode, max_n=args.max_n, max_cells=args.max_cells,
                       max_steps=args.max_steps, max_nodes=args.max_nodes, trace=args.trace)
    data = json.dumps(item, separators=(",", ":"), allow_nan=False) + "\n"
    if args.output == "-":
        sys.stdout.buffer.write(data.encode("ascii"))
    else:
        Path(args.output).write_bytes(data.encode("ascii"))
    return 3 if item["status"] == "unknown" else 0


if __name__ == "__main__":
    raise SystemExit(main())
