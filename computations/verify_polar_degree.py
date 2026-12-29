"""Fermat points of the polar slices in six and seven variables.

All certificates are characteristic-zero identities or nonvanishing minors
modulo 19, 23, or 31. Certificate indices start at one. See Section 12 of
veronese-smoothing.tex for the descent and the lower bounds on generic degree.
"""
from itertools import combinations
from itertools import combinations_with_replacement as multisets
from math import comb, factorial

import sympy as sp

from verify_determinant_smoothing import D, f, polar, w

P, R, BETA = 31, 13, 11
V = sp.symbols("x y z")
X = sp.Matrix(V)
ENTRIES = [D[i, j] for i, j in multisets(range(3), 2)]


def monomials(variables, d):
    return [sp.prod(m) for m in multisets(variables, d)]


def minor(variables, degree, forms, omit_rows=(), omit_cols=(), prime=P):
    mons = monomials(variables, degree)
    forms = [sp.Poly(g, *variables, modulus=prime) for g in forms]
    a = sp.Matrix([[int(g.coeff_monomial(m)) for j, g in enumerate(forms, 1)
                    if j not in omit_cols]
                   for i, m in enumerate(mons, 1) if i not in omit_rows])
    assert a.rows == a.cols == min(len(forms), len(mons))
    return int(a.det()) % prime


def matrices():
    assert (R**2 - R - 1) % P == (15*BETA**2 + 15*BETA + 4) % P == 0
    axes = [(0, 1, R), (0, 1, -R), (1, R, 0),
            (1, -R, 0), (R, 0, 1), (-R, 0, 1)]
    ms = [(p*p.T*pow(R+2, -1, P)) % P for p in map(sp.Matrix, axes)]
    i3 = sp.eye(3)
    assert sum(ms, sp.zeros(3)) % P == 2*i3
    for i, m in enumerate(ms):
        assert m*m % P == m and m.trace() % P == 1
        for n in ms[:i]:
            assert 5*(m*n).trace() % P == 1
    qs = [(m+BETA*i3) % P for m in ms]
    rs = [(5*pow(4, -1, P)*m+pow(3*BETA, -1, P)*i3) % P for m in ms]
    assert sp.Matrix(6, 6, lambda i, j: (qs[i]*rs[j]).trace() % P) == sp.eye(6)
    assert all((q*r) % P == i3*pow(3, -1, P) for q, r in zip(qs, rs))
    return ms, qs, rs


def check_polar(ms, qs):
    h = sp.Poly(sum(X.dot(m*X)**3 for m in ms) + 2*BETA*X.dot(X)**3,
                *V, modulus=P)
    assert all(all(k % 2 == 0 for k in e) for e in h.monoms())
    b = sp.Poly.from_dict({tuple(i//2 for i in e): a for e, a in h.terms()},
                          V, modulus=P)
    x, y, z = V
    assert b.as_expr() == (-2*(x**3+y**3+z**3) - 8*(x*x*y+y*y*z+z*z*x)
                          - 9*(x*x*z+z*z*y+y*y*x) + 8*x*y*z)
    # Recompute the entire polar, independently of the trace formula.
    lift = sum(h.coeff_monomial(sp.prod(V[i] for i in m))*polar(m)
               for m in multisets(range(3), 6))
    fermat = sum((q*D).trace()**3 for q in qs)
    assert sp.Poly(15*(fermat - lift) + 48*BETA*f, *ENTRIES, modulus=P).is_zero
    a, d, c = D.trace(), (D**2).trace(), (D**3).trace()
    assert sp.expand(a**3 - 3*a*d + 2*c - 6*f) == 0
    sixth = sp.Poly(X.dot(X)**3, *V)
    sphere = sum(sixth.coeff_monomial(sp.prod(V[i] for i in m))*polar(m)
                 for m in multisets(range(3), 6))
    assert sp.expand(a**3 + 6*a*d + 8*c - 15*sphere) == 0
    beta = sp.Symbol("beta")
    diff = (3*beta*sp.Rational(2, 5)*(a*a+2*d)*a
            + 6*(beta**2+beta**3)*a**3 - 2*beta*sphere
            + sp.Rational(16, 5)*beta*f)
    assert sp.rem(sp.expand(diff), 15*beta**2+15*beta+4, beta) == 0
    print("All polar coefficients mod 31 and the trace identities over Q.")
    return b.as_expr()


def check_minors(b, rs):
    residues = []
    for k in range(1, 4):
        g = b.subs({v: 0 for v in V[k:]})
        cols = [g.diff(v)*m for v in V[:k] for m in monomials(V[:k], k-1)]
        residues.append(minor(V[:k], k+1, cols, omit_cols=(12, 17, 18) if k == 3 else ()))
    assert residues == [25, 7, 28]
    qs = [X.dot(r*X) for r in rs]
    products = [sp.prod(t) for t in combinations(qs, 3)]
    assert minor(V, 6, products, omit_rows=(18, 19, 20, 21, 25, 26, 27, 28)) == 17
    print("Smoothness minors 1,4,15 mod 31:", residues, "and tangent minor 20 mod 31: 17.")


def tetrahedron(a):
    vectors = [sp.Matrix([1, i, j]) for i in (1, -1) for j in (1, -1)]
    return [(a-1)*sp.eye(3) + v*v.T for v in vectors] + [
        sp.diag(*[8*a+4 if j == i else -6*a-2 for j in range(3)]) for i in range(3)]


def reduce_coefficients(form, variables, a, relation):
    # Take remainders separately for small univariate coefficients.
    return sum(sp.rem(c, relation, a)*sp.prod(t**k for t, k in zip(variables, m))
               for m, c in sp.Poly(form, *variables).terms())


def check_tetrahedral_identities():
    a = sp.Symbol("a")
    matrices = tetrahedron(a)
    ell = [(m*D).trace() for m in matrices]
    h1 = 7*a**2+7*a+2
    h2 = 7*a**2+6*a+3
    for relation, h in [(h1, 1), (h2, (3-7*a)/2)]:
        # Clear h^2 and 4+3h. Last three matrices have numerator only.
        form = h**2*sum((w+e)**3 for e in ell[:4]) + sum((h*w+e)**3 for e in ell[4:])
        form = reduce_coefficients(form, ENTRIES+[w], a, relation)
        g = sp.Poly(form.xreplace({D[i, j]: V[i]*V[j] for i, j in multisets(range(3), 2)}),
                    *V, w)
        assert g.as_expr().coeff(w, 2) == 0
        lift = h**2*((4+3*h)*w**3 + 32*(1-a)*f)
        for k in (2, 3):
            lift += sum(g.coeff_monomial(sp.prod(V[i] for i in m)*w**(3-k))
                        * polar(m)*w**(3-k) for m in multisets(range(3), 2*k))
        assert reduce_coefficients(form-lift, ENTRIES+[w], a, relation) == 0
    # The seven distinguished triples when h=1.
    lines = {(1, 2, 7), (1, 3, 6), (1, 4, 5), (2, 3, 5), (2, 4, 6), (3, 4, 7), (5, 6, 7)}
    pairs = [pair for line in lines for pair in combinations(line, 2)]
    assert len(set(pairs)) == len(pairs) == 21
    det = matrices[0].det()
    assert all(sp.rem(m.det()-det, h1, a) == 0 for m in matrices)
    for t in combinations(range(1, 8), 3):
        value = sum((matrices[i-1] for i in t), sp.zeros(3)).det()
        ratio = -(49*a+18)/4 if t in lines else (49*a+26)/16
        assert sp.rem(value-ratio*det, h1, a) == 0
    print("Both tetrahedral identities over quadratic fields, and all 35 determinant ratios.")


def check_extra_minors(p, a, h, expected):
    if h == 1:
        assert (7*a*a+7*a+2) % p == 0
    else:
        assert (7*a*a+6*a+3) % p == (2*h-3+7*a) % p == 0
    n = 4+3*h
    mats = tetrahedron(a)
    mats[4:] = [(m*pow(h, -1, p)) % p for m in mats[4:]]
    forms = [(D*m).trace()+w for m in mats]
    frame = sp.Matrix([[l.diff(t) for t in ENTRIES+[w]] for l in forms])
    values = [int(frame.det()) % p, 32*(1-a)*pow(n, -1, p) % p]
    sextic = sp.Poly(pow(n, -1, p)*sum(j*(X.dot(m*X)+w)**3
                                        for j, m in zip([1]*4+[h]*3, mats)),
                      *V, w, modulus=p)
    assert all(all(i % 2 == 0 for i in e[:3]) for e in sextic.monoms())
    r, s, t = sp.symbols("R S T")
    g = sp.Poly.from_dict({(i//2, j//2, k//2, l): c
                           for (i, j, k, l), c in sextic.terms()}, (r, s, t, w),
                          modulus=p).as_expr()
    # Quadratic coefficient of the three partial derivatives in a single variable.
    values.append(int(3*g.coeff(r**3) - 3*g.coeff(r**2*s) + g.coeff(r*s*t)) % p)
    for restriction, variables in [({s: 0, t: 0}, (r, w)),
                                    ({t: 0}, (r, s, w)),
                                    ({t: s}, (r, s, w))]:
        k = len(variables)
        cols = [g.subs(restriction).diff(v)*m for v in variables
                for m in monomials(variables, k-1)]
        values.append(minor(variables, k+1, cols,
                            omit_cols=(11, 16, 17) if k == 3 else (), prime=p))
    dual = frame.inv_mod(p)
    q = [X.dot(D.subs(dict(zip(ENTRIES+[w], dual[:, j])))*X) for j in range(7)]
    c = dual[-1, :]
    # Disjoint lists of coefficients in the dual sextic and quartic.
    mons = monomials(V, 6)+[w*m for m in monomials(V, 4)]
    rows = []
    for i, j, k in combinations(range(7), 3):
        prod = q[i]*q[j]*q[k]
        pair = c[i]*q[j]*q[k] + c[j]*q[i]*q[k] + c[k]*q[i]*q[j]
        row = sp.Poly(prod+w*pair, *V, w, modulus=p)
        rows.append([int(row.coeff_monomial(mons[j])) for j in [*range(34), 38]])
    values.append(int(sp.Matrix(rows).det()) % p)
    assert values == expected
    print(f"Extra frame, determinant term, quadratic, smoothness and tangent mod {p}:", values)


def check_orders():
    a = -sp.Rational(1, 2)+sp.sqrt(-15)/30
    b = sp.conjugate(a)
    z = sp.simplify(sp.expand_complex((1+3*b)/(1+3*a)*(a/b)**2))
    assert z == (61+5*sp.sqrt(-15))/64 and sp.expand(z**6-1) != 0
    for n, stabilizer, bound in [(6, 360, 972), (7, 1080, 6804)]:
        dim = comb(n+2, 3)
        # Ordered triples of fixed weight: Cauchy--Schwarz for the last two.
        max_s = (n-1)**2 + 1
        assert 6*n*n + (n-6)*max_s + 3*n*(n-1) + 2*n < 6*dim
        assert 2*3**(n-1)*factorial(n) == bound*stabilizer
    assert sum(2*3**6*factorial(7)//d for d in [1080, 168, 24]) == 356724
    print("Frame determinant ratio:", z, "and lower bounds 972, 356724.")


if __name__ == "__main__":
    matrices_m, matrices_q, matrices_r = matrices()
    cubic = check_polar(matrices_m, matrices_q)
    check_minors(cubic, matrices_r)
    check_tetrahedral_identities()
    check_extra_minors(23, 8, 1, [20, 14, 16, 20, 11, 20, 10])
    check_extra_minors(19, 12, 7, [9, 11, 3, 12, 9, 12, 16])
    check_orders()
