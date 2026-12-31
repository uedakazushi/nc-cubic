"""Numerical invariants of graded matrix factorization categories.

Only integer and rational arithmetic.  The c < 3 enumeration is exhaustive.
For the monotone range we check initial parameters and the rank identities.
"""
from collections import defaultdict
from fractions import Fraction
from math import comb, gcd


def dimension(n, d):
    return Fraction(n*(d-2), d)


def rank(n, d):
    p, r = divmod((d-1)**n + (-1)**n*(d-1), d)
    assert r == 0 and p > 0
    return d-1+p


def by_chern(n, d):
    euler = d*sum(comb(n, j)*(-d)**(n-2-j) for j in range(n-1))
    return d-1+(-1)**n*(euler-(n-1))


def by_jacobian(n, d):
    # Sum over the degrees (q+1)d-n of primitive Hodge components.
    # Use inclusion-exclusion for N exponents bounded by d-2.
    def h(s):
        if s < 0:
            return 0
        return sum((-1)**i*comb(n, i)*comb(n-1+s-(d-1)*i, n-1)
                   for i in range(min(n, s//(d-1))+1))
    return d-1+sum(h(q*d-n) for q in range(1, n))


def small():
    same = defaultdict(set)
    # c >= n/3.  For fixed n=2 or 3, d is unique and the parities differ.
    for n in range(4, 9):
        for d in range(3, (2*n-1)//(n-3)+1):
            c = dimension(n, d)
            assert c < 3
            slot = same[c, n % 2]
            slot.add((d, n, rank(n, d)))
            j = 2+n%2
            k = 2*j/(j-c) if c < j else 0
            if k >= 3 and k.denominator == 1:
                slot.add((int(k), j, rank(j, int(k))))
    got = {c: sorted(v) for (c, _), v in same.items() if len(v) > 1}
    assert sum(len(v) > 1 for v in same.values()) == 5
    assert got == {
        Fraction(4, 3): [(3, 4, 8), (6, 2, 10)],
        Fraction(2): [(3, 6, 24), (4, 4, 24)],
        Fraction(7, 3): [(3, 7, 44), (9, 3, 64)],
        Fraction(5, 2): [(4, 5, 63), (12, 3, 121)],
        Fraction(8, 3): [(3, 8, 88), (6, 4, 110)],
    }
    for c in sorted(got):
        print("c =", c, "candidates (d, N, total rank)", got[c])


def main():
    small()
    same = defaultdict(list)
    for d in range(3, 101):
        for n in range(2, 101):
            c = dimension(n, d)
            p = rank(n, d)
            if c >= 3:
                same[c, n%2].append(p)
            if max(n, d) <= 32:
                assert p == by_chern(n, d) == by_jacobian(n, d)
            if d > n and (d, n) not in ((3, 2), (4, 2), (6, 3)):
                h = gcd(n, d)
                assert n*(d-2) >= d and h < d
                if n%2 == 0:
                    assert 2*h < n*(d-2)
                if n == 2:
                    assert h == 1 or (h == 2 and 2*h < d-1)
                if n == 3:
                    assert (d, h) not in ((4, 2), (6, 3))
    assert all(a < b for v in same.values() for a, b in zip(v, v[1:]))
    print("OK: c < 3 exhausted, rank by three methods up to 32,",
          "monotonicity and degrees up to 100.")


if __name__ == "__main__":
    main()
