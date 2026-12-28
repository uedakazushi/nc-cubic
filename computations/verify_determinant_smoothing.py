"""Finite exact checks for the determinant construction, 2026-12-28 v100."""
from itertools import combinations_with_replacement as multisets
from math import comb, gcd
from functools import lru_cache
import sympy as s
from sympy.polys.matrices import DomainMatrix

u1, u2, u3, b, c, z, w, T = s.symbols("u1 u2 u3 b c z w T")
D = s.Matrix([[u1, b, c], [b, u2, z], [c, z, u3]])
f = D.det()
I, O = s.eye(3), s.zeros(3)
basis = I.columnspace()


def block(a, b, c, d):
    return a.row_join(b).col_join(c.row_join(d))


def cross(v):
    x, y, z = v
    return s.Matrix([[0, -z, y], [z, 0, -x], [-y, x, 0]])


def assert_zero(matrix):
    assert all(s.expand(entry) == 0 for entry in matrix)


def check_end():
    y = s.Symbol("s")
    eps = s.Matrix([[0, 0], [1, 0]])
    theta = eps.T - T*eps
    dy = y*(eps.T + T*eps)
    assert_zero(dy*dy - T*y**2*s.eye(2))
    assert_zero(theta*dy + dy*theta)
    assert_zero(theta*theta + T*s.eye(2))
    assert_zero(eps*dy + dy*eps - y*s.eye(2))
    print("Square variable: curvature, odd cycle, square -T and contraction.")
    d = block(O, D, T * D.adjugate(), O)
    assert_zero(d * d - T * f * s.eye(6))
    for x in (u1, u2, u3, b, c, z):
        h = d.diff(x)
        assert_zero(d * h + h * d - T * f.diff(x) * s.eye(6))
    J = [block(O, cross(a), -T * cross(D * a), O) for a in basis]
    for i, a in enumerate(basis):
        assert_zero(d * J[i] + J[i] * d)
        for j, a2 in enumerate(basis):
            h = block(O, O, -T * a2 * a.T, O)
            assert_zero(J[i]*J[j] - T*D[i, j]*s.eye(6) - d*h - h*d)
    assert_zero(D.adjugate().adjugate() - f * D)
    print("End(L): curvature, 6 primitives, 3 odd cycles, 9 ordered products.")


def check_syzygies():
    mat = [a*a2.T for a in basis for a2 in basis]
    sl = [m for m in mat if m.trace() == 0] + [mat[0]-mat[4], mat[4]-mat[8]]
    entries = list(multisets(range(3), 2))
    variables = [D[i, j] for i, j in entries]

    def vec(m):
        return s.Matrix([m[i, j].coeff(x) for i, j in entries for x in variables])

    images = [x*D+D*x.T for x in sl]
    assert s.Matrix.hstack(*map(vec, images)).rank() == 8
    assert all(s.expand((m*D.adjugate()).trace()) == 0 for m in images)
    assert s.Matrix.hstack(*[s.Matrix(D*cross(a)).reshape(9, 1) for a in basis]).rank() == 3
    for a in basis:
        x = D*cross(a)
        assert s.expand(x.trace()) == 0
        assert_zero(x*D+D*x.T)

    def dim(k):
        return comb(k+5, 5) if k >= 0 else 0

    for n in range(12):
        assert dim(n)-6*dim(n-2)+8*dim(n-3)-3*dim(n-4) == comb(2*n+2, 2)
    print("Symmetric minors: 8 first and 3 second syzygies, Hilbert through 11.")


def check_pullback():
    v = s.symbols("v1 v2 v3")
    vector = s.Matrix(v)
    subst = {D[i, j]: v[i]*v[j] for i in range(3) for j in range(3)}
    for n in (4, 6):
        count = 0
        for indices in multisets(range(3), n):
            ids = list(indices)
            i = next(k for k in ids if ids.count(k) >= 2)
            ids.remove(i)
            ids.remove(i)
            lift = D[i, i]*s.prod(D[a, a2] for a, a2 in zip(ids[::2], ids[1::2]))
            assert lift.subs(subst) == s.prod(v[j] for j in indices)
            count += 1
        assert count == comb(n+2, 2)
    # vcd:ex:non-sign and a diagonal control.
    for k in (5, 0):
        g = w**3 + k*w*u1*b + u1**3 + u2**3 + u3**3
        H = g.subs(subst)
        M = s.Matrix(3, 3, lambda i, j: g.diff(D[i, j])/(1 if i == j else 2))
        m = M.subs(subst)
        assert_zero(2*m*vector-s.Matrix([H.diff(x) for x in v]))
        J = s.groebner([H.diff(x) for x in (*v, w)], *v, w, order="grevlex", domain=s.QQ)
        normal = lambda p: J.reduce(s.expand(p))[1]
        assert J.is_zero_dimensional
        assert normal(m.det()) != 0 and normal(w*m.det()) != 0
        assert all(normal(x*m.det()) == 0 for x in v)
        assert normal((vector.T*m*vector)[0]) == 0
        print("Jac(H), k =", k, ": det M and w det M survive, all v_i det M vanish.")
    print("Linear lifts of all 15 quartic and 28 sextic monomials.")


@lru_cache(None)
def polar(ids):
    """The symmetric average over pairings with multiplicities."""
    if not ids:
        return s.S.One
    return sum(D[ids[0], ids[j]]*polar(ids[1:j]+ids[j+1:])
               for j in range(1, len(ids)))/(len(ids)-1)


def check_equivariance():
    # Infinitesimal GL3 checks on all nine matrix units.  The center -I
    # and coordinate permutation provide additional finite transport tests.
    y = [u1, u2, u3, b, c, z, w]
    mon = [tuple(m) for k in (4, 6) for m in multisets(range(3), k)]
    lifted = [polar(m) for m in mon]
    v = s.Matrix(s.symbols("v1 v2 v3"))
    subst = {D[i, j]: v[i]*v[j] for i in range(3) for j in range(i, 3)}
    for m, h in zip(mon, lifted):
        assert s.expand(h.subs(subst) - s.prod(v[i] for i in m)) == 0
        G = h*w if len(m) == 4 else h
        assert s.expand(sum(d*G.diff(d) for d in y)-3*G) == 0
    adj = D.adjugate()
    d = block(O, D, T*adj, O)
    J = lambda a: block(O, cross(a), -T*cross(D*a), O)
    for i in range(3):
        for j in range(3):
            A = basis[i]*basis[j].T
            delta = A*D+D*A.T
            vec = [delta[0, 0], delta[1, 1], delta[2, 2],
                   delta[0, 1], delta[0, 2], delta[1, 2]]
            def act(p):
                return sum(p.diff(x)*dx for x, dx in zip(y, vec) if dx)
            C = block(A, O, O, A.trace()*I-A.T)
            assert_zero(C*d-d*C-d.applyfunc(act)+A.trace()*d)
            for a in basis:
                assert_zero(C*J(a)-J(a)*C-J(a).applyfunc(act)+J(A.T*a))
            for m, h in zip(mon, lifted):
                target = sum(polar(tuple(sorted(m[:k]+(j,)+m[k+1:])))
                             for k, e in enumerate(m) if e == i)
                assert s.expand(act(h)-target) == 0
    for g in [-I, I[:, [1, 0, 2]], s.Matrix([[2, 1, 0], [0, 1, 2], [0, 0, 3]])]:
        chi = g.det()
        C = block(g, O, O, chi*g.inv().T)
        x = g*D*g.T
        sigma = {D[i, j]: x[i, j] for i in range(3) for j in range(i, 3)}
        assert_zero(chi*C*d*C.inv()-d.xreplace(sigma))
        for a in basis:
            assert_zero(C*J(a)*C.inv()-J(g.inv().T*a).xreplace(sigma))
    print("GL3: 9 generators on 43 polarizations, d, J; 3 finite changes.")


def check_periods_and_weights():
    for d in [3, 6]:
        for m in range(-31, 32):
            for h in range(-10, 11):
                for j in range(d):
                    a = (j-m) % d
                    k = (m-j+a)//d
                    q, b0 = divmod(a+h, d)
                    assert m-k*d == j-a
                    for i in range(d):
                        n = j-i+h-m
                        assert n+k*d-q*d == b0-i
    # Two degree computations for the character: total degree and
    # restriction to B4=0 (two branches counted with multiplicity).
    multideg = [5*5*4]*3+[5**3]
    weight = (5*5*5*4+multideg[0])//2
    assert weight == 300 and 3*weight == 6*2*3*(6-1)**2
    assert sum(gcd(m, weight) == 1 for m in range(weight)) == 80
    print("Periods 3,6: indices in finite range. Discriminant weight 300, 80 unit classes.")


def check_inertia():
    # Alternative necessary conditions at two stack points.  Smoothness
    # is tested on the affine charts of the weighted cone outside zero.
    v1, v2, v3 = s.symbols("v1 v2 v3")
    variables = (v1, v2, v3, w)
    for order, F in [(6, v1**6+v2**6+v3**6+w**3),
                     (5, v1**5*v2+v2**6+v3**6+w**3)]:
        assert all(e[0] % order == 0 for e in s.Poly(F, *variables).monoms())
        partials = [F.diff(x) for x in variables]
        for x in variables:
            J = s.groebner(partials+[x-1], *variables, domain=s.QQ)
            assert J.contains(s.S.One)
    for m in range(300):
        assert (gcd(m, 300) == 1) == all(
            any(m*n % r == 1 for n in range(r)) for r in (5, 6))
    print("Smooth inertia examples: orders 5,6 and determinant-root congruences.")


def check_tangent():
    # A single exact specialization outside the sign locus. A nonzero minor
    # modulo a prime is a certificate of the same lower bound over Q.
    v = s.symbols("v1 v2 v3")
    y = [u1, u2, u3, b, c, z, w]
    g = w**3 + 5*w*u1*b + u1**3 + u2**3 + u3**3
    H = g.subs({D[i, j]: v[i]*v[j] for i in range(3) for j in range(3)})

    def monomials(n):
        for j in range(1+n//2):
            for indices in multisets(range(3), n-2*j):
                yield w**j * s.prod(v[i] for i in indices)

    lifts = []
    polarized = []
    for j in (0, 1):
        for indices in multisets(range(3), 6-2*j):
            ids = list(indices)
            polarized.append(w**j*polar(tuple(indices)))
            i = next(a for a in indices if indices.count(a) >= 2)
            ids.remove(i)
            ids.remove(i)
            lifts.append(w**j*D[i, i]*s.prod(D[a, aa] for a, aa in zip(ids[::2], ids[1::2])))

    def matrix(polys, variables, monoms):
        rows = []
        for p in polys:
            poly = s.Poly(p, *variables)
            rows.append([poly.coeff_monomial(m) for m in monoms])
        return s.Matrix(rows)

    j6 = [H.diff(w)*a for a in monomials(2)] + [H.diff(a)*aa for a in v for aa in v]
    units = [m for m in monomials(6) if m.as_powers_dict()[w] < 2]
    pivots = matrix(j6 + units, (*v, w), list(monomials(6))).T.rref()[1]
    assert len(pivots) == 50 and pivots[:16] == tuple(range(16))
    selected = [lifts[i-16] for i in pivots[16:]]
    cubic = f+g
    tangent = [cubic.diff(x)*yy for x in y for yy in y] + selected + [-2*f]
    c3 = [s.prod(m) for m in multisets(y, 3)]
    rows = matrix(tangent, y, c3)
    assert rows.shape == (84, 84)
    rank = DomainMatrix.from_Matrix(rows).convert_to(s.GF(101)).rank()
    assert rank == 84
    more = [polarized[i-16] for i in pivots[16:]]
    polar_rows = matrix(tangent[:49]+more+[-2*f], y, c3)
    # 15 pairings for sextics and 3 for quartics. Both are units mod 101.
    assert DomainMatrix.from_Matrix(15*polar_rows).convert_to(s.GF(101)).rank() == 84
    print("Same full-rank test with complete polarization.")
    print("Non-sign example at t=1: 49 orbit, 34 coefficient, 1 normal columns, rank 84 mod 101.")


def check_marked_tangent():
    # Linearize principal minors and the cubic relation simultaneously.
    # Allow all 49 changes of degree-one generators.
    v = s.symbols("v1 v2 v3")
    y = [u1, u2, u3, b, c, z, w]
    variables = (*v, w)
    sub = {D[i, j]: v[i]*v[j] for i in range(3) for j in range(i, 3)}
    def monoms(d):
        return [w**j*s.prod(a) for j in range(1+d//2)
                for a in multisets(v, d-2*j)]
    m2, m4, m6 = map(monoms, (2, 4, 6))
    def vec(p, mons):
        co = s.Poly(p, *variables, domain=s.QQ)
        return [co.coeff_monomial(m) for m in mons]
    minors = [D[i, i]*D[j, j]-D[i, j]**2
              for i, j in ((0, 1), (1, 2), (0, 2))]
    for a in (0, 5):
        g = w**3+a*w*u1*b+u1**3+u2**3+u3**3
        H = g.subs(sub)
        # Allow one multiple of H_w per minor, and the 16 relations of weight 6.
        columns = []
        for j in range(3):
            columns.append([0]*(22*j)+vec(H.diff(w), m4)+[0]*(22*(2-j)+50))
        j6 = [H.diff(w)*m for m in m2]+[H.diff(i)*j for i in v for j in v]
        columns += [[0]*66+vec(p, m6) for p in j6]
        for d in y:
            deriv = [r.diff(d).subs(sub) for r in minors+[g]]
            for m in m2:
                columns.append(sum((vec(q*m, m4) for q in deriv[:3]), [])
                               +vec(deriv[3]*m, m6))
        A = s.Matrix(columns).T
        assert A.shape == (116, 68) and A.rank() == 52
        assert A[:66, :].rank() == 36
        B = s.Matrix([[0]*66+vec(p, m6) for p in m6
                      if p.as_powers_dict()[w] < 2]).T
        assert B.cols == 43 and A.row_join(B).rank() == 86
        print(f"Marked tangent over Q (quartic coefficient {a}): "
              "quadratic block rank 36, ranks 52 -> 86, gain 34.")
    for m in range(1, 301):
        roots = [a for a in range(300) if a*m % 300 == 1]
        assert len(roots) == int(gcd(m, 300) == 1)
        assert (1 in roots) == (m == 1)
    assert 43*7 % 300 == 1
    print("All 300 contact residues and their possible determinant powers.")


def check_sectors():
    # Independent Fermat monomial count, including each non-identity graph.
    for d, weights, shift in ((3, (1,)*7, 1), (6, (1, 1, 1, 2, 3), 2)):
        def sector(h, k, q):
            fixed = [w for w in weights if w*h % d == 0]
            c = len(weights)-len(fixed)
            b = sum(weights)-sum(fixed)
            if (q-c) % 2:
                return 0
            polynomial = {0: 1}
            for w in fixed:
                new = {}
                for degree, count in polynomial.items():
                    for power in range(d//w-1):
                        n = degree+w*power
                        new[n] = new.get(n, 0)+count
                polynomial = new
            return polynomial.get(k+b+d*((q-c)//2), 0)

        graded = [[sector(h, j*shift, 0) for h in range(d)] for j in range(8)]
        assert [sum(row) for row in graded] == [comb(7, j) for j in range(8)]
        assert [(j, h, row[h]) for j, row in enumerate(graded)
                for h in range(1, d) if row[h]] == (
                    [] if d == 3 else [(3, 3, 1), (4, 3, 1)])
        assert graded[3][0] == (35 if d == 3 else 34)
        hh = [[sector(h, 0, q) for h in range(d)] for q in range(3)]
        assert [sum(row) for row in hh] == [1, 0, 35]
        assert hh[2] == ([35, 0, 0] if d == 3 else [34, 0, 0, 1, 0, 0])
        print(f"Fermat degree {d}: graded dimensions, HH^0,1,2, identity and extra graphs.")

    def sign(p):
        return (-1)**(p*(p+1)//2)
    for p in range(8):
        if p < 7:
            assert -(-1)**p*sign(p)*sign(p+1) == 1
        if p:
            assert -(-1)**p*sign(p)*sign(p-1) == -1
    print("Koszul dual differential signs through exterior degree seven.")



if __name__ == "__main__":
    check_sectors()
    check_end()
    check_syzygies()
    check_pullback()
    check_equivariance()
    check_periods_and_weights()
    check_inertia()
    check_tangent()
    check_marked_tangent()
    print("Finite algebra checks only. No assertion of categorical smoothness by computation.")
