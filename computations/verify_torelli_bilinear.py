"""Bounds for two presentations of the same third Veronese algebra.

All computations use integers or reduction modulo a prime.  The recurrence
uses lower bounds only.  Initial segments give independent upper bounds.
The last part checks the open rank conditions on pure squares and exercises
the bilinear relation test on a relabelling of their third Veronese.
"""
from functools import cache
from itertools import combinations
from math import comb


@cache
def lower(n, d, j):
    """Entry t bounds the j-shadow of t sets of cardinality d in [n]."""
    if n < d:
        return (0,)
    if d == j:
        return tuple(range(comb(n, d)+1))
    if j == 0:
        return (0,)+(1,)*comb(n, d)
    out = [comb(n, j)]*(comb(n, d)+1)
    left = lower(n-1, d, j)
    right = lower(n-1, d-1, j)
    down = lower(n-1, d-1, j-1)
    for a, l in enumerate(left):
        for b, r in enumerate(right):
            v = max(l, r)+down[b]
            if v < out[a+b]:
                out[a+b] = v
    return tuple(out)


def initial(n, d, j):
    """Exact shadows of initial segments ordered by binary mask."""
    seen = set()
    yield 0
    for s in sorted(combinations(range(n), d), key=lambda a: sum(1 << i for i in a)):
        seen.update(combinations(s, j))
        yield len(seen)


@cache
def sharp(n, d, j):
    values = lower(n, d, j)
    assert values == tuple(initial(n, d, j))
    return values


def upper(n, d, j, r):
    return comb(n, j)-sharp(n, d, j)[comb(n, d)-r]


def bounds(n):
    b = upper(n, 6, 4, comb(n, 5))
    a = upper(n, 5, 4, b)
    c = upper(n, 6, 5, comb(n, 5))
    assert upper(n, 6, 4, comb(n, 4)) >= a
    assert upper(n, 6, 5, comb(n, 4)) >= b
    assert upper(n, 5, 4, c) >= b
    least = next(r for r in range(1, n+1) if r*(2*n-r) > a)
    print(n, 'bounds', a, b, c, 'relations >=', n*n-a, 'rank <=', least)
    return a, b, c, n*n-a, least


def rank(rows, prime):
    pivots = {}
    for row in rows:
        z = [a % prime for a in row]
        for i, t in enumerate(z):
            if not t:
                continue
            if i not in pivots:
                inv = pow(t, -1, prime)
                pivots[i] = [a*inv % prime for a in z]
                break
            p = pivots[i]
            for j in range(i, len(z)):
                z[j] = (z[j]-t*p[j]) % prime
    return len(pivots)


def pencil(n, prime):
    """After eliminating the last two coordinates, add two squares."""
    d = n-2
    pairs = list(combinations(range(d), 2))

    def row(t):
        for pair in pairs:
            diff = set(t).difference(pair)
            if len(diff) == 2:
                i, j = diff
                yield 1
                yield (i+1)*(j+1)
            else:
                yield 0
                yield 0

    r = rank((row(t) for t in combinations(range(d), 4)), prime)
    assert r == 2*comb(d, 2)-1
    assert comb(d, 4)-r == comb(n, 4)-2*comb(n, 3)+comb(n, 2)
    print(n, 'two squares on the quotient, rank modulo', prime, '=', r)


def relabelling(n, prime):
    """Expansion of the linear equations on squares, with a permutation."""
    perm = [(i+3) % n for i in range(n)]
    inv = [perm.index(i) for i in range(n)]
    # For an input pair a and an output quadruple t the corresponding row
    # of y phi(x a) = 0 has at most two nonzero entries, with the same sign.
    support = set()
    for pair in combinations(range(n), 2):
        ypair = [perm[i] for i in pair]
        for i, j in combinations(sorted(set(range(n))-set(ypair)), 2):
            support.add(tuple(sorted((inv[i]*n+j, inv[j]*n+i))))
    assert len(support) == comb(n, 2)
    rows = [[int(i in row) for i in range(n*n)] for row in sorted(support)]
    assert rank(rows, prime) == comb(n, 2)
    # An appropriate rank-two relation for the two specified linear forms.
    x = [1]*(n-2)+[1, 0]
    z = list(range(1, n-1))+[0, 1]
    y, w = [x[i] for i in inv], [z[i] for i in inv]
    t = [x[i]*w[j]-z[i]*y[j] for i in range(n) for j in range(n)]
    assert rank([t[i:i+n] for i in range(0, n*n, n)], prime) == 2
    assert all(t[i]+t[j] == 0 for i, j in support)
    print(n, 'permutation test: rank', len(rows), 'nullity', n*n-len(rows))


def main():
    expected = [(140, 313, 598, 4, 11), (139, 386, 835, 30, 8),
                (131, 430, 1111, 65, 6)]
    for n, want in enumerate(expected, 12):
        assert bounds(n) == want
        for prime in (101, 1009):
            pencil(n, prime)
            relabelling(n, prime)
    print('OK: shadow recurrence, initial segments, pencils and bilinear relations.')


if __name__ == '__main__':
    main()
