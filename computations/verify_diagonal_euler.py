"""Compute the Hochschild Euler characteristic in sign_euler.tex.

Input: a JSON object with integer numerator and denominator, as in
verify_diagonal_rotation.py. Other fields are ignored. The interpretation
as an Euler characteristic requires the properness and centrality hypotheses.
Without input, compare the subgroup and simultaneous fixed locus formulae.
"""
from argparse import ArgumentParser
from collections import Counter, deque
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
import json
from math import gcd, prod
from pathlib import Path

from verify_diagonal_rotation import normalize


def image_size(matrix, mod):
    """Cardinality of the image over Z/mod, also for composite moduli.

    Reduce the first row and column by unimodular Euclidean operations.
    Neither factorization of the modulus nor Smith divisibility is needed.
    """
    a = [[x % mod for x in row] for row in matrix]
    value = 1
    while a:
        loc = next(((i, j) for i, row in enumerate(a)
                    for j, x in enumerate(row) if x), None)
        if loc is None:
            break
        i, j = loc
        a[0], a[i] = a[i], a[0]
        for row in a:
            row[0], row[j] = row[j], row[0]
        while True:
            # A transpose lets the same reduction handle the first row.
            for i in range(1, len(a)):
                while a[i][0]:
                    q = a[i][0] // a[0][0]
                    a[i] = [(x-q*y) % mod for x, y in zip(a[i], a[0])]
                    if a[i][0]:
                        a[0], a[i] = a[i], a[0]
            if not any(a[0][1:]):
                break
            a = [list(row) for row in zip(*a)]
        value *= mod // gcd(a[0][0], mod)
        a = [row[1:] for row in a[1:]]
    return value


def restricted(c, indices):
    """Pairing on the generators 3w_i and w_j-w_i of W_I."""
    i = indices[0]

    def entry(j, k):
        if j == i or k == i:
            return 3*c[j][k]
        return c[j][k]-c[j][i]-c[i][k]

    return [[entry(j, k) for k in indices] for j in indices]


def euler(c, mod):
    n = len(c)
    # In the sign case, each isolated vertex gives a factor 1-3.
    binary = all(2*x % mod == 0 for row in c for x in row)
    used = [i for i in range(n) if not binary or any(c[i])]
    total = F(1)
    for size in range(1, len(used)+1):
        counts = Counter(image_size(restricted(c, s), mod)
                         for s in combinations(used, size))
        total += (-3)**size * sum(F(count, d) for d, count in counts.items())
    return 3 + ((-2)**(n-len(used))*total-1)/3


def lifts(c, mod):
    """Enumerate g = Cx together with one lift x, independently of image_size."""
    n = len(c)
    zero = (0,)*n
    group = {zero: zero}
    todo = deque([zero])
    while todo:
        g = todo.popleft()
        for j in range(n):
            h = tuple((x+row[j]) % mod for x, row in zip(g, c))
            if h not in group:
                x = list(group[g])
                x[j] += 1
                group[h] = tuple(x)
                todo.append(h)
    return group


def divide(a, b):
    """Division by a monic integer polynomial; coefficients in ascending order."""
    a = list(a)
    q = [0]*max(0, len(a)-len(b)+1)
    for i in reversed(range(len(q))):
        f = q[i] = a.pop()
        for j, x in enumerate(b[:-1]):
            a[i+j] -= f*x
    return tuple(q), tuple(a)


@lru_cache(None)
def cyclotomic(m):
    p = (-1,) + (0,)*(m-1) + (1,)
    for d in range(1, m):
        if m % d == 0:
            p, rem = divide(p, cyclotomic(d))
            assert not any(rem)
    return p


def pairs(c, mod):
    """Average twisted Lefschetz numbers of all pairs, using exact roots."""
    group = lifts(c, mod)
    coeff = [0]*mod
    for g, x in group.items():
        for h in group:
            phase = sum(a*b for a, b in zip(x, h)) % mod
            levels = Counter((a, b) for a, b in zip(g, h)
                             if 3*a % mod == 0 and 3*b % mod == 0)
            coeff[phase] += 3*len(c)+sum((-2)**j-1 for j in levels.values())
    _, rem = divide(coeff, cyclotomic(mod))
    assert not any(rem[1:])
    return F(rem[0], 3*len(group)) - (len(c)-3)


def bounds():
    def p(j):
        return (1+3*F(1, 5)**j)/4

    t = F(5, 4)
    assert max(t**d*(1+p(d))/2 for d in range(1, 6)) == F(3907, 2048)
    assert t**5*F(7, 10)**2 < 2
    limit = F(261769, 262144)
    assert t**6*F(7, 10)**4 < limit
    assert t**6*(F(2, 5)+F(3, 80))*F(7, 10)**2 < limit
    assert max(t**d*(p(d)+(1-p(d))/64) for d in (2, 4, 6)) == F(130883, 131072)
    assert [max(t**d*(1+31*p(j))*(1+p(d-j))/64 for j in range(1, d//2+1))
            for d in (2, 4, 6)] == [F(469, 1024), F(10519, 16384), limit]
    assert t**7*max(F(7, 10)**3, p(7)+(1-p(7))/8, (1+3*p(1))*(1+p(4))/8) < 2
    for blocks, prime, diff in [([8], 83, 128484), ([2, 7], 157, 90432),
                                ([3, 6], None, -96768), ([4, 5], None, -132768)]:
        assert prod(5**s+3 for s in blocks)-2*prod(2*4**s for s in blocks) == diff
        if prime:
            assert diff % prime == 0
            assert all((5**x+5**(s-x)+a) % prime
                       for s in blocks for x in range(s//2+1) for a in (-2, 2))
    print('Exact bounds, parity projections and rank-eight divisibilities: OK')


def checks():
    bounds()
    hist = Counter()
    for bits in product((0, 1), repeat=10):
        c = [[0]*5 for _ in range(5)]
        for (i, j), v in zip(combinations(range(5), 2), bits):
            c[i][j] = c[j][i] = v
        chi = euler(c, 2)
        assert chi == pairs(c, 2)
        hist[chi] += 1
    assert hist[-8] == 11
    print('All 1024 binary matrices in five variables, equality:', hist[-8])
    # Each example specifies a symplectic plane by (order, list of weights).
    # Include test matrices for which no proper cover is being asserted.
    def plane(m):
        return [(1, 0), (0, 1), (-1, -1), (0, 0), (1, 1), (m//2, 1)]

    def orbit(m, length):
        return [((-2)**k, 0) for k in range(length)] + [(0, (-2)**k) for k in range(length)]

    cases = [
        (1, [(0, 0)]*5),
        (3, [(1, 0)]*4+[(0, 1)]*2),
        (4, [(1, 0), (0, 1), (-1, -1), (2, 0), (0, 2), (2, 2)]+[(0, 0)]*3),
        (5, orbit(5, 4)), (9, orbit(9, 3)), (12, plane(12)), (18, plane(18)),
        (6, [(3, 0), (0, 3), (3, 3), (0, 0), (2, 0), (0, 2), (4, 4)]),
    ]
    for mod, w in cases:
        c = [[(a*y-b*x) % mod for x, y in w] for a, b in w]
        assert image_size(c, mod) == len(lifts(c, mod))
        chi = euler(c, mod)
        assert chi == pairs(c, mod), (c, chi)
        if mod == 6:
            assert chi == -40
        print('modulus', mod, 'N', len(c), 'Euler expression', chi)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--pairs', action='store_true', help='also sum over pairs of group elements')
    args = parser.parse_args()
    if not args.input:
        checks()
        return
    obj = json.loads(args.input.read_text())
    mod = obj['denominator']
    c = normalize(obj['numerator'], mod, True)
    value = euler(c, mod)
    if args.pairs:
        assert pairs(c, mod) == value
    target = (8+(-2)**len(c))//3
    print(json.dumps(dict(euler=str(value), cubic=target, equal=value == target), indent=2))


if __name__ == '__main__':
    main()
