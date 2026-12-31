"""Exact finite checks for the exterior products and the four-column tensor."""
from itertools import combinations, permutations

import sympy as sp

from verify_fano_monodromy import coeff
from verify_sevenfold import A, B, C, D, X, apolar, full_degree, matrix, mons

TYPES = [
    (2, (5,), 2875, 4131374),
    (2, (2, 4), 1280, 818559),
    (2, (3, 3), 1053, 553877),
    (2, (2, 2, 3), 720, 258839),
    (2, (2, 2, 2, 2), 512, 130815),
    (4, (3,), 321489, 51677427815),
]


def alternating(columns):
    # alpha(r -), beta(r -), alpha(r' -), beta(r' -) are four rows.
    def minor(i, j, k):
        return columns[k, i]*columns[k+1, j] - columns[k+1, i]*columns[k, j]

    total = 0
    for p in permutations(range(4)):
        sign = (-1)**sum(p[i] > p[j] for i, j in combinations(range(4), 2))
        total += sign*minor(*p[:2], 0)*minor(*p[2:], 2)
    assert total == 4*columns.det() != 0
    return total


def line(degrees):
    # A bidiagonal matrix is surjective on P^1 (two maximal minors).
    s = len(degrees)
    data, ev = [], []
    x, y = X[:2]
    for i, d in enumerate(degrees):
        q = [0]*(s+2)
        q[i], q[i+1] = x**(d-1), y**(d-1)
        data.append(matrix((x, y), d, [f*u for f in q for u in (x, y)]))
        ev.append([matrix((x, y), d, [r*m for m in mons((x, y), d-2)])
                   for r in (x*x, y*y)])
    tangent = sp.Matrix.vstack(*data)
    dual = sp.Matrix.hstack(*tangent.T.nullspace()).T
    assert dual.rows == tangent.cols-tangent.rank() == 2
    rows = [dual*sp.diag(*entries) for entries in zip(*ev)]
    return alternating(sp.Matrix.vstack(*rows))


def plane():
    q = [A**2+B*C+C*D, B**2+A*D+C**2, C**2+A*C+B*D, D**2+A*D+B*C]
    assert full_degree(X, q, 5) == 56
    q.append(apolar(q))
    tangent = matrix(X, 3, [f*x for f in q for x in X])
    dual = sp.Matrix.hstack(*tangent.T.nullspace()).T
    assert dual.rows == tangent.cols-tangent.rank() == 2
    ev = [dual*matrix(X, 3, [r*x for x in X]) for r in mons(X, 2)]
    for u, v in combinations(ev, 2):
        block = u.col_join(v)
        if block.det():
            return alternating(block)
    raise AssertionError("no monomial pair found")


def projections(n, a):
    # Small tensor model, all operations over Q.
    one = sp.ones(n, 1)
    tau = sp.eye(n)-one*one.T/n
    assert tau**2 == tau and tau.rank() == n-1
    rows = tau.copy()
    for fixed in (1, 2):
        family = [tau] + [rows[:, i]*rows[:, j].T
                          for i in range(fixed) for j in range(fixed)]
        cols = sp.Matrix.hstack(*(x.reshape(n*n, 1) for x in family))
        assert cols.rank() == 1+fixed**2
        for i in range(fixed, n-1):
            permutation = sp.eye(n)
            permutation.row_swap(i, i+1)
            assert all(permutation*f*permutation.T == f for f in family)
    b = n//a
    indicator = sp.diag(*[sp.ones(b, 1) for _ in range(a)])
    c = tau*indicator
    cycle = c*c.T
    assert cycle**2 == b*cycle and cycle.rank() == a-1 < n-1


def main():
    for k, ds, number, expected in TYPES:
        assert coeff(k, ds)[0] == number
        assert number*(number-1)//2-1 == expected
        assert (number-1)**2-1 == expected+(number-1)*(number-2)//2
        value = line(ds) if k == 2 else plane()
        print(ds, "D", number, "Sym^2/trace", expected, "alternating sum", value)
    assert (321489-1)**2-1 == 103354534143
    for n, a in [(6, 3), (10, 5), (12, 3)]:
        projections(n, a)
    print("block projections and fixed generators checked for D = 6, 10, 12")


if __name__ == "__main__":
    main()
