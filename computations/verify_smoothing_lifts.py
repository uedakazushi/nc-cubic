"""Exact linear algebra for sections 8 and 9 of veronese-smoothing.tex.

We take the polar lift by differentiating B4 and B6, independently of the
coefficient formula used to specify the minor in the manuscript.
Run from the repository root with Python 3 and SymPy.
"""
from itertools import combinations_with_replacement as choices

import sympy as sp
from sympy.polys.matrices import DomainMatrix


v = sp.symbols("x y z")
w = sp.Symbol("w")
pairs = list(choices(range(3), 2))
d = sp.symbols("a b c d e f")
D = sp.Matrix([[d[0], d[1], d[2]], [d[1], d[3], d[4]], [d[2], d[4], d[5]]])
coords = (*d, w)
vv = sp.Matrix(v) * sp.Matrix(v).T
at_rank_one = {D[i, j]: vv[i, j] for i, j in pairs}


def weight(n):
    """Increasing w exponent, then descending lex order in x, y, z."""
    return [w**k * sp.prod(terms) for k in range(n // 2 + 1)
            for terms in choices(v, n - 2 * k)]


def monomials(n):
    return [sp.prod(m) for m in choices(coords, n)]


def columns(expressions, mons, variables):
    positions = {m: i for i, m in enumerate(mons)}
    entries = {}
    for j, f in enumerate(expressions):
        for indices, c in sp.Poly(f, *variables, domain=sp.QQ).terms():
            if not c:
                continue
            m = sp.prod(x**r for x, r in zip(variables, indices))
            entries[positions[m], j] = c
    return sp.SparseMatrix(len(mons), len(expressions), entries)


def rank(M):
    return DomainMatrix.from_Matrix(M).rank()


def check_recovery():
    cubics = monomials(3)
    quadrics = monomials(2)
    minor = D.adjugate()
    adj = [minor[i, j] for i, j in pairs]
    restriction = columns([f.xreplace(at_rank_one) for f in cubics], weight(6), (*v, w))
    normal = columns([a * b for a in adj for b in coords], cubics, coords)
    assert normal.shape == (84, 42) and rank(normal) == 34
    assert rank(restriction) == 50 and (restriction * normal).is_zero_matrix

    # Find the cubics all of whose first derivatives belong to K_2.
    grad = sp.Matrix.vstack(*[
        columns([f.diff(c) for f in cubics], quadrics, coords) for c in coords])
    for B4, expected in [(0, 2), (sum(D[i, i]**2 for i in range(3)), 1)]:
        kernel = columns(adj + [3 * w**2 + B4], quadrics, coords)
        rel = sp.diag(*([kernel] * 7))
        assert rank(kernel) == 7
        assert len(cubics) + rel.cols - rank(grad.row_join(rel)) == expected
    print("Restriction 50, orbit 34, recovery kernel 1 (2 when B4=0)")


def check_jet():
    # Test the quadratic term by exact polarization, including the mixed term
    # with every congruence tangent, without choosing coordinates on the quotient.
    def mixed_matrix(H, K):
        return (H + K).adjugate() - H.adjugate() - K.adjugate()

    units = [sp.eye(3)[:, i] * sp.eye(3)[j, :] for i in range(3) for j in range(3)]
    for A in units:
        tangent = A * D + D * A.T
        assert sp.expand((D.adjugate() * tangent).trace() - 2 * A.trace() * D.det()) == 0
        assert mixed_matrix(vv, A * vv + vv * A.T).applyfunc(sp.expand).is_zero_matrix
    s = sp.Symbol("s")
    K = sp.Matrix([[d[5] + w, d[2], d[3]], [d[2], d[1], d[4]], [d[3], d[4], w]])
    cubic = sp.Poly((D + s * K).det(), s)
    assert sp.expand(cubic.nth(1) - (D.adjugate() * K).trace()) == 0
    assert sp.expand(cubic.nth(2) - (K.adjugate() * D).trace()) == 0
    print("Determinant expansion and the nine infinitesimal congruences OK")


def polar_matrix(B4, B6):
    # M_ij(vv^t,w) is half of the divided Hessian in each homogeneous degree.
    return w * sp.hessian(B4, v) / 6 + sp.hessian(B6, v) / 10


def check_minor():
    B4 = sum(x**4 for x in v)
    B6 = 30 * sp.prod(v) * sum(x**3 for x in v)
    H = w**3 + w * B4 + B6
    M = polar_matrix(B4, B6)
    assert (2 * M * sp.Matrix(v) - sp.Matrix([H.diff(x) for x in v])).applyfunc(
        sp.expand).is_zero_matrix
    products = [F * m for F in [H.diff(w)] + [M[i, j] for i, j in pairs]
                for m in weight(2)]
    C = columns(products, weight(6), (*v, w))
    assert C.shape == (50, 49)
    C.row_del(weight(6).index(v[2]**2 * w**2))
    det = DomainMatrix.from_Matrix(C).det()
    assert det == 2**43 * 3**51 * 5**6 and det % 101 == 64
    print(f"49 x 49 minor = {det}, mod 101 = {det % 101}")
    # A special polar lift need not have maximum rank.
    F6 = sum(x**6 for x in v)
    J = [w**2 * m for m in weight(2)] + [F6.diff(x) * y for x in v for y in v]
    M = polar_matrix(sp.S.Zero, F6)
    rels = columns(J, weight(6), (*v, w))
    P = columns([M[i, j] * m for i, j in pairs for m in weight(2)],
                weight(6), (*v, w))
    assert rank(rels) == 16 and rank(rels.row_join(P)) - rank(rels) == 12
    print("Generic differential rank 49 - 16 = 33, Fermat polar lift rank 12")


if __name__ == "__main__":
    check_recovery()
    check_jet()
    check_minor()
