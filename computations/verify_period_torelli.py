"""Linear reconstruction from period tangent subspaces, over Q.

The input to reconstruct() consists only of matrices for tangent forms on U.
No Jacobian bases or graded generators are supplied to this step.
"""
from itertools import combinations, combinations_with_replacement, product

import sympy as sp

from verify_veronese_periods import (D, a, add, adj, b, c, quotient,
                                      representatives, terms, u, w, x)


def sym(n, k=2):
    return list(combinations_with_replacement(range(n), k))


def kernel(n, equations):
    """Nullspace by sparse triangular elimination over the rationals."""
    echelon = {}
    for pairs in equations:
        row = {}
        for col, value in pairs:
            row[col] = row.get(col, 0) + sp.sympify(value)
        while row:
            j = min(row)
            r = row.pop(j)
            if r == 0:
                continue
            if j not in echelon:
                echelon[j] = {col: val / r for col, val in row.items() if val}
                break
            for col, val in echelon[j].items():
                row[col] = row.get(col, 0) - r * val
    result = []
    for free in sorted(set(range(n)) - echelon.keys()):
        v = [sp.S.Zero] * n
        v[free] = sp.S.One
        for j in sorted(echelon, reverse=True):
            v[j] = -sum(val * v[col] for col, val in echelon[j].items())
        result.append(v)
    return result


def tangent(vector):
    """M[i,j][t] is the (i,j) coefficient of the t-th tangent form."""
    U = [terms(f)[0][0] for f in representatives(2)]
    return {(i, j): vector(4, [(add(U[i], U[j]), 1)])
            for i, j in product(range(21), repeat=2)}


def prolongation(M, expected_rank):
    n = len(M[0, 0])
    coeffs = {key: [(i, a) for i, a in enumerate(col) if a]
              for key, col in M.items()}
    # a(x)(y) = a(y)(x) as functionals on U.
    eqs = ([(i*n + t, v) for t, v in coeffs[j, k]] +
           [(j*n + t, -v) for t, v in coeffs[i, k]]
           for i, j in combinations(range(21), 2) for k in range(21))
    space = kernel(21*n, eqs)
    assert len(space) == 7
    evaluation = [sp.Matrix(21, n, row) for row in space]
    assert sp.Matrix.vstack(*evaluation).rank() == expected_rank
    return evaluation


def check_intertwiners(M):
    """Solve (Fx)y=x(Gy) in the common targets for two independent matrices."""
    n = len(M[0, 0])
    def equations():
        for i, j in product(range(21), repeat=2):
            for t in range(n):
                yield ([(21*i+r, M[r, j][t]) for r in range(21) if M[r, j][t]]
                       + [(441+21*j+r, -M[i, r][t]) for r in range(21) if M[i, r][t]])
    solution, = kernel(882, equations())
    assert solution == list(sp.eye(21)) * 2


def reconstruct(evaluation, expected_cubic):
    # Reconstruct the product b without choosing coordinates on the seven-space.
    pair = {p: i for i, p in enumerate(sym(7))}
    def linear(i, j, k, t):
        p = pair[tuple(sorted((j, k)))]
        return [(21*p + r, evaluation[i][r, t]) for r in range(21)
                if evaluation[i][r, t]]
    def equations():
        for i, j in combinations(range(7), 2):
            for k in range(7):
                for t in range(evaluation[0].cols):
                    yield linear(i, j, k, t) + [(c, -a) for c, a in linear(j, i, k, t)]
    unique, = kernel(21*len(pair), equations())
    b2 = sp.Matrix(len(pair), 21, unique)
    assert b2.rank() == 21
    rows = []
    for i, j, k in sym(7, 3):
        row = b2.row(pair[j, k]) * evaluation[i]
        assert row == b2.row(pair[i, k]) * evaluation[j]
        assert row == b2.row(pair[i, j]) * evaluation[k]
        rows.append(row)
    assert sp.Matrix.vstack(*rows).rank() == expected_cubic

    # Read off the quadratic relations which occur in a linear syzygy.
    quadrics = b2.T.nullspace()
    assert len(quadrics) == 7
    triples = {m: j for j, m in enumerate(sym(7, 3))}
    linear_multiples = sp.zeros(len(triples), 49)
    for i, j in product(range(7), repeat=2):
        for p, k in pair.items():
            linear_multiples[triples[tuple(sorted((*p, i)))], 7*i+j] = quadrics[j][k]
    syzygies = linear_multiples.nullspace()
    if expected_cubic == 35:
        assert len(syzygies) == 0
        return
    assert len(syzygies) == 8
    occurring = sp.Matrix.vstack(*(s.reshape(7, 7) for s in syzygies))
    assert occurring.rank() == 6
    recovered = occurring * sp.Matrix.hstack(*quadrics).T
    # All first derivatives of the recovered six quadrics span a six-space.
    linear_terms = []
    for row in recovered.rowspace():
        diff = sp.zeros(7, 7)
        for (i, j), k in pair.items():
            diff[i, j] += row[k]
            diff[j, i] += row[k]
        linear_terms.append(diff)
    assert sp.Matrix.vstack(*linear_terms).rank() == 6


def check_boundary(k):
    G = a**3 + b**3 + c**3 + w**3 + k*w*a*x
    M = sp.Matrix(3, 3, lambda i, j: G.diff(D[i, j])/(1 if i == j else 2))
    p = sp.expand((D*M).trace()/3)
    rels = [*list(adj+u*M), G.diff(w), *list(D*M-p*sp.eye(3)),
            *list(p*D+u*M.adjugate())]
    _, special, _ = quotient([*rels, u])
    _, even, _ = quotient([*rels, u, p])
    Z, plus = tangent(even), tangent(special)
    check_intertwiners(Z)
    ez, ep = prolongation(Z, 34), prolongation(plus, 34)
    # Compare the two spaces of cubics in the same coordinates on U.
    coords = sym(21, 3)
    def cubics(ev, forms):
        return sp.Matrix([[sum(e[i, t]*c for t, c in enumerate(forms[j, k]) if c)
                           for i, j, k in coords] for e in ev])
    assert sp.Matrix.vstack(cubics(ep, plus), cubics(ez, Z)).rank() == 7
    reconstruct(ez, 34)
    # Rank of multiplication R4 -> Hom(R2,R6) modulo u^2 as a Q-linear map.
    # A free rank 34 plus a single (u) summand has rank 2*34+1.
    pieces, jet, _ = quotient([*rels, u**2])
    N = sp.Matrix([[v for y in pieces[2] for v in jet(6, [(add(x, y), 1)])]
                   for x in pieces[4]])
    assert N.shape == (70, 588) and N.rank() == 69
    print(f"k={k}: both prolongations coincide (7), evaluation 34, "
          "lift modulo u^2 has rank 69/70; unique product, 8 syzygies, 6 quadrics, "
          "only scalar intertwiners.")


def check_smooth_cubic():
    # The Jacobian ring of the seven-variable Fermat cubic is squarefree.
    U = list(combinations(range(7), 2))
    V = list(combinations(range(7), 4))
    M = {(i, j): [int(tuple(sorted(U[i]+U[j])) == q) for q in V]
         for i, j in product(range(21), repeat=2)}
    reconstruct(prolongation(M, 35), 35)
    print("Smooth Fermat cubic: prolongation 7, evaluation 35; unique product, 0 syzygies.")


if __name__ == "__main__":
    check_smooth_cubic()
    check_boundary(0)
    check_boundary(5)
    print("LIMIT: exact graded algebra only, not the Hodge or moduli assertions.")
