"""Cubic sevenfolds. Test first and higher jets independently of the dimension counts."""
from itertools import combinations, combinations_with_replacement
from math import comb, prod

import sympy as sp

from verify_fano_monodromy import coeff, localization

X = sp.symbols("x:4")
A, B, C, D = X
PRIME = 1009


def mons(variables, d):
    return [prod(row) for row in combinations_with_replacement(variables, d)]


def matrix(variables, d, polynomials):
    keys = [sp.Poly(m, *variables).monoms()[0] for m in mons(variables, d)]
    data = [sp.Poly(f, *variables).as_dict() for f in polynomials]
    return sp.Matrix([[f.get(k, 0) for f in data] for k in keys])


def full_degree(variables, polynomials, degree):
    # Certify generation in a given degree over Q by a maximal minor modulo p.
    polynomials = [sp.Poly(f, *variables) for f in polynomials]
    columns = []
    for f in polynomials:
        for m in mons(variables, degree - f.total_degree()):
            v = sp.Poly(m, *variables).monoms()[0]
            columns.append({tuple(a+b for a, b in zip(u, v)):
                            (int(t.p)*pow(int(t.q), -1, PRIME)) % PRIME
                            for u, t in f.terms()})
    pivots = {}
    for col in columns:
        while col:
            u = min(col)
            c = col[u] % PRIME
            if not c:
                del col[u]
            elif u not in pivots:
                r = pow(c, -1, PRIME)
                pivots[u] = {v: t*r % PRIME for v, t in col.items()}
                break
            else:
                for v, t in pivots[u].items():
                    m = (col.get(v, 0)-c*t) % PRIME
                    if m:
                        col[v] = m
                    else:
                        col.pop(v, None)
    assert len(pivots) == comb(degree+len(variables)-1, len(variables)-1)
    return len(pivots)


def apolar(q):
    # Prescribe the rank-two functional [x0 x1] in degree 2.
    # Solve for Q5 rather than assuming a particular dual basis for degree 4.
    assert all(sp.Poly(f, *X).coeff_monomial(A*B) == 0 for f in q)
    mon = mons(X, 2)
    socle, = matrix(X, 4, [f*m for f in q for m in mon]).T.nullspace()
    pairing = (socle.T*matrix(X, 4, [m*n for m in mon for n in mon])).reshape(10, 10)
    target = sp.Matrix([int(m == A*B) for m in mon])
    v, params = pairing.gauss_jordan_solve(target)
    w = v.subs({s: 0 for s in params})
    assert pairing*w == target
    return sp.expand(sum(t*m for t, m in zip(w, mon)))


def homology(q, e):
    # H_0 and H_1 by direct ranks of the first two Koszul differentials over Q.
    h0, h1 = [], []
    for l in range(5):
        m = mons(X, l)
        out = matrix(X, l+2, [f*a for f in q for a in m])
        if l >= 2:
            prod_q = matrix(X, l, [f*a for f in q for a in mons(X, l-2)])
            h0.append(len(m)-prod_q.rank())
            cols = []
            for i, j in combinations(range(5), 2):
                for k in range(prod_q.cols//5):
                    v = sp.zeros(len(m)*5, 1)
                    v[i*len(m):(i+1)*len(m), :] = prod_q[:, j*(prod_q.cols//5)+k]
                    v[j*len(m):(j+1)*len(m), :] = -prod_q[:, i*(prod_q.cols//5)+k]
                    cols.append(v)
            incoming = sp.Matrix.hstack(*cols)
            assert (out*incoming).is_zero_matrix
            r = sp.polys.matrices.DomainMatrix.from_Matrix(incoming).rank()
        else:
            h0.append(len(m))
            r = 0
        h1.append(out.cols-sp.polys.matrices.DomainMatrix.from_Matrix(out).rank()-r)
    eps = int(e == 4)
    assert h0 == [1, 4, 5+eps, e, eps] and h1 == h0[::-1]
    assert h0[1]-h1[2]+h0[4] == -1
    return h0, h1


def jets(q, e, order=2):
    tangent = matrix(X, 3, [f*x for f in q for x in X])
    directions, dual = tangent.nullspace(), tangent.T.nullspace()
    assert len(directions) == len(dual) == e
    if not e:
        return 1
    t = sp.symbols("t:"+str(e))
    v = sp.Matrix.hstack(*directions)*sp.Matrix(t)
    u = [sum(v[4*i+j]*X[j] for j in range(4)) for i in range(5)]
    if order == 3:
        assert e == 4 and u[:4] == [0]*4
        g = u[4]**3
    else:
        # Coefficients of z_i z_j x_k indexed starting at 1.
        g = sum(u[i-1]*u[j-1]*x*((17*i*i+7*j*k+11*k*k+3*i*j+k) % 19-9)
                for i, j in combinations_with_replacement(range(1, 6), 2)
                for k, x in enumerate(X, start=1))
    obstructions = list(sp.Matrix.hstack(*dual).T*matrix(X, 3, [g]))
    assert all(sp.Poly(f, *t).total_degree() == order for f in obstructions)
    # A regular sequence of e forms of degree d has socle degree e(d-1).
    n = full_degree(t, obstructions, e*(order-1)+1)
    print("  order", order, "full rank", n)
    return order**e


def actions():
    # Integer matrices in the basis v, Jv, including the two different pairs.
    a, b = sp.Matrix([[1, 1], [0, 1]]), sp.Matrix([[1, 0], [-1, 1]])
    j = sp.Matrix([[0, -1], [1, -1]])
    unit = sp.eye(2)
    pairing = sp.Matrix([[0, -1], [1, 0]])
    assert j**3 == unit and unit+j+j**2 == sp.zeros(2)
    for v, m in zip((unit[:, 0], unit[:, 1]), (a, b)):
        assert m == unit-v*v.T*pairing
    assert a*b*a == b*a*b and (a*b)**3 == -unit
    g = b**2*a*b**2
    assert g == -a.inv() and g*a**16*g.inv() == a**16
    # Compare the two degree-seven Hilbert polynomials at eight integers.
    def o(t):
        return sp.binomial(t+8, 8)-sp.binomial(t+5, 8)
    for t in range(8):
        assert 27*sp.binomial(t+7, 7) == (3*sp.binomial(t+2, 3)-3*o(t-3)
                                         +15*o(t-2)-30*o(t-1)+27*o(t))
    cartan = (3*j[:, 0]).row_join(3*(j**2)[:, 0])
    assert cartan.det() == 9 and cartan.T*pairing*cartan == 9*pairing
    # A rank-one functor z |-> chi(U,z)V acts by the same elementary matrix.
    p = {(i, k): unit[:, k]*unit[:, i].T*pairing for i in range(2) for k in range(2)}
    assert abs(sp.Matrix.hstack(*(z.reshape(4, 1) for z in p.values())).det()) == 1
    for (i, k), u in p.items():
        for (l, m), v in p.items():
            assert u*v == pairing[i, m]*p[l, k]
    print("Cartan index 9; Euler, twists, four independent rank-one functors checked")


def growth():
    samples = []
    # q is rational, independent of the field used in the homogeneous rank tests.
    for q in (sp.Rational(1, 2), sp.Integer(1), sp.Integer(2)):
        for n in (4, 5):
            c = (n*q+(9-n)*q**2)/(1+q**3)
            samples.append(c)
            for sign in (1, -1):
                assert c >= 2 and q**(-sign)*(c-sp.Rational(1, 2)) > 1
    assert min(samples) == sp.Rational(26, 9)
    def factor(m):
        return sp.Rational(2**m, 1+9*m)
    # Check the exact lower bound used for a long block and b^2 a b^2.
    lower = factor(16)*factor(2)**2*factor(1)
    assert lower > 1 and 2*(1+9*16) > 1+9*17
    print("weighted minimum", min(samples), "block ratio", lower)


def translations(number):
    # The formula in K_0 for a plane, with s = 1-[O_X(-1)].
    s = sp.Symbol("s")
    normal = 1-(1-s)**3
    assert sp.rem((3+2*s+s*s)*normal+3*(-3*s+s*s), s**4, s) == 0
    assert number % 9 == 0 and number//3 == 107163
    assert 2*(number-1) == 642976

    # Keep the symbols d_i and u_D independent here so even the signs of the
    # translation terms are tested before passing to the relation.
    p = sp.zeros(4)
    p[0, 1], p[1, 0] = -1, 1
    v, w, d, u = (sp.eye(4)[:, i] for i in range(4))
    j = sp.Matrix.hstack(w, -v-w+u, d, u)
    assert j**3 == sp.eye(4) and j.T*p*j == p
    assert j*(v+d) == w+d and j**2*(v+d) == -v-w+d+u
    assert (sp.eye(4)+j+j**2)*(v+d) == u+3*d
    def trans(x):
        return sp.eye(4)-x*x.T*p
    for x, ell in [(v, d), (w, d), (-v-w, u), (-v-w, d+u)]:
        assert trans(x+ell)*trans(x).inv() == sp.eye(4)-ell*x.T*p
    assert trans(-v-w) == trans(v)*trans(w)*trans(v).inv()
    # Model the lattice in basis (d_1,...,d_{D-2},u_D). The change
    # of the last column of the identity to (-1,...,-1,-D/3) has determinant -D/3.
    for size in (9, 18, 27):
        embedding = sp.eye(size-1)
        embedding[:, -1] = sp.Matrix([-1]*(size-2)+[-size//3])
        assert embedding.det() == -size//3
        assert embedding*sp.ones(size-1, 1) == -size//3*sp.eye(size-1)[:, -1]
    print("translation rank", 2*(number-1), "index", number//3)


def kernel_classes(number):
    # Compute in a larger lattice N + L + L^* to retain both radical factors.
    # Composition uses only the alternating form on N + L. No quotient yet.
    p = sp.zeros(8)
    p[0, 1], p[1, 0] = -1, 1
    p[2:5, 5:8] = sp.eye(3)
    p[5:8, 2:5] = -sp.eye(3)
    unit = sp.eye(8)
    v, w, d, e, u = (unit[:, i] for i in range(5))

    def twist(x):
        return unit-x*x.T*p

    def lift(x, l):
        return twist(x+l)*twist(x).inv()

    samples = [(x, l) for x in (v, w, -v-w, 2*v+w)
               for l in (d, e, u, d+e, d+u, 2*u)]
    roots = []
    for x, l in samples:
        g = lift(x, l)
        assert g == unit-(l*x.T+x*l.T+l*l.T)*p
        assert g.T*p*g == p
        roots.append((x, l, g))
    g = unit
    a = sp.zeros(2, 3)
    b = sp.zeros(3)
    form = p[:2, :2]
    for i, (x, l, h) in enumerate(roots):
        y, m, k = roots[(5*i+7) % len(roots)]
        commutator = h*k*h.inv()*k.inv()
        assert commutator == unit+(x.T*p*y)[0]*(m*l.T+l*m.T)*p
        assert (commutator-unit)[:, :5].is_zero_matrix
        # beta(A,B) has row factor m and column factor l.
        c = x[:2, :]*l[2:5, :].T
        b = b-l[2:5, :]*l[2:5, :].T-c.T*form*a
        a = a+c
        g = g*h
        assert g[2:5, :2] == -a.T*form and g[2:5, 5:8] == b.T
        assert b-b.T == -a.T*form*a
        for j in range(8):
            z = sp.Matrix([(j >> r) & 1 for r in range(3)])
            assert (z.T*b*z)[0] % 2 == int(any(int(t) % 2 for t in a*z))

    # Fundamental tensor in the basis (d_1,...,d_{D-2},u_D).
    assert (number//3)**2-number//9 == number*(number-1)//9
    assert (number*(number-1)//9) % 2 == 0
    assert number*(number-1)//2-1 == 51677427815
    assert number//81 == 3969 and number % 81 == 0
    s = sp.Symbol("s")
    diagonal = 3*s**4+3*s**5+2*s**6+s**7
    assert sp.rem((1-(1-s)**3)*diagonal-9*s**5, s**9, s) == 0
    dual = sp.series(diagonal.subs(s, 1-1/(1-s)), s, 0, 8).removeO()
    twisted = sp.series(diagonal/(1-s)**2, s, 0, 8).removeO()
    assert dual == twisted
    for n in (9, 27):
        # Check orthogonal projection and tensor in standard coordinates.
        tau = sp.eye(n)-sp.ones(n, n)/n
        diff = sp.eye(n)[:, :n-1]-sp.eye(n)[:, n-1]*sp.ones(1, n-1)
        last = 3*tau[:, n-1]
        basis = diff[:, :n-2].row_join(last)
        rel = sp.Matrix([-1]*(n-2)+[-n//3])
        gram = sp.diag(*([1]*(n-2)+[-n//9]))+rel*rel.T
        assert basis*gram*basis.T == tau
        assert gram[0, 1] == 1 and all(t % 2 == 0 for t in gram.diagonal())
    print("kernel classes: traces, products, parity, center rank", number*(number-1)//2-1)


def main():
    degree = coeff(4, (3,))
    assert degree[0] == 321489
    assert all(degree == localization(4, (3,), j) for j in (1, 2))
    print("number", degree[0])
    squares = [x**2 for x in X]
    q = [A**2+B*C+C*D, B**2+A*D+C**2, C**2+A*C+B*D, D**2+A*D+B*C]
    assert full_degree(X, q, 5) == 56
    examples = {
        0: squares+[A*B+C*D],
        1: squares+[A*(B+C+D)],
        2: q+[apolar(q)],
        4: q+[0],
    }
    for e, data in examples.items():
        print("tangent dimension", e, "homology", homology(data, e))
        assert jets(data, e) == 2**e
    assert jets(examples[4], 4, 3) == 81
    print("local lengths 1, 2, 4, 16; triple section 81")
    actions()
    growth()
    translations(degree[0])
    kernel_classes(degree[0])


if __name__ == "__main__":
    main()
