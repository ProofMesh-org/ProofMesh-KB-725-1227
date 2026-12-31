"""Exact offline tests for conductor-tail.md. Only prints the result."""
from collections import Counter
from fractions import Fraction
from math import gcd, isqrt, prod
import json


def divisors(n):
    return sorted({u for d in range(1, isqrt(n) + 1) if n % d == 0 for u in (d, n // d)})


def factors(n):
    """Prime -> full prime power."""
    result = {}
    p = 2
    while p * p <= n:
        if n % p == 0:
            power = 1
            while n % p == 0:
                n //= p
                power *= p
            result[p] = power
        p += 1
    if n > 1:
        result[n] = n
    return result


def mu(n):
    parts = factors(n)
    if any(p != b for p, b in parts.items()):
        return 0
    return (-1)**len(parts)


def phi(n):
    return prod(b - b // p for p, b in factors(n).items())


def local_signs(p, b, switch):
    """Same support for both signs. The first sign always changes under negation."""
    odd, other = {}, {}
    if b == p:
        pairs = (p - 1) // 2
        if switch:
            pairs -= pairs % 2
        for x in range(1, pairs + 1):
            odd[x], odd[b-x] = 1, -1
            if switch:
                other[x] = other[b-x] = (-1)**x
    elif b == 4:
        assert not switch
        odd = {1: 1, 3: -1}
    else:
        base = b // p
        for r in range(1, (base + 1) // 2):
            if r % p == 0:
                continue
            for i in range(2 * (p // 2)):
                x = r + i * base
                odd[x], odd[b-x] = (-1)**i, -(-1)**i
                if switch:
                    other[x] = other[b-x] = (-1)**i
    if not switch:
        other = odd
    assert odd and odd.keys() == other.keys()
    for sign in (odd, other):
        sums = Counter()
        for x, v in sign.items():
            sums[x % (b // p)] += v
        assert set(sums.values()) == {0}
    return odd, other


def layers(n, f, g):
    """Unnormalised class counts, followed by exact rational inversion."""
    ds = divisors(n)
    values = {}
    for d in ds:
        cf, cg = (Counter(x % d for x in support) for support in (f, g))
        if d != n:
            assert cf == cg
        scale = Fraction(phi(d), phi(n))
        values[d] = [scale * sum(c[x] * c[sign * x % d] for x in c)
                     for c in (cf, cg) for sign in (1, -1)]
    layers_by_d = {}
    for d in ds:
        es = divisors(d)
        coeff = {e: mu(d // e) for e in es}
        layer = [sum(coeff[e] * values[e][i] for e in es) for i in range(4)]
        layers_by_d[d] = layer
        assert all(sum(layers_by_d[e][i] for e in es) == values[d][i] for i in range(4))
        ef, qf, eg, qg = layer
        assert ef == eg and ef >= max(abs(qf), abs(qg))
        assert qf - qg == (len(f) if d == n else 0)
    return layers_by_d[n]


def construct(N):
    n = N // 2 if N % 4 == 2 else N
    factors_n = factors(n)
    switches = [(p, b) for p, b in factors_n.items() if b not in (3, 4)]
    if not switches:
        assert N in (2, 4, 6, 12)
        return None
    _, exchange = min(switches, key=lambda pb: (pb[0] == pb[1] and pb[0] % 4 == 3, -pb[0]))
    signs = {b: local_signs(p, b, b == exchange) for p, b in factors_n.items()}
    f, g = set(), set()
    for x in range(1, n):
        if gcd(x, n) != 1:
            continue
        left, right = (prod(pair[i].get(x % b, 0) for b, pair in signs.items())
                       for i in (0, 1))
        assert abs(left) == abs(right)
        if left == 1:
            f.add(x)
        if right == 1:
            g.add(x)
    if len(signs) % 2:
        f, g = g, f
    assert len(f) == len(g) and 3 * n * len(f) >= phi(n)**2
    F, G = ({x if x % 2 else x + n for x in support} for support in (f, g))
    assert all(0 < x < N and gcd(x, N) == 1 for x in F | G)
    assert {N-x for x in F} == F and all(N-x not in G for x in G)
    if N != n:
        for d in divisors(N):
            if d not in (n, N):
                assert Counter(x % d for x in F) == Counter(x % d for x in G)
    energy, plus, _, minus = layers(n, f, g)
    result = dict(N=N, n=n, size=len(f), E=str(energy), Q=[str(plus), str(minus)])
    if N <= 30:
        result.update(F=sorted(F), G=sorted(G))
    return result


def add(out, v, sign=1):
    for key, value in v.items():
        out[key] += value * sign


def multiply_into(out, u, v, sign=1):
    """Integer polynomial in formal log primes, coefficient by coefficient."""
    for p, a in u.items():
        for q, b in v.items():
            out[min(p, q), max(p, q)] += sign * a * b


def divisor_term(d, k):
    # 2000 log(N) times -mu(d) log_N(d / N^(1001/2000)), for N = 2^k.
    assert d % 2 and mu(d)
    sign = mu(d)
    term = Counter({p: -2000 * sign for p in factors(d)})  # d is square-free
    term[2] = 1001 * k * sign
    return term


def crt_point(d, e, target, n):
    """Odd x with d|x, e|(target-x) and both arguments between 1 and n-1."""
    g = gcd(d, e)
    if target % g:
        return None
    assert g in (1, 3)
    modulus = d * (e // g)
    residue = d * ((target // g * pow(d // g, -1, e // g)) % (e // g))
    if residue % 2 == 0:
        residue += modulus
    lo, hi = max(1, target - n + 1), min(n - 1, target - 1)
    step = 2 * modulus
    assert hi - lo < step
    x = lo + (residue - lo) % step
    if x > hi:
        return None
    assert x % 2 and x % d == 0 and (target - x) % e == 0
    return x


def fold_three(u, cut, k):
    """Compute scaled H_0(3u) through the capped complementary sum."""
    stripped = u
    while stripped % 3 == 0:
        stripped //= 3
    result = Counter({3: 2000 * int(stripped == 1)})
    for d in divisors(stripped):
        if d > cut or not mu(d):
            continue
        if 3 * d <= cut:
            result[3] -= 2000 * mu(d)
        else:
            # Subtract mu(d) log(Z/d) / log(N).
            add(result, divisor_term(d, k), -1)
    return result


def long_tail(k):
    """Three exact evaluations of twice the signed primitive energy for H_0."""
    n, half = 1 << k, 1 << (k - 1)
    assert 16 <= n <= 1024
    # log(n)>2, hence n/log(n)^300<1 in this range. Use every odd representative.
    limit = 1 << (1001 * k)
    cut = isqrt(n)
    while (cut + 1)**2000 <= limit:
        cut += 1
    assert cut**2000 <= limit < (cut + 1)**2000
    terms = {d: divisor_term(d, k) for d in range(cut+1, n) if d % 2 and mu(d)}
    h = {}
    for x in range(1, n, 2):
        h[x] = Counter()
        for d in divisors(x):
            if d in terms:
                add(h[x], terms[d])
        if x % 3 == 0:
            assert h[x] == fold_three(x // 3, cut, k)
    direct, differences, incidence = Counter(), Counter(), Counter()
    for x in h:
        multiply_into(direct, h[x], h[n - x], 2)
    sums, delta = {}, {}
    for r in range(1, half, 2):
        sums[r] = h[r].copy()
        delta[r] = h[r].copy()
        add(sums[r], h[r + half])
        add(delta[r], h[r + half], -1)
    for r in sums:
        multiply_into(direct, sums[r], sums[half - r], -1)
        multiply_into(differences, delta[r], delta[half - r], -1)
    counts = [0, 0, 0]
    gcd3 = both13 = both23 = 0
    for d, v in terms.items():
        for e, w in terms.items():
            a, b, c = (crt_point(d, e, t * half, n) for t in (1, 2, 3))
            assert a is None or b is None
            if a is not None:
                assert (c is not None) == (3 * max(a, half - a) < n)
                if c is not None:
                    assert c == 3 * a
                    both13 += 1
            if b is not None and c is not None:
                assert d * e < 3 * n and abs(2 * c - 3 * b) == d * e
                both23 += 1
            if c is not None and gcd(d, e) == 3:
                gcd3 += 1
            for i, x in enumerate((a, b, c)):
                if x is not None:
                    counts[i] += 1
                    multiply_into(incidence, v, w, 1 if i == 1 else -1)
    assert direct == differences == incidence
    assert any(direct.values())
    if n == 64:
        assert crt_point(33, 21, 96, n) == 33 and gcd3 == 6
        assert crt_point(11, 21, 32, n) == 11 and crt_point(11, 21, 96, n) == 33
    if n == 512:
        assert crt_point(29, 23, 512, n) == 29 and crt_point(29, 23, 768, n) == 377
    return dict(N=n, cutoff=cut, incidence=counts, gcd3=gcd3,
                shared13=both13, shared23=both23, log2_squared=direct[2, 2])


def main():
    if not __debug__:
        raise RuntimeError("Run without -O. Assertions are part of the tests.")
    centers = sorted(set(range(2, 2049, 2)) | {2310, 4096, 8192, 20014, 30030, 65536, 131074})
    models = {n: construct(n) for n in centers}
    exceptions = [n for n, model in models.items() if model is None]
    assert exceptions == [2, 4, 6, 12]
    examples = [models[n] for n in (14, 16, 2310, 30030)]
    tails = [long_tail(k) for k in range(4, 11)]
    print(json.dumps(dict(tested=len(centers), exceptions=exceptions, models=examples,
                          long_tails=tails), indent=2))


if __name__ == "__main__":
    main()
