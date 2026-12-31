"""Integral checks for the four-parameter family (diagonal-cubics, sections 12-14).

Work with the full primitive Fermat lattice, not its rank-six presentation or
the ternary code of section 10. Columns are vectors. Requires SymPy.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import factorial, gcd

from sympy import Matrix, ZZ, diag, eye, ilcm, zeros
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form


def integers(A):
    assert all(x.is_Integer for x in A)
    return Matrix(A.tolist())


def span(A):
    """Exact column span over Z, for a rational matrix."""
    m = ilcm(*(x.q for x in A))
    return hermite_normal_form(integers(m*A))/m


def gram(A, G):
    return A.T*G*A


def invariants(E, G):
    """Dualize the full projection from the unimodular lattice."""
    assert E*E == E and E.T*G == G*E
    Y = span(E)
    X = integers(Y*gram(Y, G).inv())
    assert X.T*G*Y == eye(Y.cols)
    return X


def data(G, rank, factors):
    integers(G)
    assert G.rows == rank and all(G[i, i] % 2 == 0 for i in range(rank))
    vals = [abs(int(t)) for t in smith_normal_form(G, domain=ZZ).diagonal()]
    assert vals == [1]*(rank-len(factors)) + factors, vals


def unit(G):
    D = integers(9*G.inv())
    units = {int(x % 3) for x in D.diagonal() if x % 3}
    assert len(units) == 1
    return units.pop()


def fermat():
    # Pham, all 32 generators. The first 22 span the saturated lattice.
    coeff = Counter()
    for a in product(range(2), repeat=6):
        key = tuple((i-a[5]) % 3 for i in a[:5])
        coeff[key] -= (-1)**sum(a)
    gens = list(product(range(2), repeat=5))

    def pairing(a, b, shift=(0,)*5):
        return coeff[tuple((i-j-k) % 3 for i, j, k in zip(a, b, shift))]

    F = Matrix([[pairing(a, b) for b in gens] for a in gens])
    G = F[:22, :22]
    assert G.det() == 3
    assert gram(integers(G.inv()*F[:22, :]), G) == F

    def translate(a):
        W = Matrix([[pairing(x, y, a) for y in gens[:22]] for x in gens[:22]])
        R = integers(G.inv()*W)
        assert R**3 == eye(22) and gram(R, G) == G
        return R

    return G, translate((1, -1, 0, 0, 0)), translate((0, 0, 1, -1, 0))


def mukai():
    F, r, s = fermat()
    B = diag(Matrix([[2, -1], [-1, 2]]), F)
    P = eye(24)[:, :2]
    z = next(col for col in F.inv().columnspace() if not all(x.is_Integer for x in col))
    glue = Matrix([2, 1]).col_join(3*z)
    M = span(eye(24).row_join(glue/3))
    G = gram(M, B)
    data(G, 24, [])
    R, S = (integers(M.inv()*diag(eye(2), h)*M) for h in (r, s))
    assert R*S == S*R
    return G, integers(M.inv()*P), R, S


def check():
    G, P, R, S = mukai()
    Q = P*gram(P, G).inv()*P.T*G
    proj = lambda h: (eye(24)+h+h*h)/3
    E = proj(R)*proj(S)
    V = invariants(E-Q, G)
    data(gram(V, G), 6, [3, 3, 3, 9])
    assert unit(gram(V, G)) == 1
    assert gram(invariants(E, G), G).det() == 3*243
    print("V: rank 6, determinant 243, unit 1")

    lattices = []
    for name, h, eps in (("r", R, 1), ("s", S, 1),
                         ("r+s", R*S, 2), ("r-s", R*S*S, 2)):
        J = invariants(proj(h), G)
        data(gram(J, G), 12, [3]*6)
        Y = invariants(proj(h)-E, G)
        A = gram(Y, G)
        assert A.rows == 4 and A.det() == 81
        found = False
        for a in product(range(-3, 4), repeat=4):
            w = Matrix(a)
            if (w.T*A*w)[0] != -6:
                continue
            v = P*Matrix([1, -1])+Y*w
            assert (h*v == v and not gram(v, G)[0] and v.T*G*V == zeros(1, 6))
            if gcd(*(int(t) for t in v.T*G*J)) == 1:
                found = True
                break
        assert found
        # In coordinates of V, pair integrally with J, not just with V.
        B = span(V.T*G*J).inv().T
        assert abs(B.det()) == Fraction(1, 27)
        D = 3*gram(V*B, G)
        data(D, 6, [3, 3, 3, 9])
        assert unit(D) == eps
        print(name, "J: rank 12, determinant 729, isotropic of divisibility 1;",
              "transformed V: determinant 243, unit", eps)
        lattices.append(B)

    larger = span(lattices[0].row_join(lattices[2]))
    assert abs(larger.det()) == Fraction(1, 81)
    data(3*gram(V*larger, G), 6, [3]*3)
    assert abs(integers(lattices[2].inv()*lattices[3]).det()) == 1
    assert abs(span(lattices[0].row_join(lattices[1])).det()) == Fraction(1, 81)
    print("sum of opposite types: determinant 27, both indices 3")

    for p in (2, 3, 5, 7):
        n = 24//(p+1)
        k = (p-1)*n//2
        lower = Fraction(628, 100)**k/factorial(k+1)
        assert lower**2 > p**(n-2)
    print("volume bounds: 2, 3, 5, 7")


if __name__ == "__main__":
    check()
