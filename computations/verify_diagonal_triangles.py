"""Exact residue checks for simultaneous centrality in mixed diagonal cubics.

The examples here use sign triangles, the remaining odd part, and products
of these. The count works without eliminating a triangle and independently
of the sign/odd decomposition. The examples are tests, not a classification.
"""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import comb

from verify_diagonal_rotation import criterion, mixed_triangles, normalize


def hh(c, m, i):
    """Positive degree, with numerator degree <= 3. No smoothness test."""
    n = len(c)
    assert i > 0 and n-3*i <= 6
    sums = [sum(row) for row in c]
    total = 0
    for lost in range(n-3*i, -1, -2):
        degree = (n-lost-3*i)//2
        for moved in combinations(range(n), lost):
            fixed = [j for j in range(n) if j not in moved]
            vol = [v-sum(row[j] for j in moved) for row, v in zip(c, sums)]
            for loss, sign in [(0, 1), (2, -1)]:
                if loss > degree:
                    continue
                for mon in combinations_with_replacement(fixed, degree-loss):
                    chars = [x+sum(row[j] for j in mon) for row, x in zip(c, vol)]
                    for a in (fixed if loss else [None]):
                        def value(k):
                            return (chars[k]-(c[k][a] if loss else 0)) % m
                        alpha = value(fixed[0])
                        if 3*alpha % m or any(value(k) != alpha for k in fixed[1:]):
                            continue
                        if not any(value(k) == alpha for k in moved):
                            total += sign
    return total


def sign(c, m, triples):
    ans = [row[:] for row in c]
    for t in triples:
        for i, j in combinations(t, 2):
            ans[i][j] = (c[i][j]+m//2) % m
            ans[j][i] = (c[j][i]+m//2) % m
    return ans


def check(c, m, triangles, products, expected_connected):
    n = len(c)
    raw = sign(c, m, triangles)
    assert mixed_triangles(raw, m)
    d = {0: 3, 1: 2, 2: 1}[n % 3]
    if n % 3 == 0:
        top = hh(raw, m, n//3)
        assert top == hh(c, m, n//3)
    else:
        top = 1
    if n != 6:
        i = (n-2*d)//3
        exact = hh(raw, m, i)
        assert exact == hh(c, m, i)
        connected = bool(top and exact == comb(n, d))
    else:
        exact = None
        connected = bool(top)
    assert connected == expected_connected
    for scale in (1, 6):
        x = [[scale*v for v in row] for row in raw]
        ans = criterion(x, m*scale, False, products)
        assert ans['deformation_connected_if_proper'] == connected
        assert ans['realizable_if_proper'] == (connected and (n == 6 or products == triangles))
        if connected:
            assert ans['sign_triangles'] == triangles
            assert criterion(x, m*scale, True, products)['deformation_connected_if_proper']
    return top, exact


def twist(c, t):
    return [[(v+2*(t[j]-t[i])) % 6 for j, v in enumerate(row)]
            for i, row in enumerate(c)]


def cayley(n, length):
    c = [[0]*n for _ in range(n)]
    for i in range(length):
        for j in range(1, length):
            c[n-length+i][n-length+(i+j) % length] = 2 if j % 2 else 4
    return c


def plane(weights, q):
    return [[2*(a*d-b*c) % (2*q) for c, d in weights] for a, b in weights]


def main():
    tri = [[0, 1, 2]]
    for n, length in [(6, 0), (7, 0), (8, 0), (9, 3), (11, 5),
                      (12, 5), (15, 7), (18, 9)]:
        # Missing product, but its odd column sum is a nonzero constant.
        # The three partner variables have matching ternary weights.
        t = [1, 0, 0]*2+[j % 3 for j in range(n-6)]
        c = twist(cayley(n, length), t)
        assert {sum(row[:3]) % 6 for row in c} == {2}
        print('shift', n, length, check(c, 6, tri, [], True))
    two = [[0, 1, 2], [3, 4, 5]]
    t = [0, 1, 2, 1, 1, 1, 0, 1, 2, 1, 1, 1, 0, 1, 2]
    c = twist(cayley(15, 3), t)
    for products in ([], two[:1], two):
        assert check(c, 6, two, products, True) == (1, 455)
    # Each signed variable has a partner among the neutral variables.
    # The three ternary weights on the signs sum to zero, but vary.
    j = (1, 0), (0, 1), (-1, -1)
    for n in (7, 8, 9, 12, 15):
        c = plane(list(j)*2+[(0, 0)]*(n-6), 3)
        print('distinct', n, check(c, 6, tri, tri, False))
    # Test many degeneracies of the odd part, with an independent pair of
    # ternary generators in the last three slots.
    stat = Counter()
    for x, y in product(product(range(3), repeat=2), repeat=2):
        z = tuple((-a-b) % 3 for a, b in zip(x, y))
        c = plane([x, y, z]*2+list(j), 3)
        # Translation by x kills all six first columns when the signed
        # weights coincide. The last three then sum to zero. For distinct
        # weights this also happens if both affine lines coincide.
        aligned = x == y or all((a+b) % 3 == 1 for a, b in (x, y))
        stat[check(c, 6, tri, [], aligned)] += 1
    print('rank-two tests:', sorted(stat.items()))
    # Two four-cycles modulo 5. The triangle uses the same neutral partner
    # in each of the square terms and has a nonzero product.
    weights = ([(0, 0)]*4+[(a, 0) for a in (1, 3, 4, 2)]
               +[(0, a) for a in (1, 3, 4, 2)])
    print('order 10', check(plane(weights, 5), 10, tri, tri, False))
    # No twist makes this product central. The stronger theorem applies.
    c = plane([(1, 0), (1, 0), (0, 1)]*3+[(0, 0)]*3, 3)
    raw = sign(c, 6, tri)
    assert not mixed_triangles(raw, 6)
    assert normalize(raw, 6, False) is None
    assert not criterion(raw, 6, False, [])['deformation_connected_if_proper']
    assert hh(raw, 6, 2) < comb(12, 3)
    # Twelve variables, including matrices without a signed triangle.
    for products in ([], two[:1], two):
        c = twist(cayley(12, 0), [1, 0, 2, 1, 0, 2]*2)
        assert check(c, 6, two, products, True) == (1, 220)
    five = sign(cayley(12, 0), 6, [list(range(5))])
    shifted = twist(five, [0, 1, 2, 0, 1]*2+[0, 0])
    fourth = plane([(1, 0), (0, 1), (3, 3), (2, 0), (0, 2), (2, 2)]
                   + [(0, 0)]*6, 4)
    for raw, m in [(five, 6), (shifted, 6), (fourth, 8)]:
        assert hh(raw, m, 4) == 1
        h = hh(raw, m, 2)
        assert (h == 340 if m == 6 else h < 220)
        for marked, scale in product((True, False), (1, 6)):
            x = [[scale*v for v in row] for row in raw]
            ans = criterion(x, m*scale, marked, [])
            assert not ans['deformation_connected_if_proper']
            assert not ans['realizable_if_proper']
        print('twelve', m, h)
    print('OK: equality of positive counts and the two different criteria.')


if __name__ == '__main__':
    main()
