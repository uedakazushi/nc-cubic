"""Exact checks of the two bounds on products for all degrees at least five.

Only standard Python.  Do not run with -O.  The proof for arbitrary N,d is
given in the paper.  No enumeration of the full rank-m Grassmannian is used.
"""

from functools import cache
from fractions import Fraction
from itertools import product
from math import comb

# Minimal pairs covered by the binomial estimate and the remaining rectangles.
FRONT = [(5, 22), (6, 13), (7, 10), (8, 9), (9, 8), (10, 7), (13, 6), (21, 5)]
SMALL = [
    (5, 5, 7, 21, 5210, 4230, 666),
    (6, 6, 6, 12, 6121, 3580, 446),
    (7, 7, 6, 9, 26702, 22860, 1486),
    (8, 8, 6, 8, 80152, 78416, 3558),
    (9, 9, 5, 7, 11874, 6508, 1272),
    (10, 12, 5, 6, 24639, 16290, 2076),
    (13, 20, 5, 5, 131754, 109746, 6141),
]


@cache
def h(n, t, b):
    if not 0 <= t <= n * b:
        return 0
    if not n:
        return 1
    return sum(h(n - 1, t - i, b) for i in range(b + 1))


def choose(n, t, b):
    """Same coefficient by inclusion and exclusion."""
    if n == 0:
        return int(t == 0)
    if t < 0:
        return 0
    return sum((-1)**i * comb(n, i) * comb(n + t - i*(b + 1) - 1, n - 1)
               for i in range(min(n, t // (b + 1)) + 1))


def upper(n, d, s):
    """Recursion in the paper: group by the first exponent."""
    b = d - 2
    j, k, total = d, 2*d, 0
    assert 0 < s <= h(n, j, b)
    while j:
        for i in range(b, -1, -1):
            length = h(n - 1, j - i, b)
            if s <= length:
                n, j, k = n - 1, j - i, k - i
                break
            s -= length
            total += h(n - 1, k - i, b)
        else:
            raise AssertionError("invalid lexicographic segment")
    return total + h(n, k, b)


def last_divisor(n, d, s):
    """Independent count: unrank the last degree-d divisor in the segment.

    The last degree-2d multiple in its shadow is obtained by appending d
    letters, as far to the right as possible.  Count all degree-2d words
    up to this one.  No recursive shadow calls.
    """
    b = d - 2
    r = d
    word = []
    for q in range(n - 1, -1, -1):
        for i in range(min(b, r), -1, -1):
            size = choose(q, r - i, b)
            if s <= size:
                word.append(i)
                r -= i
                break
            s -= size
    assert len(word) == n and s == 1 and r == 0 and sum(word) == d
    extra = d
    for i in reversed(range(n)):
        add = min(extra, b - word[i])
        word[i] += add
        extra -= add
    assert not extra
    r, out = 2*d, 1
    for p, j in enumerate(word):
        out += sum(choose(n - p - 1, r - i, b) for i in range(j + 1, min(b, r) + 1))
        r -= j
    assert not r
    return out


def binomial_test(n, d):
    A, a, z = comb(n, 2), n - 1, comb(n, 3)
    B, K, W = comb(n + d - 1, d + 2), comb(n + d - 2, d - 1), comb(n + 2*d - 2, 2*d - 1)
    J = A + a
    first = Fraction((n - 2 + A - a) * z, B)
    second = Fraction(J * W, B * K)
    third = Fraction(n + J, K)
    assert 0 < third < 1
    return first, second, third


def polynomial_checks():
    # The denominator minus numerator polynomials of the successive ratios
    # have degree at most four in either variable.  Check the displayed
    # expansions on an interpolation grid.
    for x, y in product(range(6), repeat=2):
        n, d = x + 5, y + 5
        pn = (n-1)*(n+2)*(n+d-1)*(n+d) - n*(n+3)*(n+2*d-1)*(n-2)
        pd = 2*(2*d+1)*(n+d-1)*(n+d) - (n+2*d-1)*(n+2*d)*(d+3)
        assert pn == (y*y*x*x + 11*y*y*x + 28*y*y + 9*y*x*x + 107*y*x +
                      292*y + 24*x*x + 296*x + 840)
        assert pd == (4*y*y*x + 8*y*y + 3*y*x*x + 59*y*x + 104*y +
                      14*x*x + 186*x + 300)
    for n, d in product(range(5, 50), repeat=2):
        t = binomial_test(n, d)
        for nn, dd in [(n + 1, d), (n, d + 1)]:
            assert all(y < x for x, y in zip(t, binomial_test(nn, dd)))
    for d, n in FRONT:
        x, y, z = binomial_test(n, d)
        assert x + y/(1-z) < Fraction(99, 100)


def check_pair(n, d, all_gaps=False):
    b, A, a = d - 2, comb(n, 2), n - 1
    m, P = h(n, d - 1, b), h(n, 2*d - 1, b)
    M, L = m-a, A-a
    C, H, D3 = h(a, d+2, b), h(a, d+1, b), comb(n, 3)
    Y = h(a-1, d+2, b)
    U, V = M-A, P-H-C
    t = (m - 2*a + 1)//2
    assert m == comb(n+d-2, d-1) - n and 2*(A+a) < m
    assert m - comb(n+d-3, n-1) > n*a and m > a*n
    assert C-H == Y-D3 and Y == comb(n+d-1, d+2) - (n-2)*D3
    assert U > 0 and V > 0
    f = lambda s: upper(n, d, s)
    assert f(A) == C and f(M) == P-H and f(a) == C-Y
    assert (f(n) - f(a))*L >= Y
    assert f(n) - f(a) == sum(h(a-2, d+2-i, b) for i in range(2, b+1))
    for s in [1, a, n, A, t, m-t, M, m]:
        assert f(s) == last_divisor(n, d, s)
    values = U*(f(n)-H)-V, U*(C-H)-L*V, 2*f(t)-P
    assert min(values) > 0
    if all_gaps:
        for s in range(n, m//2 + 1):
            assert f(s) + f(m - s) > P
        for s in range(A, M + 1):
            assert (f(s) - C)*U >= (s - A)*V
        for s in range(n, A + 1):
            assert (f(s)-f(n))*(A-n) >= (s-n)*(C-f(n))
    return values


def main():
    polynomial_checks()
    pairs = set()
    for d0, d1, n0, n1, *expected in SMALL:
        rectangle = list(product(range(d0, d1 + 1), range(n0, n1 + 1)))
        assert pairs.isdisjoint(rectangle)
        pairs.update(rectangle)
        rows = [check_pair(n, d, all_gaps=True) for d, n in rectangle]
        assert list(map(min, zip(*rows))) == expected
        print("degrees", (d0, d1), "variables", (n0, n1), "minima", expected)
    assert len(pairs) == 46
    assert pairs == {(d, n) for d, n in product(range(5, 22), range(5, 23))
                     if n*(d-2) > 4*d-2 and not any(d >= x and n >= y for x, y in FRONT)}
    for n, d in product(range(5, 31), repeat=2):
        if n*(d-2) > 4*d-2 and (d, n) not in pairs:
            check_pair(n, d)
    print("OK: 46 small pairs, eight binomial tests, two monotonicity polynomials.")


if __name__ == "__main__":
    main()
