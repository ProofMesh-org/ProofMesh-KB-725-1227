"""Exact checks for positive-moments.md. Offline, uses only the standard library."""
from collections import Counter
from fractions import Fraction as F
from math import comb, factorial, gcd, isqrt, prod
import json


def falling(j, r):
    return comb(j, r) * factorial(r)


def coefficients(k):
    if k < 3 or k % 2 != 1:
        raise ValueError("Expected an odd degree >= 3")
    D = k * (k + 1)
    return [
        F((-1) ** r * (D - r * (r - 1)), D * factorial(r))
        for r in range(k + 1)
    ]


def qvalue(j, k):
    if j == 0:
        return F(1)
    if j == 2:
        return F(-2, k * (k + 1))
    if j <= k + 1:
        return F(0)
    return F(-2 * comb(j - 1, k + 1), j - 2)


def certify_degree(k):
    """Expand the extremal polynomial at zero and check all prescribed derivatives."""
    a = coefficients(k)
    tau = sum(a) / sum(map(abs, a))
    g = [F(0)] * (k + 2)
    for r in range(k + 1):
        target = 1 - (-1) ** r * tau
        for j in range(r + 1):
            g[j] += F((-1) ** (r - j) * comb(r, j), factorial(r)) * target
    c = -g[0]
    for j in range(k + 2):
        g[j] += (-1) ** j * comb(k + 1, j) * c
    assert min(g) >= 0 and g[0] == g[2] == 0
    C = factorial(k + 1) * c
    assert 0 < C < 1 - tau and C == F(k + 1, k * (k + 1) - 1) * (k - 1 - (k + 1) * tau)
    for r in range(k + 1):
        assert sum(g[j] * falling(j, r) for j in range(len(g))) == 1 - (-1) ** r * tau
    if k == 3:
        assert g == [0, F(67, 90), 0, F(1, 10), F(1, 45)]
    for j in range(k + 30):
        q = qvalue(j, k)
        assert q == sum((a[r] * falling(j, r) for r in range(k + 1)))
        assert q == (1 - j) * prod((F(i - j, i) for i in range(3, k + 2)))
        assert q <= int(j == 0)
    result = dict(K=k, tau=str(tau), constant=str(sum(a)), optimal_null=[str(x) for x in g])
    return tau, result


def log_bounds(x):
    """2 atanh((u-1)/(u+1)) after reduction to [1,2). Round both bounds outwards."""

    def series(u):
        t = (u - 1) / (u + 1)
        assert 0 <= t <= F(1, 3)
        s = F(0)
        power = t
        for i in range(25):
            s += 2 * power / (2 * i + 1)
            power *= t * t
        return (s, s + 2 * power / (51 * (1 - t * t)))

    v = F(x)
    m = 0
    while v >= 2:
        v /= 2
        m += 1
    assert v >= 1
    sl, sh = series(v)
    ll, lh = series(F(2))
    scale = 10 ** 18
    lower = (sl + m * ll) * scale // 1
    upper = -(-(sh + m * lh) * scale // 1)
    return F(lower, scale), F(upper, scale)


def omega_table(n):
    table = [0] * (n + 1)
    for p in range(2, n + 1):
        if table[p]:
            continue
        d = p
        while d <= n:
            for x in range(d, n + 1, d):
                table[x] += 1
            d *= p
    return table


def trial(x):
    ans = 0
    for d in range(2, isqrt(x) + 1):
        while x % d == 0:
            ans += 1
            x //= d
    return ans + (x > 1)


def central(N, om):
    """Count all ordered prime sources in the strict middle third, grouped by Omega-1."""
    lo, hi = (N // 3 + 1, (2 * N - 1) // 3)
    return Counter(om[N - p] - 1 for p in range(lo, hi + 1) if om[p] == 1)


def evaluate(rows, t, k):
    weights = {j: F(b, 1) / t ** j for j, b in rows.items()}
    direct = sum(qvalue(j, k) * w for j, w in weights.items())
    a = coefficients(k)
    T = [sum(falling(j, r) * w for j, w in weights.items()) for r in range(k + 1)]
    via = sum(c * v for c, v in zip(a, T))
    assert direct == via and direct <= rows[0]
    if k == 3:
        assert 12 * direct == 12 * T[0] + 5 * T[2] - 12 * T[1] - T[3]
        if 17 * min(T[0], T[2]) > 13 * max(T[1], T[3]):
            assert direct > 0
        for M in (1, max(1, T[0])):
            loss = (12 * max(0, M - T[0]) + 5 * max(0, M - T[2])
                    + 12 * max(0, T[1] - M) + max(0, T[3] - M))
            assert 12 * direct >= 4 * M - loss
    return direct


def value(N, om):
    """For each odd degree, enclose L_K by monotonicity in log log N."""
    rows = central(N, om)
    if N in (4, 16, 320, 1024, 2310, 65536, 200006):
        cross = Counter(
            trial(x) - 1 for x in range(1, N)
            if N < 3 * x < 2 * N and trial(N - x) == 1
        )
        assert rows == cross
    l, h = log_bounds(N)
    lo, hi = (log_bounds(l)[0], log_bounds(h)[1])
    assert 0 < lo <= hi
    bounds = {}
    for k in (3, 5):
        a, b = (evaluate(rows, lo, k), evaluate(rows, hi, k))
        assert a <= b and b - a < F(1, 10 ** 8)
        bounds[k] = [a * 10 ** 8 // 1, -(-b * 10 ** 8 // 1)]
    return (rows[0], bounds)


def local_test(om):
    """Compare unit counts, Ramanujan sums, local products and an uncorrected control."""
    total = bad = 0
    for Q in (2, 6, 30, 210):
        units = [u for u in range(Q) if gcd(u, Q) == 1]
        div = [i for i in range(1, Q + 1) if Q % i == 0]
        phi = {i: sum((gcd(a, i) == 1 for a in range(i))) for i in div}
        mu = {i: (-1) ** om[i] for i in div}
        ps = [p for p in div if om[p] == 1]
        for N in range(0, Q, 2):
            c = {q: sum(f * mu[q // f] for f in div if q % f == N % f == 0) for q in div}
            unreduced = sum(F(c[q], phi[q] ** 2) for q in div)
            for d in range(1, Q, 2):
                cnt = sum((gcd(N - d * u, Q) == 1 for u in units))
                target = F(Q * cnt, phi[Q] ** 2)
                direct = F(0)
                for q in div:
                    w = q // gcd(q, d)
                    direct += F(mu[q] * mu[w] * c[q], phi[q] * phi[w])
                factors = prod(
                    1 - F(c[p], p - 1) if d % p == 0 else 1 + F(c[p], (p - 1) ** 2)
                    for p in ps
                )
                assert target == direct == factors
                bad += unreduced != target
                total += 1
    return {'checks': total, 'failures_if_q_not_reduced': bad}


def verify():
    if not __debug__:
        raise RuntimeError('Run without -O. Assertions are part of the tests.')
    out = {'degrees': [], 'examples': [], 'bound_unit': '1e-8'}
    previous = F(0)
    for k in range(3, 42, 2):
        t, result = certify_degree(k)
        assert previous < t
        previous = t
        if k <= 9:
            out['degrees'].append(result)
    out['degrees_tested_through'] = 41
    om = omega_table(200006)
    out['local_factor'] = local_test(om)
    assert out['local_factor'] == dict(checks=11260, failures_if_q_not_reduced=6093)
    examples = (4, 6, 16, 80, 320, 512, 1024, 2048, 2310, 3000, 65536, 200006)
    checks = Counter()
    ap = {a: [0, 0, 0, 0] for a in range(0, 30, 2)}
    for N in sorted(set(range(4, 3001, 2)) | set(examples)):
        G, b = value(N, om)
        checks['centers'] += 1
        checks['G_positive'] += G > 0
        for k in (3, 5):
            checks['K' + str(k) + '_positive'] += b[k][0] > 0
        if N in examples:
            out['examples'].append(dict(N=N, G=G, bounds=b))
        if 2000 <= N <= 3000:
            row = ap[N % 30]
            row[0] += 1
            row[1] += G
            row[2] += b[3][0]
            row[3] += b[3][1]
    out['checks'] = dict(checks)
    out['ap_X2000_H1000_q30'] = ap
    assert all((0 < x <= y <= G * 10 ** 8 for n, G, x, y in ap.values()))
    out['ap_total'] = [sum(x) for x in zip(*ap.values())]
    assert out['ap_total'] == [501, 15963, 1545855403660, 1545855404160]
    assert out['checks'] == dict(centers=1501, G_positive=1499, K3_positive=1499, K5_positive=1499)
    assert [row['tau'] for row in out['degrees'][:3]] == ['2/15', '64/473', '3642/26911']
    assert out['examples'][-1]['bounds'] == {3: [61803434176, 61803434177], 5: [64799729089, 64799729090]}
    return out


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
