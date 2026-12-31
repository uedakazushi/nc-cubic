"""Checks for quartic Veronese presentations.  Only standard Python is needed."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement, accumulate
from math import comb


@cache
def h(n, t):
    """Coefficient of z^t in (1+z+z^2)^n by number of doubled variables."""
    if t < 0 or t > 2 * n:
        return 0
    return sum(comb(n, i) * comb(n - i, t - 2 * i) for i in range(t // 2 + 1))


def upper(n, j, k, s):
    """Split the initial segment by the exponent on the first variable."""
    assert 0 <= s <= h(n, j)
    if not s:
        return 0
    if j == 0:
        return h(n, k)
    value = 0
    for i in (2, 1, 0):
        size = h(n - 1, j - i)
        if s <= size:
            return value + upper(n - 1, j - i, k - i, s)
        s -= size
        value += h(n - 1, k - i)
    raise AssertionError("invalid segment")


def mons(n, j):
    """Lex order, indices of repeated variables retained."""
    for x in combinations_with_replacement(range(n), j):
        if all(i < k for i, k in zip(x, x[2:])):
            yield x


def direct(n):
    """For each octic the lexically first quartic divisor starts its count."""
    first = Counter(k[:4] for k in mons(n, 8))
    return [0] + list(accumulate(first[j] for j in mons(n, 4)))


def products(n):
    """Another check by all quartic products in the truncated ring."""
    codes = [sum(1 << (3 * v) for v in x) for x in mons(n, 4)]
    possible = {sum(1 << (3 * v) for v in x) for x in mons(n, 8)}
    result = [0]
    seen = set()
    for c in codes:
        seen.update(c + d for d in codes if c + d in possible)
        result.append(len(seen))
    assert seen == possible
    return result


def check_small(n):
    m, P, u = h(n, 3), h(n, 7), max(n - 1, 8)
    f = direct(n)
    assert len(f) == h(n, 4) + 1
    assert products(n) == f == [upper(n, 4, 8, s) for s in range(len(f))]
    assert all(f[i] + f[j] >= f[i + j] for i in range(m + 1) for j in range(m - i + 1))
    assert min(f[s] + f[m - s] for s in range(u + 1, m // 2 + 1)) > P
    t = (m - 2 * u + 1) // 2
    assert 2 * f[t] > P
    assert (t, f[t]) == [(48, 623), (70, 1407), (96, 3108), (128, 6417)][n - 8]
    if n == 8:
        assert [f[i] for i in (9, 29, 48, 56, 84)] == [296, 432, 623, 659, 746]
        assert f[9] + f[84] > P and f[29] + f[56] > P
    # Check the availability of degree-three divisors and non-saturated rows.
    T = list(mons(n, 3))
    subsets = [Counter(t) for t in T]
    assert all(n - sum(q == 2 for q in x.values()) >= n - 1 for x in subsets)
    assert len(T) == m
    K = list(mons(n, 7))
    assert len(K) == P
    for k in K:
        assert len(set(k)) >= 4
        assert sum(v < 2 for v in Counter(k).values()) + n - len(set(k)) >= n - 3
    for x in subsets:
        for y in subsets:
            # The degree-seven common multiple can be chosen with exponent
            # at most one on any two non-saturated rows.
            z = x | y
            assert sum(z.values()) <= 6 and 2 * n - 2 >= 7
    print(n, "m, P, minimum, twice f(t):", m, P,
          min(f[i] + f[m - i] for i in range(u + 1, m // 2 + 1)), 2 * f[t])


def check_formulas(n):
    a, v = n - 1, n - 9
    m, A = h(n, 3), comb(n, 2)
    C = h(a, 6)
    R = Fraction(h(a, 7), h(a, 3))
    assert m > n * a and m - 2 * a > comb(n + 1, 2)
    assert n * (m - a) > 5 * m
    assert 2 * A <= m - 2 * a and m - a - A == h(a, 3)
    assert C + h(a, 7) + h(a, 5) == h(n, 7)
    x = h(a - 2, 4) - h(a - 1, 3) - R
    y = C - h(a, 5) - R * (A - a)
    z = C - h(a, 5) - R * (A + a)
    assert x == Fraction((v + 6) * (17*v**4 + 532*v**3 + 5365*v*v + 17486*v + 3300),
                         420 * (v + 12))
    assert y == Fraction((v + 6) * (v + 7) * (v + 8) *
                         (v**4 + 42*v**3 + 575*v*v + 2772*v + 1170), 1260 * (v + 12))
    assert z == Fraction((v + 6) * (v + 8) * (v + 9) *
                         (v**4 + 37*v**3 + 368*v*v + 500*v - 4170), 1260 * (v + 12))
    assert min(x, y) > 0 and (z > 0) == (n >= 12)
    if n <= 30:
        f = [upper(n, 4, 8, i) for i in range(m - a + 1)]
        assert f[n] == h(a, 5) + R + x
        assert f[A] == C
        assert all(f[s] >= C + R * (s - A) for s in range(A, m - a + 1))
        assert min(f[s] - R * (s - a) - h(a, 5) for s in range(n, A+1)) == min(x, y)


if __name__ == "__main__":
    for N in range(8, 12):
        check_small(N)
    for N in range(9, 201):
        check_formulas(N)
    print("OK: direct products for N = 8..11; formulas for N = 9..200.")
