"""Integer checks for the rank and product estimates in torelli_lifting.tex.

The first test builds actual monomial images (one nonzero row per
nonzero column up to a common scalar). The second uses exact fractions.
No deformation, openness or passage to the general point is simulated.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement as multisets
from math import comb, factorial


def polynomial(n, j):
    return comb(n + j - 1, j)


def admissible(indices, cap):
    return max(Counter(indices).values(), default=0) <= cap


def pure_power(n, d):
    """Multiply by x_i^(d-2) t_i modulo all x_j^(d-1)."""
    b = d - 2
    pairs = [p for p in multisets(range(n), 2) if admissible(p, b)]
    rows = set()
    columns = 0
    for i in range(n):
        for p in pairs:
            x = tuple(sorted(p + (i,) * b))
            for t in multisets(range(n), d - 1):
                columns += 1
                if admissible(x, b):
                    rows.add((x, tuple(sorted(t + (i,)))))
    # Independently list all quotient monomials, and measure the smallest
    # surviving t-space for any one x. No rank estimate is used here.
    surviving = []
    for x in multisets(range(n), d):
        if admissible(x, b):
            forbidden = {i for i, a in Counter(x).items() if a == b}
            count = 0
            for t in multisets(range(n), d):
                assert ((x, t) in rows) == bool(forbidden.intersection(t))
                count += (x, t) not in rows
            surviving.append(count)
    c = polynomial(n - d // b, d)
    assert min(surviving) == c
    if d == 3:
        assert sum(surviving) == comb(n, 3) * c
    else:
        assert columns - len(rows) == (
            n**2 * polynomial(n, d - 1)
            + (d == 4) * comb(n, 2) * polynomial(n, 2)
        )
    return columns, len(rows), sum(surviving)


def estimates(n, d):
    b = d - 2
    e = n * b
    assert e > d**2 + 5 * d - 2
    c = polynomial(n - d // b, d)
    p2 = polynomial(n, 2)
    p3 = polynomial(n, 3)
    r = (4 if d == 3 else 2 * d) * n
    if d == 3:
        # Koszul bound on the increase, not the full special kernel.
        delta = (n * comb(n, 2) * p2 - comb(n, 2) * n**2
                 + comb(n, 3) - comb(n, 3) * (p3 - c))
        assert 2 * delta == n**2 * (n - 1)**2
        assert Fraction(delta, c) == Fraction(3 * n**2 * (n-1), (n-2) * (n-3))
    elif d == 4:
        delta = n**2 * p3 + comb(n, 2) * p2
        assert Fraction(delta, c) == (
            Fraction(4 * n**2 * (n+2), (n-1) * (n-2)) + Fraction(6*n, n-2)
        )
    else:
        delta = n**2 * polynomial(n, d - 1)
        assert Fraction(delta, c) == Fraction(d * n**2, n - 1)
    assert 0 < delta < r * c

    # A multiset drawn as one d-block out of ell*d labelled factors.
    k = e // d
    margins = []
    for ell in (k - 1, k):
        available = Fraction(comb(ell * d, d), ell * b**d)
        assert available == Fraction(comb(ell * d - 1, d - 1), b**d)
        if d == 3:
            lower = comb(n - 6, 2)
        else:
            lower = Fraction((n - 5)**(d - 1), b * factorial(d - 1))
            assert n >= max(17, d + 8)
            if d + 1 <= n - 8:
                assert (n - 5) * b > (d - 1) * (d + 1)
        assert available >= lower > r
        margins.append(available)
    return delta // c, r, min(margins)


def main():
    for d in range(3, 7):
        for n in range(4, 7):
            cols, rank, corank = pure_power(n, d)
            print(f"d={d} N={n}: columns {cols}, rank {rank}, cokernel {corank}")
    count = 0
    for d in range(3, 101):
        start = (d**2 + 5*d - 2) // (d - 2) + 1
        assert (start - 1) * (d - 2) <= d**2 + 5*d - 2
        for n in range(start, start + 21):
            bound, r, available = estimates(n, d)
            if n == start and d < 10:
                print(f"d={d} N={n}: J <= {bound}, r={r}, product threshold {available}")
            count += 1
    print(f"Checked {count} pairs and both exponents for each.")


if __name__ == "__main__":
    main()
