"""Exact calculation of the generic number of six-variable polar presentations.

Section 15 of veronese-smoothing.tex. Two computations in rational arithmetic:
(1) compact residue formula on the flag variety with a complete conic,
(2) individual contributions on the projective bundle and its blowup.
The second applies to the tangent weights before the two residue sums.
It uses the same geometric reduction. No floating point or computer algebra.
With --hyperplanes, also compute the common term of the seven-variable
problem, not the unknown correction on singular hyperplane sections.
"""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import prod
from typing import NamedTuple


class Conic(NamedTuple):
    kind: int
    mu: int
    p: int
    q: int
    rho: int
    tangent: tuple
    normal: tuple


TABLE = {3: (720, 12370671, 5692689, 141120),
         4: (1440, 39139509, -16158645, 179538),
         5: (720, 15916683, -1570059, 112083)}


FAMILY_TABLE = {3: (5040, 1105496676, 832745628, 7571259),
                4: (10080, -1881356598, 5195834166, 12947178),
                5: (5040, -753780861, 2319992445, 6118014)}


def remove(seq, subset):
    return tuple(x for x in seq if x not in subset)


def delta(source, target):
    return tuple(y - x for x in source for y in target)


def coefficient(d, numerator, denominator):
    """[z^d] product(1 + a*z) / product(1 - b*z)."""
    if d < 0:
        return 0
    v = [1] + [0] * d
    for a in numerator:
        for j in range(d, 0, -1):
            v[j] += a * v[j - 1]
    for b in denominator:
        for j in range(1, d + 1):
            v[j] += b * v[j - 1]
    return v[d]


def conics(plane):
    for a in plane:
        b, c = remove(plane, (a,))
        yield Conic(1, b + c, b, c, 0, (b - c, c - b, a - b, a - c),
                    (2 * a - b - c,))
        yield Conic(2, 2 * a, b, c, (b + c) // 2 - a, (b - a, c - a, b - c, c - b),
                    (b + c - 2 * a,))
        for p, other in ((b, c), (c, b)):
            yield Conic(3, 2 * a, p, p, p - a, (b - a, c - a, other - p),
                        (2 * (p - a), 2 * (other - p)))


def residue(S, H, K, D, point, extra_flag=()):
    kind, mu, p, q, rho, tangent, normal = point
    m = len(K) - 1
    A = (delta(D, remove(S, D)) + delta(remove(K, D), remove(S, K))
         + delta(remove(H, K), remove(S, H)) + tangent + delta(S, extra_flag))
    factor = Q(prod(-mu - i for i in H), prod(A + normal))
    d = len(A + normal) + 2 * m - 1 - 5
    assert d == {3: 14, 4: 17, 5: 18}[len(K)] + 6 * len(extra_flag)

    def extract(degree, num=(), den=()):
        return coefficient(d - degree, A + num, tuple(mu + i for i in S) + den)

    if kind == 1:
        weights = (tuple(q + 2 * i for i in K if i != p)
                   + tuple(p + 2 * i for i in K if i != q))
    else:
        a = mu // 2
        J = remove(K, (a,))
        weights = tuple(2 * i + u - rho for u in (p, q) for i in J)
    assert len(weights) == 2 * m
    ordinary = factor * (extract(2 * m - 1)
                         - extract(2 * m - 1, weights, weights)) / 2
    correction = Q(0)
    if kind != 1:
        for u in (p, q):
            for i in J:
                other = tuple(a + i + j for j in J)
                vertical = tuple(j - i for j in J if j != i)
                shifted = (2 * i + u - rho, 2 * i + u) + other
                scale = factor * rho * (-1)**m * prod(other) / prod(vertical)
                correction += scale * extract(2 * m + 1, vertical, shifted)
    return ordinary, correction


def direct(S, H, K, D, point, extra_flag=()):
    """Sum before the projective-bundle and exceptional-divisor residue formulas."""
    kind, mu, p, q, rho, tangent, normal = point
    outside = remove(S, H)
    middle = remove(H, K)
    inside = remove(K, D)
    flags = (delta(D, inside + middle + outside) + delta(inside, middle + outside)
             + delta(middle, outside) + delta(S, extra_flag))
    horizontal = flags + tangent
    base = prod(-mu - i for i in H)
    d = len(flags) + 5 + (2 * len(K) - 3) - 5
    # Pass to the cover taking one square root for each boundary component.
    roots = tuple(n // 2 for n in normal)
    assert all(2 * t == n for t, n in zip(roots, normal))
    cover = 2**len(roots)

    def term(regular, boundary, psi):
        num = horizontal + regular
        den = (psi,) + tuple(mu + i for i in S)
        return Q(base * coefficient(d, num, den), cover * prod(num + boundary))

    total = Q(0)
    if kind == 1:
        # Coordinate lines in the quotient by the two translations.
        lines = (tuple(q // 2 + i for i in K if i != p)
                 + tuple(p // 2 + i for i in K if i != q))
        assert len(set(lines)) == len(lines)
        for i in lines:
            total += term(delta((i,), remove(lines, (i,))), roots, 2 * i)
        return total

    a = mu // 2
    J = remove(K, (a,))
    assert roots[0] == rho
    for u, v in ((p, q), (q, p)):
        for i in J:
            same_row = tuple(j - i for j in J if j != i)
            beta = tuple(j - i + (v - u) // 2 for j in J)
            # Direction of the radial parameter r. Only the exceptional
            # divisor and the other, unchanged boundary components remain.
            total += term(same_row + tuple(b - rho for b in beta),
                          roots, u + 2 * i)
            for j, direction in zip(J, beta):
                shifted = tuple(b - direction for b in beta if b != direction)
                if direction:
                    boundary = (direction, rho - direction) + roots[1:]
                else:
                    # In III the two opposite coordinates with i=j have
                    # coincident weights. With the rows separated by eps,
                    # 1/(eps*(rho-eps)) + 1/(-eps*(rho+eps)) tends to 2/rho^2.
                    # The other factors in the pair are independent of eps.
                    assert kind == 3 and i == j
                    boundary = (rho, rho) + roots[1:]
                total += term(same_row + shifted, boundary, a + i + j)
    return total



def evaluate(weights, check_direct):
    family = len(weights) == 7
    table = FAMILY_TABLE if family else TABLE
    scale = 256 if family else 128
    assert len(set(weights)) == len(weights) in (6, 7) and all(w % 2 == 0 for w in weights)
    counts = Counter()
    partial = {k: [Q(0), Q(0)] for k in TABLE}
    for S in combinations(weights, 6):
        extra = remove(weights, S)
        for H in combinations(S, 5):
            for D in combinations(H, 3):
                for k in TABLE:
                    for additional in combinations(remove(H, D), k - 3):
                        K = D + additional
                        for point in conics(D):
                            values = residue(S, H, K, D, point, extra)
                            if check_direct:
                                assert direct(S, H, K, D, point, extra) == sum(values)
                            for h, value in enumerate(values):
                                partial[k][h] += value
                            counts[k, point.kind] += 1

    euler = {}
    for k, (n, u, v, e) in table.items():
        assert [counts[k, j] for j in (1, 2, 3)] == [n // 4, n // 4, n // 2]
        left, right = partial[k]
        assert (scale * left, scale * right, left + right) == (u, v, e)
        euler[k] = left + right
        if check_direct:
            print(f"k={k}  points={n:4}  {scale}*e(0)={u:9}  {scale}*e(1)={v:9}  e={e}")
    degree = (euler[5] - euler[4] + euler[3]) / 3
    assert degree == (247365 if family else 24555)
    return degree


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--hyperplanes", action="store_true")
    args = parser.parse_args()
    answer = evaluate(tuple(2 * 5**i for i in range(6)), True)
    assert evaluate((0, -2, 6, 38, 54, -50), False) == answer
    print("All 2880 local contributions agree. A second set of weights gives the same table.")
    print("Generic degree in six variables:", answer)

    if args.hyperplanes:
        common = evaluate(tuple(2 * 5**i for i in range(7)), True)
        assert evaluate((0, -2, 6, 38, 54, -50, 128), False) == common
        print("20160 points agree. Common term before the Milnor correction:", 64 * common)
