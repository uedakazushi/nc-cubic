"""Euler integrals of the individual conditions in notes/polar-localization.md.

The seven-variable degree requires the integral of the product, which
does not follow from the two individual integrals. C0 is only the formal
term before resolving the base of the weighted projective linear system.
"""

from itertools import combinations
from fractions import Fraction as Q
from math import prod

from verify_fourfold_degree import coefficient, conics, delta, remove
from collections import defaultdict


def top(flag, num=(), den=(), mult=1, shift=0):
    return mult * coefficient(flag[0] + shift, flag[1] + tuple(num), flag[2] + tuple(den))


def terms(S, H, K, D, point):
    """A complete conic over a flag D inside K inside H inside S."""

    kind, mu, p, q, rho, tangent, normal = point
    A = (
        delta(D, remove(S, D))
        + delta(remove(K, D), remove(S, K))
        + delta(remove(H, K), remove(S, H))
        + tangent
    )
    pref = Q(prod(-mu - i for i in H), prod(A + normal))
    flag = (len(A + normal) - len(H), A, tuple(mu + i for i in S))
    I = top(flag)
    j = len(K)
    if kind == 1:
        w = tuple(q + 2 * i for i in K if i != p) + tuple(p + 2 * i for i in K if i != q)
    else:
        a = mu // 2
        J = remove(K, (a,))
        w = tuple(2 * i + u - rho for u in (p, q) for i in J)
    y = tuple(3 * i for i in K)
    yn = tuple(i // 2 for i in y)
    # Even weights of S ensure that all 3i/2 are integral.
    assert all(v % 2 == 0 for v in y)
    W0 = Q(I - top(flag, w, w), 2)
    Z0 = Q(I - top(flag, yn, y, (-2) ** j), 3)
    C0 = Q(I - top(flag, w + yn, w + y, (-2) ** j), 6)
    W1 = Z1 = Z2 = Q(0)
    if kind != 1:
        for u in (p, q):
            for i in J:
                other = tuple(a + i + k for k in J)
                vertical = tuple(k - i for k in J if k != i)
                shifted = (2 * i + u - rho, 2 * i + u) + other
                scal = Q(rho * (-1) ** (j - 1) * prod(other), prod(vertical))
                W1 += scal * top(flag, vertical, shifted, shift=-2)
        # In the chart over a double line the congruence modulo q gives
        # 3y^2+r^2PQ and y^3+3r^2PQy
        h = 3 * a
        e = tuple(2 * i + a for i in J)
        Z1 = 2 * rho * (-1) ** (j - 1) * top(flag, e, e + (h, h + 2 * rho), shift=-1)
        if kind == 3:
            b = p
            (c,) = remove(D, (a, b))
            tau = c - b
            # Two residual points and the second-order term in t.
            hh = h + 2 * rho
            g = tuple(i + a + b for i in J)
            Z2 = (
                -4
                * rho
                * tau
                * (-1) ** (j - 1)
                * prod(g)
                * top(flag, (), g + (hh, hh + rho, hh + 2 * tau), shift=-j - 1)
            )
    return [pref * v for v in (I, W0, W1, Z0, Z1, Z2, C0)]


def evaluate(S):
    total = defaultdict(lambda: [Q(0)] * 7)
    for H in combinations(S, 6):
        for D in combinations(H, 3):
            for k in (3, 4, 5, 6):
                for add in combinations(remove(H, D), k - 3):
                    K = D + add
                    for point in conics(D):
                        a = terms(S, H, K, D, point)
                        for i, x in enumerate(a):
                            total[k][i] += x

    return dict(total)


if __name__ == "__main__":
    data = evaluate(tuple(24 * 7**i for i in range(7)))
    assert data == evaluate((0, -2, 6, 38, 54, -50, 128))
    expected = {
        3: (5448, 2523753, 118917, -47447861917),
        4: (16344, 6473589, -2615742, -198350016363),
        5: (16344, 6118014, -5588235, 92816813517),
        6: (5448, 2168178, -2853576, 63054484544),
    }
    print("k, Euler of base, W, Z, 128*C0")
    for k, (e, w0, w1, z0, z1, z2, bulk) in sorted(data.items()):
        row = (e, w0 + w1, z0 + z1 + z2, bulk * 128)
        assert row == expected[k], row
        print(k, *row)
    base, W, Z, _ = zip(*expected.values())
    assert list(base) == [5448, 16344, 16344, 5448]
    assert [3 * W[0], 2 * W[1], W[2]] == [7571259, 12947178, 6118014]
    assert W[3] - W[2] + W[1] - W[0] == 0
    assert Z[1] == 2 * Z[0] + Z[3] and Z[2] == Z[0] + 2 * Z[3]
    print("Two choices of weights agree. Flag and hyperplane identities verified.")
