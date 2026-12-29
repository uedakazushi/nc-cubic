"""Rational tests of the reconstruction and linear action in section 30.

Requires SymPy.  The rank check for the colon is done in the ambient polynomial
ring, using only the even degree-six relations as the input to the recovery.
No dg equivalence or generic Torelli assertion is checked by this script.
"""
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import comb

import sympy as sp

from verify_multiple_veronese import P, basis, multiply, sparse_rank


def recover_blocks(n, r):
    """Check products with a linear form for every possible support of [x]."""
    b = n-6*r
    v = list(basis(r, b, 1))
    special = [x for x in basis(r, b, 3) if P in x]
    assert len(v) == n and len(special) == r
    for supp in product((0, 1), repeat=r):
        if not any(supp):
            continue
        active = [x for x, yes in zip(special, supp) if yes]
        vanishing, seen = [], set()
        for y in v:
            images = {multiply(x, y, r) for x in active} - {None}
            if not images:
                vanishing.append(y)
            # Distinct nonzero products live in separate basis coordinates,
            # hence no cancellation for arbitrary nonzero coefficients.
            assert not (seen & images)
            assert all(P in z for z in images)
            seen |= images
        assert len(vanishing) == (6 if sum(supp) == 1 else 0)
    print(f'N={n}, r={r}: nonempty supports checked = {2**r-1}')


def exponent_basis(deg, signs):
    """Six weight-one variables, one weight-two variable and two parities."""
    for power in range(deg//2+1):
        for term in combinations_with_replacement(range(6), deg-2*power):
            exponents = tuple(term.count(i) for i in range(6)) + (power,)
            if (sum(exponents[:3]) % 2, sum(exponents[3:6]) % 2) == signs:
                yield exponents


def colon_test():
    xs = sp.symbols('x0:3')
    ys = sp.symbols('y0:3')
    w = sp.Symbol('w')
    variables = xs+ys+(w,)
    # Modulo 7 the critical equations specialize to those for a sum of powers.
    # An equivariant shift of w mixes the recovered generators.
    shift = w+sum(x*x+y*y for x, y in zip(xs, ys))
    h = shift**3+sum(x**6+y**6+7*(x**4*y**2+x**2*y**4+shift*x*x*y*y)
                     for x, y in zip(xs, ys))
    even = {e: j for j, e in enumerate(exponent_basis(6, (0, 0)))}
    assert len(even) == 315
    h_w = h.diff(w)

    def vector(poly, columns):
        return {columns[e]: Fraction(c)
                for e, c in sp.Poly(poly, *variables, domain=sp.QQ).as_dict().items()}

    shifts = [u*v for block in (xs, ys)
              for u, v in combinations_with_replacement(block, 2)]+[w]
    rel = [vector(h_w*u, even) for u in shifts]
    rel += [vector(h.diff(u)*v, even) for block in (xs, ys)
            for u, v in product(block, repeat=2)]
    assert len(rel) == sparse_rank(rel) == 31
    assert len(even)-len(rel) == comb(13, 3)-2
    for a, block in enumerate((xs, ys)):
        odd = {e: j for j, e in enumerate(exponent_basis(5, (1-a, a)))}
        # Matrix of f -> (v_1 f,v_2 f,v_3 f) modulo I_6, evaluated by
        # adjoining three independent copies of the known degree-six relations.
        relations = [{(i, j): c for j, c in row.items()}
                     for i in range(3) for row in rel]
        images = []
        for e in odd:
            row = {}
            for i in range(3):
                exponent = list(e)
                exponent[3*a+i] += 1
                row[i, even[tuple(exponent)]] = 1
            images.append(row)
        rank = sparse_rank(relations+images)-len(relations)
        actual = [vector(h.diff(u), odd) for u in block]
        actual += [vector(u*h_w, odd) for u in block]
        recovered = [{k: c for j, c in col.items() for k in images[j]}
                     for col in actual]
        assert sparse_rank(recovered + relations) == len(relations)
        assert len(odd)-rank == sparse_rank(actual) == 6
        print(f'odd character {a+1}: dimension={len(odd)}, rank={rank}, kernel=6')
    print(f'N=13: invariant sextics={len(even)}, orbit={len(rel)}, slice=284')


def hessian_test():
    """Symmetrizers and explicit block transposition of a smooth cubic."""
    n = 12
    y = sp.symbols('y0:12')
    pairs = list(combinations_with_replacement(range(3), 2))
    index = {p: i for i, p in enumerate(pairs)}
    a, b = [sp.Matrix(3, 3, lambda i, j: y[k+index[tuple(sorted((i, j)))]])
            for k in (0, 6)]
    g = sum((x**3+z**3)/3+7*(x**2*z+x*z**2)
            for x, z in zip(a.diagonal(), b.diagonal()))
    f = a.det()+b.det()/4+g
    hessian = sp.hessian(f, y)
    constraints = []
    for i in range(n):
        for j in range(i):
            # Symmetry of M Hess(f) in each variable.
            for var in y:
                row = {}
                for k in range(n):
                    row[i, k] = hessian[k, j].coeff(var)
                    row[j, k] = -hessian[k, i].coeff(var)
                constraints.append(row)
    assert sparse_rank(constraints) == n*n-1
    print('N=12: dimension of Hessian symmetrizers = 1')
    p = sp.Matrix([[0, 1, 0], [0, 0, 1], [1, 0, 0]])
    q = sp.diag(-1, 1, 1)*p
    a1, b1 = q*b*q.T, p*a*p.T
    substitution = dict(zip(y, [mat[i, j] for mat in (a1, b1) for i, j in pairs]))
    assert sp.expand(g.xreplace(substitution)-g) == 0
    t, u = sp.symbols('t u')
    t1, u1 = q.det()*u, p.det()*t
    assert (t1, u1) == (-u, t)
    assert sp.expand(a1.det()/t1**2+b1.det()/u1**2-a.det()/t**2-b.det()/u**2) == 0
    print('block transposition and sign: (t,u) -> (-u,t)')


def main():
    for n, r in [(7, 1), (8, 1), (9, 1), (12, 2), (13, 2), (18, 3)]:
        recover_blocks(n, r)
    colon_test()
    hessian_test()


if __name__ == '__main__':
    main()
