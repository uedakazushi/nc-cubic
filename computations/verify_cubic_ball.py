"""Finite lattice checks for cubic-partners §§26–29. Standard Python only.

Compute conjugation signs without decomposing the matrix enumeration by
primes. An independent test uses invariant symmetric forms at inert primes.
"""
from collections import Counter
from itertools import product
from math import gcd, prod


def prime_powers(n):
    for p in range(2, n+1):
        if n % p == 0:
            q = 1
            while n % p == 0:
                n //= p
                q *= p
            yield p, q


def mul(s, t):
    a, b, c, d = s
    e, f, g, h = t
    return a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h


def diff(s, t):
    return [x-y for x, y in zip(s, t, strict=True)]


rot = (0, -1, 1, -1)
rot2 = mul(rot, rot)


def check_signs(k):
    # Matrices preserving the actual quadratic form, including at 2.
    units = [(a, c) for a, c in product(range(k), repeat=2)
             if (a*a-a*c+c*c-1) % k == 0]
    primes = list(prime_powers(k))
    local = prod(q//p * (p - (1 if p % 3 == 1 else -1)) for p, q in primes)
    signs = Counter()
    for a, c in units:
        for b, d in units:
            if (2*a*b+2*c*d-a*d-b*c+1) % k:
                continue
            assert gcd(a*d-b*c, k) == 1
            m = (a, b, c, d)
            right = mul(m, rot)
            plus, minus = (k // gcd(k, *diff(mul(r, m), right))
                           for r in (rot, rot2))
            # Minimal multipliers making each of the two actions compatible.
            assert plus * minus == k and gcd(plus, minus) == 1
            assert all(plus % q == 0 or minus % q == 0 for _, q in primes)
            signs[plus] += 1
    assert len(signs) == 2**len(primes) and set(signs.values()) == {local}
    for b in (1, 2, 4, 5, 7, 10, 25, 35):
        good = sum(n for h, n in signs.items() if b % h == 0 or b % (k//h) == 0)
        # Exact bound from prime powers, which retains exponents as well.
        fixed = sum(b % q != 0 for _, q in primes)
        assert good * 2**max(fixed-1, 0) == signs.total()
    return signs.total(), len(signs)


def check_inert(p):
    rt = (0, 1, -1, -1)
    found = 0
    for a, b, c in product(range(p), repeat=3):
        m = (a, b, b, c)
        disc = a*c-b*b
        if disc % p and all(x % p == 0 for x in diff(mul(rt, mul(m, rot)), m)):
            found += 1
            # Determinant of the minimal rank-two part is 3 times a square.
            assert pow(3*disc, (p-1)//2, p) == 1
            # The required ternary determinant would give -3 a square.
            assert pow(-disc, (p-1)//2, p) == p-1
    assert found == p-1
    return found


def check_rank_table():
    # (hyperbolic blocks U^2, E8, single unscaled A2, scaled A2)
    rows = [(0, 0, 0, 1), (0, 0, 1, 1)]
    rows += [(1, 0, i, 1) for i in range(4)]
    rows += [(1, 1, i, 1) for i in range(2)]
    for r, (u, e, a, s) in enumerate(rows, 1):
        assert 2*u + 4*e + a + s == r
        assert 1 + a + s <= 11-r
        assert 2 + a + 2*s <= 21-2*r
        if 2 + a + 2*s == 21-2*r:
            assert 2*r == 16
    return len(rows)


if __name__ == "__main__":
    ks = [n for n in range(2, 141) if n % 3] + [175, 280, 385, 770]
    counts = {k: check_signs(k) for k in ks}
    print(len(ks), "moduli;", sum(t[0] for t in counts.values()),
          "matrices; k=770:", counts[770])
    print("Nondegenerate invariant forms at inert primes:",
          {p: check_inert(p) for p in (5, 11, 17, 23, 29, 41)})
    print("Even ranks, 2 through 16:", check_rank_table())
