"""Exact tests of the Jacobian algebras and period tensors, 2026-12-30.

Compute modulo u**2 BEFORE reducing to the boundary. No numerical periods or
Hodge-theoretic identifications are assumed by the linear algebra tests.
"""
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement as multisets
from math import comb

import sympy as sp
from sympy.polys.matrices import DomainMatrix


a, b, c, x, y, z, w, u = sp.symbols("a b c x y z w u")
D = sp.Matrix([[a, x, y], [x, b, z], [y, z, c]])
variables = (u, a, b, c, x, y, z, w)
adj = D.adjugate()


def add(*exponents):
    return tuple(map(sum, zip(*exponents)))


def terms(poly):
    return sp.Poly(poly, *variables, domain=sp.QQ).terms()


def lift(indices):
    """Pair neighboring indices of an even monomial, using zero-based indices."""
    return sp.prod(D[i, j] for i, j in zip(indices[::2], indices[1::2]))


def representatives(n):
    return [lift(m) for m in multisets(range(3), 2*n)] + [
        w * lift(m) for m in multisets(range(3), 2*n-2)
    ]


def rank(rows):
    return DomainMatrix.from_Matrix(sp.Matrix(rows)).rank()


def quotient(relations):
    """Cache monomial division by the rational Groebner basis."""
    basis = sp.groebner(relations, *variables, order="grevlex", domain=sp.QQ)
    assert basis.is_zero_dimensional
    rules = []
    for poly in basis.polys:
        (lead, top), *tail = poly.terms(order=basis.order)
        rules.append((lead, [(m, -v/top) for m, v in tail]))

    @cache
    def reduce(m):
        for lead, tail in rules:
            if all(i >= j for i, j in zip(m, lead)):
                delta = tuple(i-j for i, j in zip(m, lead))
                out = Counter()
                for power, weight in tail:
                    for r, v in reduce(add(delta, power)).items():
                        out[r] += weight*v
                return {k: v for k, v in out.items() if v}
        return {m: sp.S.One}

    # A divisor-closed list of all standard monomials. Grade u by zero.
    standard = set()
    pending = {(0,)*len(variables)}
    while pending:
        m = pending.pop()
        if m in standard or reduce(m) != {m: 1}:
            continue
        standard.add(m)
        for j in range(len(m)):
            pending.add(m[:j] + (m[j]+1,) + m[j+1:])
    pieces = {}
    for m in sorted(standard):
        pieces.setdefault(sum(m[1:]), []).append(m)

    def vector(n, polynomial_terms, factor=(0,)*len(variables)):
        out = Counter()
        for power, weight in polynomial_terms:
            for r, v in reduce(add(factor, power)).items():
                out[r] += weight*v
        assert all(sum(k[1:]) == n for k in out)
        return [out[m] for m in pieces[n]]

    return pieces, vector, basis


def check_local_geometry():
    A, B, X, Z, s, t, L, F, r, q = sp.symbols("A B X Z s t L F r q")
    Dt = sp.Matrix([[1, A, B], [A, A**2 + t*X, A*B + sp.I*t*s],
                    [B, A*B + sp.I*t*s, B**2 + t*Z]])
    assert sp.expand(Dt.det() - t**2*(X*Z+s**2)) == 0
    coords = sp.Matrix([A, B, Dt[1, 1], Dt[1, 2], Dt[2, 2], w])
    assert coords.jacobian([X, Z, A, B, w, s]).det() == sp.I*t**3
    for h, k, m, f in [(L, -q, 1, L*q), (F*r**2, -1, r, F),
                       (1, -F*r**2, r, F)]:
        assert sp.expand(h*k + f*m**2) == 0
    print("Chart: determinant, oriented volume, three blowup charts.")


def check(k, shear):
    G = a**3+b**3+c**3+w**3+k*w*a*x+shear*w*adj[0, 0]
    M = sp.Matrix(3, 3, lambda i, j: G.diff(D[i, j])/(1 if i == j else 2))
    p = sp.expand((D*M).trace()/3)
    socle = w*M.det()
    rels = [*list(adj+u*M), G.diff(w), *list(D*M-p*sp.eye(3)),
            *list(p*D+u*M.adjugate())]
    # Do not impose the identity p^2 = -u det(M) in the input.
    jets, jet, gb = quotient([*rels, u**2])
    special, spec, _ = quotient([*rels, u])
    even, ev, _ = quotient([*rels, u, p])
    assert {n: len(v) for n, v in jets.items()} == {n: 2*comb(7, n) for n in range(8)}
    assert {n: len(v) for n, v in special.items()} == {n: comb(7, n) for n in range(8)}
    assert [len(even[n]) for n in range(8)] == [1, 7, 21, 34, 34, 21, 7, 1]
    assert len(even) == 8
    assert any(spec(3, terms(p))) and any(spec(4, terms(w*p)))
    assert any(ev(7, terms(socle)))
    soc, usoc = (jet(7, terms(t*socle)) for t in (1, u))
    # Cross-check the custom division against SymPy's polynomial reduction.
    assert gb.reduce(sp.expand(w*p**2 + u*socle))[1] == 0
    assert gb.reduce(sp.expand(u*socle))[1] != 0
    assert jet(7, terms(w*p**2)) == [-v for v in usoc]
    change = sp.Matrix([soc, usoc]).T.inv()

    quadrics = [terms(f)[0][0] for f in representatives(2)]
    assert rank([spec(2, [(q, 1)]) for q in quadrics]) == 21
    pairs = [add(*pair) for pair in multisets(quadrics, 2)]
    assert len(pairs) == 231
    mult = list(zip(*(spec(4, [(r, 1)]) for r in pairs)))
    reduced = list(zip(*(ev(4, [(r, 1)]) for r in pairs)))
    # Read the constant coefficient for hRS and the linear coefficient for pRS.
    # The latter product has zero constant coefficient in the socle basis.
    def row(form, order):
        f = terms(form)
        coefficients = change * sp.Matrix([jet(7, f, r) for r in pairs]).T
        if order:
            assert coefficients.row(0).is_zero_matrix
        return list(coefficients.row(order))

    tangent = [row(h, 0) for h in representatives(3)]
    normal = row(p, 1)
    assert len(tangent) == 43
    assert rank(tangent) == rank([*tangent, *reduced]) == 34
    assert rank([*tangent, normal]) == rank([*tangent, normal, *mult]) == 35
    print(f"k={k}, shear={shear}: dimensions 256, 128, 126; "
          "43 coefficient rows span rank 34; normal raises rank to 35 on 231 pairs.")
    return sp.Matrix(normal), sp.Matrix(row(w*a**2, 0))


if __name__ == "__main__":
    check_local_geometry()
    base, tangent = check(0, 0)
    other, _ = check(0, 1)
    # The shear D -> D+u*w*E11 changes the Fermat coefficient by -3u*w*a^2.
    assert other - base == -3*tangent and not tangent.is_zero_matrix
    print("Fermat lift change: all 231 normal entries differ by the predicted tangent.")
    check(5, 0)
    print("LIMIT: exact algebra in three examples; no proof of cycle transport or the VHS.")
