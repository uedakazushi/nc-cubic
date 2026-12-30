"""Six ordered vectors off the conic divisor, smoothing manuscript, Sec. 14.

Exact arithmetic only. Check the degree table by two routes. For the part
on the coordinate torus, the second route replaces the calculation with
the Segre classes of a monomial ideal by a triangulation and localization.
Both use the node correction proved in the manuscript. Neither tests the
implicit function theorem or whether the lower bounds are sharp.
"""
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, permutations
from math import factorial, prod


PERMS = tuple(permutations(range(3)))
CELLS = range(9)
EXPECTED = [-21504, 21504, -48384, -13056, -4224]


def adjacent(e, f):
    return e // 3 == f // 3 or e % 3 == f % 3


def closed_formula(w, level, rank_one):
    """The powers of D pushed forward, with alternating signs, before the node."""
    segre2 = segre3 = 0
    for e, f in combinations(CELLS, 2):
        if adjacent(e, f):
            segre2 += w[e] * w[f]
            segre3 -= w[e] * w[f] * (w[e] + w[f])
    for triple in combinations(CELLS, 3):
        count = sum(adjacent(e, f) for e, f in combinations(triple, 2))
        segre3 -= 2 * max(count - 1, 0) * prod(w[e] for e in triple)
    return [1, -level, level**2 - segre2,
            -level**3 + 3 * level * segre2 + segre3, 3 * rank_one]


def restriction(rows, cols, cones, perturb):
    w = [b - a for a in rows for b in cols]
    q = sum(cols) - sum(rows)
    c = [1, 0, 0, 0]
    for b in cols:
        for k in (3, 2, 1):
            c[k] += b * c[k - 1]
    for a in rows:
        for k in (1, 2, 3):
            c[k] -= a * c[k - 1]
    rank_one = c[2]**2 - c[1] * c[3]
    # Also push out the incidence with a line containing the image.
    by_lines = sum(Q(prod(b - a for b in cols if b != i for a in rows),
                     prod(b - i for b in cols if b != i)) for i in cols)
    assert rank_one == by_lines
    p = closed_formula(w, 2 * q, rank_one)
    if cones:
        assert p == toric_formula(w, cones, perturb)
    p[4] -= rank_one
    # Coordinate strata, selected by the permutations in the determinant.
    counts = []
    for k in (1, 2, 3):
        count = 0
        for cells in combinations(CELLS, k):
            survivors = sum(all(s[e // 3] == e % 3 for e in cells) for s in PERMS)
            if survivors:
                assert survivors == factorial(3 - k)
                count += 1
                weight = prod(w[e] for e in cells)
                p[k] += weight
                if k == 1:
                    p[2] -= weight * (q - weight)
        counts.append(count)
    assert counts == [9, 18, 6]
    return p, prod(w)


def integrate(weights, cones=(), perturb=()):
    sums = [[Q(0) for _ in range(5)] for _ in range(10)]
    for rows in combinations(weights, 3):
        cols = [x for x in weights if x not in rows]
        p, euler = restriction(rows, cols, cones, perturb)
        for k, coefficient in enumerate(p):
            for d in range(k, 10):
                sums[d][k] += Q(coefficient * (2 * sum(rows))**(d - k), euler)
    assert not any(any(row) for row in sums[:-1])
    assert sums[-1] == EXPECTED
    return -sum(sums[-1])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def indicator(indices):
    return tuple(int(i in indices) for i in CELLS)


def primitive_ray(active):
    """Kernel of eight homogeneous equations in nine variables."""
    mat = [list(row) for row in active]
    pivots = []
    for j in CELLS:
        k = len(pivots)
        i = next((i for i in range(k, 8) if mat[i][j]), None)
        if i is None:
            continue
        mat[i], mat[k] = mat[k], mat[i]
        pivot = mat[k][j]
        for i in range(8):
            if i != k and (t := mat[i][j]):
                mat[i] = [pivot * x - t * y for x, y in zip(mat[i], mat[k])]
        pivots.append(j)
    if len(pivots) < 8:
        return None
    free, = set(CELLS) - set(pivots)
    v = [0] * 9
    v[free] = 1
    for row, j in zip(mat, pivots):
        v[j] = -Q(row[free], row[j])
    if min(v) < 0:
        return None
    assert set(v) <= {0, 1}
    return tuple(map(int, v))


def inverse_basis(rays):
    """Columns are primitive rays. The pulling triangulations are unimodular."""
    mat = [list(row) + list(indicator([i])) for i, row in enumerate(zip(*rays))]
    det = 1
    for j in CELLS:
        i = next(i for i in range(j, 9) if mat[i][j])
        mat[i], mat[j] = mat[j], mat[i]
        pivot = mat[j][j]
        det *= pivot
        mat[j] = [Q(x, pivot) for x in mat[j]]
        for i in CELLS:
            if i != j and (t := mat[i][j]):
                mat[i] = [x - t * y for x, y in zip(mat[i], mat[j])]
    assert abs(det) == 1
    return [list(map(int, row[9:])) for row in mat]


def triangulation(reverse):
    # The diagonal assignment maximizes the sum of the three selected
    # valuations exactly when its complementary monomial minimizes the order.
    diag = indicator((0, 4, 8))
    inequalities = [indicator([i]) for i in CELLS]
    for s in PERMS[1:]:
        m = indicator([3 * i + s[i] for i in range(3)])
        inequalities.append(tuple(a - b for a, b in zip(diag, m)))
    rays = set()
    for active in combinations(inequalities, 8):
        v = primitive_ray(active)
        if v and all(dot(row, v) >= 0 for row in inequalities):
            rays.add(v)
    assert len(rays) == 21
    rays = sorted(rays, reverse=reverse)
    facets = [frozenset(i for i, v in enumerate(rays) if not dot(row, v))
              for row in inequalities]

    @cache
    def subdivide(face, dimension):
        if len(face) == dimension:
            return [tuple(face)]
        vertex = min(face)
        candidates = {face & f for f in facets if vertex not in f}
        return [simplex + (vertex,) for sub in candidates
                if not any(sub < other for other in candidates)
                for simplex in subdivide(sub, dimension - 1)]

    cones = subdivide(frozenset(range(len(rays))), 9)
    assert len(cones) == 107
    return [inverse_basis([rays[i] for i in cone]) for cone in cones]


def toric_formula(w, cones, perturb):
    """Localization on a toric refinement, for the six complementary monomials.

    Use independent weights z = w + epsilon * perturb. Over a chart minimizing
    the monomial m, the class of D is 2q - weight_z(m). The tangent weights
    are the coordinates of z in the ray basis. Take the limit at epsilon=0
    after adding the fixed points, then multiply by the Euler class of A^9.
    Only the constant term of the sum of fractions is needed because the
    pushforward before division by the Euler class is polynomial.
    """
    sums = [Q(0)] * 5
    for s in PERMS:
        order = [3 * i + s[j] for i in range(3) for j in range(3)]
        base = [w[i] for i in order]
        change = [perturb[i] for i in order]
        factor = sum(change) - sum(change[::4])
        for basis in cones:
            u = [dot(row, base) for row in basis]
            v = [dot(row, change) for row in basis]
            pole = u.count(0)
            assert pole <= 4
            den = prod(a or b for a, b in zip(u, v))
            assert den
            coeff = [1] + [0] * pole
            for a, b in zip(u, v):
                if a:
                    for j in range(1, pole + 1):
                        coeff[j] -= Q(b, a) * coeff[j - 1]
            for k in range(pole + 1):
                sums[k] += Q(factor**k, den) * coeff[pole - k]
    return [a * prod(w) for a in sums]


if __name__ == "__main__":
    count = integrate(range(6))
    assert count == 65664
    print("Localization table:", EXPECTED)
    for rev, base, direction in [(False, 3, 7), (True, 13, 11)]:
        assert count == integrate([base**j for j in range(6)], triangulation(rev),
                                  [direction**j for j in CELLS])
    print("Two toric checks: 6 x 107 cones and 20 fixed points each.")
    assert 2 * factorial(4) * 3**4 // 4 == 972
    extra = count / 2**5
    assert extra == 2052
    assert 972 + extra == 3024
    assert 356724 + 7 * 2 * 2**6 * extra == 2195316
    print("Critical points up to signs:", extra, "  Bounds: 3024 and 2195316.")
