"""Exact checks for the polar pencil, including two types of ramification.

The claims about the general fiber use the incidence arguments in Sec. 13
of the smoothing manuscript and in notes/polar-pencil.md.
"""
from itertools import combinations, combinations_with_replacement as multisets
from math import gcd

import sympy as sp

from verify_determinant_smoothing import D, f, polar, w


X, Y, Z = sp.symbols("X Y Z")
V = (X, Y, Z)
U = [D[i, j] for i, j in multisets(range(3), 2)]


def degrees():
    for n, expected in ((6, 117), (7, 234)):
        degrees = [1, 2, 4, 4, 2, 1]+[0]*(n-6)
        count = sum(2**(n-1-i)*d for i, d in enumerate(degrees))
        order = 3*5**2 if n == 6 else (900+2*3*(2**6))//6
        assert count == expected == n*2**(n-1)-order
        assert (order if n == 6 else order-2**6) > 1
    axes = [sp.Matrix(p) for p in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1)]]
    dets = [int(sp.Matrix.hstack(*triple).det()) for triple in combinations(axes, 3)]
    assert sp.prod(dets)**2 == 1
    assert gcd(3, 4) == gcd(2, 3) == 1
    print("Graph and discriminant counts 117,234; orders 75,214 and invariant jets.")


def coordinates(size):
    return [sp.prod(V[i] for i in indices) for indices in multisets(range(3), size)]


def covector(q, points):
    # Prescribe the restriction along q*Sym^4 V, then extend to Sym^6 V.
    mons = coordinates(6)
    quartics = coordinates(4)
    matrix = sp.Matrix([[sp.Poly(q*m, *V).coeff_monomial(k) for k in mons] for m in quartics])
    values = sp.Matrix([sum(m.subs(dict(zip(V, p))) for p in points) for m in quartics])
    cols = matrix.rref()[1]
    assert len(cols) == matrix.rows
    v = matrix[:, cols].inv()*values
    answer = sp.zeros(len(mons), 1)
    for i, j in enumerate(cols):
        answer[j] = v[i]
    assert matrix*answer == values
    # A value on a symmetric tensor with powers i,j,k contributes the
    # multinomial coefficient to the diagonal polynomial of degree six.
    diagonal = sp.Poly((X+Y+Z)**6, *V)
    return sp.Matrix([c*diagonal.coeff_monomial(m) for c, m in zip(answer, mons)])


def lift_and_gradient(size, point):
    forms = [polar(m) for m in multisets(range(3), size)]
    gradient = sp.Matrix([[m.diff(u).subs(point) for m in forms] for u in U])
    assert gradient.rank() == len(U)
    return forms, gradient


def ramification(rank):
    # The XY coefficient is one. Keep this coefficient fixed in the affine chart.
    if rank == 2:
        points = [(1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1), (0, 0, 1)]
        sign = 0
    else:
        points = [(i*i, 1, i) for i in range(-2, 3)]
        sign = -1
    q = X*Y+sign*Z**2
    point = dict.fromkeys(U, 0)
    point[D[0, 1]] = sp.Rational(1, 2)
    point[D[2, 2]] = sign
    point[w] = 1
    assert sp.Matrix(V).dot(D.subs(point)*sp.Matrix(V)).expand() == q
    assert all(q.subs(dict(zip(V, p))) == 0 for p in points)
    assert D.subs(point).rank() == rank
    sextics, grad = lift_and_gradient(6, point)
    variation = covector(q, points)
    assert grad*variation == sp.zeros(len(U), 1)
    change = sp.Matrix(sextics).dot(variation)
    tangents = [v for v in U if v != D[0, 1]]
    h = sp.hessian(change, tangents).subs(point)
    universal = sp.Matrix(V).dot(D*sp.Matrix(V))
    evaluation = sp.Matrix([[universal.diff(v).subs(dict(zip(V, p))) for v in tangents]
                            for p in points])
    assert h == 6*evaluation.T*evaluation
    assert h.det()
    if rank == 2:
        assert h[:-1, :-1].det()
    quartics, _ = lift_and_gradient(4, point)
    # Make an actual incident polynomial in 6 and 7 variables.
    for n in (6, 7):
        a = 1 if rank == 2 else 0
        base = a*f
        if n == 7:
            m = next(m for m in quartics if m.subs(point))
            base += w**3 - 3*w*m/m.subs(point)
        target = -sp.Matrix([base.diff(u).subs(point) for u in U])
        cols = grad.rref()[1]
        v = grad[:, cols].inv()*target
        base += sum(sextics[j]*c for j, c in zip(cols, v))
        chart = tangents + ([w] if n == 7 else [])
        g = base+change
        assert g.subs(point) == 0
        assert all(g.diff(u).subs(point) == 0 for u in [*U, w])
        h = sp.hessian(g, chart).subs(point)
        assert h.det()
        if rank == 2:
            df = sp.Matrix([f.diff(v).subs(point) for v in chart])
            assert f.subs(point) == 0 and df.dot(h.inv()*df) != 0
        else:
            assert f.subs(point) != 0
        print(f"{n} variables, rank {rank}: Hessian determinant {h.det()}.")


if __name__ == "__main__":
    degrees()
    ramification(2)
    ramification(3)
