"""Check the rank-one incidence scheme on a binary affine chart over Q.

Use the actual two input spaces and all relations of their mixed product.
The small binary systems are tests of the scheme computation in section 4,
not examples in the stable range of the Hochschild comparison. Both the first and the balanced
splittings of the x-degrees are tested.
"""
from itertools import product

import sympy as sp

x, t = sp.symbols("x t")


def chart(d, parameter, first=1):
    # Coordinates of [x_0:x_1]=[1:x], [t_0:t_1]=[t:1].
    # q=t_0*x_0^s+t_1*(x_1^s+parameter*x_0^(s-1)*x_1).
    b, s = d-2, d-1
    second = b - first
    akeys = list(product(range(first+1), range(d-first+1)))
    bkeys = list(product(range(second+1), range(d-second+1)))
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
    print(f"d={d}, split {first}+{second}, coefficient {parameter}: {size} equations, "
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
        bound = max(bounds)
        if 3 <= d <= 8:
            j0 = 3 if d == 3 else d - b//2 + 1
            bound = d*j0 + 3*d - 2
            start = bound//b + 1
            assert start == {3: 17, 4: 14, 5: 13, 6: 12, 7: 13, 8: 12}[d]
            for n in range(start, max(bounds)//b+1):
                assert n*b > 4*d-2
                for j in range(j0+1):
                    # Single factor needs an isomorphism, pair needs injectivity.
                    assert n*b > 2*d*j + (d-d*j) + 2*d-2
                    assert n*b > 2*d*j + (2*d-d*j) + d-2
                if d == 4:
                    from math import comb
                    from fractions import Fraction
                    loss = Fraction(4*n*n*(n+2), (n-1)*(n-2)) + Fraction(6*n, n-2)
                    assert loss < 110 < Fraction(comb(4*(n*b//d-1)-1, 3), 16)
        if d == 3:
            # Section 11 starts with t-degree two, then recovers P_3.
            from math import comb
            bound = 14
            for n in (15, 16):
                assert n*b > d*2+3*d-2 and d < (n-1)*b
                assert comb(n-1, 2) > n-1
                assert comb(n-2, 2) > 2*(n-1)
                assert comb(n-3, 2) > n-1
        if d == 4:
            # Two eliminations, starting with t-degree three in section 9.
            bound = d*3+3*d-2
            assert bound//b+1 == 12
            for n in (12, 13):
                assert n*b > bound and d < (n-1)*b
        if d == 5:
            # Recover C(1) as a symmetrizer in section 10.
            from math import comb
            bound = 6*d-2
            assert bound//b+1 == 10
            for n in (10, 11, 12):
                assert n*b > bound and d < (n-1)*b
                assert comb(n+3, 4)-n*comb(n+1, 2) > n*(n-1)+1
                assert comb(n+2, 3) > n*n+n
        for m in range(2, 10):
            if m*d*b <= bound and (m, d) != (2, 3):
                remaining.append((d, m))
    assert remaining == [(3, m) for m in range(3, 5)]+[(4, 2)]
    print("Uncovered pairs (d,m), excluding (3,2), in this box:", remaining)


if __name__ == "__main__":
    for d in range(4, 10):
        for a in (0, 1):
            chart(d, a)
            if 6 <= d <= 8:
                chart(d, a, (d-2)//2)
    ranges()
    print("OK: incidence charts and thresholds only.")
