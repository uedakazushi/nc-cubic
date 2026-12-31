"""Polynomial identities in the fivefold calculation, over the rationals.

The symbols for linear forms commute. Substitution by arbitrary linear
forms therefore proves the identities of their coefficients in every size.
"""
from sympy import Matrix, Rational, expand, eye, symbols


def triple_line():
    X, U, P, x, u, Y = symbols("X U P x u Y")
    W = x**3 * X + 3*x**2*u*U + 3*x**2*Y + 3*x**4*u**2*P
    R = u**3 * U + 3*x*u**2*X + 3*u**2*Y + 3*x**2*u**4*P
    V = -3*x*u*Y - 5*x**3*u**3*P
    M = Matrix([[P, X, U], [X, R, V], [U, V, W]])
    residual = -M.det() - (x*X + u*U + Y)**3
    assert expand(residual - (Y + 2*P*u**2*x**2)**2 *
                  (4*P*u**2*x**2 - 3*u*U - 3*x*X - Y)) == 0


def trace_free():
    h, a, b, c, d, z = symbols("h a b c d z")
    M = Matrix([[h, a, b], [c, -2*h, a], [d, c, h]])
    J = eye(3)[::-1, :]
    assert J*M == M.T*J
    Q = 3*h**2 + 2*a*c + b*d
    G = -2*h**3 - 2*a*c*h + a**2*d + b*c**2 + 2*b*h*d
    assert expand((z*eye(3) + M).det() - z**3 + z*Q - G) == 0
    upper = Matrix([[0, 1, 0], [0, 0, -1], [0, 0, 0]])
    for L in (upper, upper.T):
        assert L.T*J == -J*L
    X = M.subs({h: 0, a: 1, b: 0, c: 0, d: 0})
    assert (upper*X - X*upper)[0, 2] != 0
    assert (upper.T*X - X*upper.T)[0, 0] != 0
    assert (upper.T*X**2 - X**2*upper.T)[0, 1] != 0

    # With a as the first basis vector, eliminate the coefficients of a^2, a J'.
    d0, D = symbols("d0 D")
    sub = {d: d0*a + D, c: -b*d0/2}
    assert expand(Q.subs(sub)) == 3*h**2 + b*D
    G2 = expand(G.subs(sub))
    assert G2.coeff(a, 3) == d0 and G2.coeff(a, 2) == D
    assert G2.subs({d0: 0, D: 0}) == -2*h**3

    # With b as the first basis vector, eliminate b^2 and b J'.
    H, C, p, r, y, Y, v = symbols("H C p r y Y v")
    sub = {h: p*b + H, c: r*b + C, d: -3*p**2*b - 6*p*H - 2*r*a}
    Q1, G1 = (expand(poly.subs(sub)) for poly in (Q, G - 2*h*Q))
    assert Q1 == 2*a*C + 3*H**2
    assert G1.coeff(b, 3) == r**2 - 8*p**3
    weights = {a: 1, H: 2, C: 3, p: 2, r: 3}
    for poly, degree in ((Q1, 4), (G1, 6)):
        assert expand(poly.subs({x: x*v**w for x, w in weights.items()}) - v**degree*poly) == 0

    # The a-chart. Compare before discarding any terms modulo Y^2.
    chart = {H: y*a + Y, C: -3*y**2*a/2 - 3*y*Y}
    assert expand(Q1.subs(chart)) == 3*Y**2
    g = expand(G1.subs(chart))
    assert g.coeff(a, 3) == -2*r - 6*p*y + y**3
    P = symbols("P")
    g = expand(g.subs(r, -3*p*y + y**3/2).subs(p, P + y**2/2))
    assert g.coeff(a, 2).coeff(Y, 0) == -3*P**2*b
    assert g.coeff(a, 2).coeff(Y, 1) == -6*P
    assert expand(g.subs({P: v*P, Y: v*Y})).as_poly(v).nth(0) == 0
    assert expand(g.subs({P: v*P, Y: v*Y})).as_poly(v).nth(1) == 0

    # The singular point of the weighted parameter calculation.
    cusp = {p: Rational(1, 2), r: 1, H: Y-a, C: D + 3*Y - 3*a/2}
    assert expand(Q1.subs(cusp)) == 3*Y**2 + 2*a*D
    g = expand(G1.subs(cusp))
    assert g.coeff(b, 2) == 2*D
    assert expand(g.subs(D, 0) + Y**2*(-6*a + 8*Y + 3*b)) == 0


if __name__ == "__main__":
    triple_line()
    trace_free()
    print("OK: zero and nonzero cube, both nilpotent ranks, weighted charts.")
