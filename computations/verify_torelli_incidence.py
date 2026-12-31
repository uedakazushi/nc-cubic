"""Check the rank-one incidence scheme on a binary affine chart over Q.

Use the actual two input spaces and all relations of their mixed product.
The small binary systems are tests of the scheme computation in section 4,
not examples in the stable range of the Hochschild comparison.
"""
from itertools import product

import sympy as sp

x, t = sp.symbols("x t")


def chart(d, parameter):
    # Coordinates of [x_0:x_1]=[1:x], [t_0:t_1]=[t:1].
    # q=t_0*x_0^s+t_1*(x_1^s+parameter*x_0^(s-1)*x_1).
    b, s = d-2, d-1
    akeys = list(product(range(2), range(d)))
    bkeys = list(product(range(b), range(4)))
    alpha = {k: sp.Symbol("a_%d_%d" % k) for k in akeys}
    beta = {k: sp.Symbol("b_%d_%d" % k) for k in bkeys}
    alpha[0, 0] = beta[0, 0] = sp.Integer(1)
    alpha[1, 0], beta[0, 1] = x, t
    monomial, equations = {}, []
    for (i, j), a in alpha.items():
        for (k, l), h in beta.items():
            term = a*h
            prev = monomial.setdefault((i+k, j+l), term)
            if term != prev:
                equations.append(term-prev)

    # Generate exactly W P_(d+1) from both partial derivatives.
    gradient = []
    for l in range(d+2):
        gradient.extend([s*monomial[0, l+1]+parameter*b*monomial[1, l],
                         s*monomial[b, l]+parameter*monomial[0, l]])
    size = len(equations)+len(gradient)
    # Eliminate a variable only by an equation with constant unit coefficient.
    remaining = set(alpha.values()) | set(beta.values())
    remaining.difference_update({x, t, 1})
    substitutions = []
    while remaining:
        for i, eq in enumerate(equations):
            possible = eq.free_symbols & remaining
            if len(possible) != 1:
                continue
            v, = possible
            a = eq.diff(v)
            if not (a.is_Integer and abs(a) == 1):
                continue
            rhs = sp.expand(v-eq/a)
            assert v not in rhs.free_symbols
            substitutions.append((v, rhs))
            equations.pop(i)
            for rows in (equations, gradient):
                for j, f in enumerate(rows):
                    if v in f.free_symbols:
                        rows[j] = sp.expand(f.xreplace({v: rhs}))
            remaining.remove(v)
            break
        else:
            raise AssertionError("linear elimination stopped")
    assert not any(equations)
    for v, f in substitutions:
        _, i, j = str(v).split("_")
        assert f == x**int(i)*t**int(j)
    G = sp.groebner(gradient, t, x, order="lex", domain=sp.QQ)
    assert list(G) == [t+sp.Rational(parameter*b, s)*x,
                       x**b+sp.Rational(parameter, s)]
    print(f"d={d}, coefficient {parameter}: {size} equations, "
          f"{len(substitutions)} eliminations, ideal {list(G)}")
    if parameter:
        assert sp.gcd(x**b+sp.Rational(parameter, s), b*x**(b-1)) == 1
    else:
        # The non-reduced point has exactly the asserted length.
        assert G.reduce(x**(b-1))[1] != 0 and G.reduce(x**b)[1] == 0


def ranges():
    remaining = []
    for d in range(3, 81):
        b, s = d-2, d-1
        bounds = []
        for i, j, iso in ((1, d-1, True), (b-1, 3, True), (b, d+2, False)):
            p, a = 2*j, i-s*j
            assert a % d == 0
            bounds.append(d*p+a+d-2+d*iso)
        assert bounds == [d*d+2*d-2, 6*d-2, d*d+5*d-2]
        for m in range(2, 10):
            if m*d*b <= max(bounds) and (m, d) != (2, 3):
                remaining.append((d, m))
    assert remaining == [(3, m) for m in range(3, 8)]+[(4, 2), (4, 3), (4, 4),
                        (5, 2), (5, 3), (6, 2), (7, 2), (8, 2)]
    print("Uncovered pairs (d,m), excluding (3,2), in this box:", remaining)


if __name__ == "__main__":
    for d in range(4, 10):
        for a in (0, 1):
            chart(d, a)
    ranges()
    print("OK: incidence charts and thresholds only.")
