"""Exact checks for multiple_veronese_smoothing.tex (requires SymPy).

These are finite tests of commutative algebra and of the proposed presentation.
They do not verify dg Morita equivalences or relative smoothness.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import comb

import sympy as sp


# Ordered basis of a single diagonal block.  Parameterize the lift by
# sum(d_ii^3)/3, so P^2 = -v_1^4 v_2^4 v_3^4 and P*v_i*v_j = 0.
UNIT = (0, 0, 0)
P = (-1, -1, -1)
BLOCK = [e for e in product(range(5), repeat=3) if sum(e) % 2 == 0] + [P]
WEIGHT = {e: (3 if e == P else sum(e)//2) for e in BLOCK}


def basis(r, b, degree):
    """Separate r triples from the b variables w, each square-zero."""
    if r:
        for x in BLOCK:
            if WEIGHT[x] <= degree:
                for tail in basis(r-1, b, degree-WEIGHT[x]):
                    yield (x,)+tail
    elif b:
        for i in range(min(1, degree)+1):
            for tail in basis(0, b-1, degree-i):
                yield (i,)+tail
    elif degree == 0:
        yield ()


def block_product(x, y):
    if x == P or y == P:
        if x == y:
            return (4, 4, 4)
        return P if UNIT in (x, y) else None
    z = tuple(i+j for i, j in zip(x, y))
    return z if max(z) < 5 else None


PRODUCT = {(x, y): block_product(x, y) for x, y in product(BLOCK, repeat=2)}


def multiply(x, y, r):
    """Monomial support, dropping only nonzero factors +/-1."""
    z = []
    for i, (a, b) in enumerate(zip(x, y)):
        if i < r:
            out = PRODUCT[a, b]
            if out is None:
                return None
        else:
            out = a+b
            if out > 1:
                return None
        z.append(out)
    return tuple(z)


def product_test(n, r):
    b = n-6*r
    three = list(basis(r, b, 3))
    six = set(basis(r, b, 6))
    assert len(three) == comb(n, 3) and len(six) == comb(n, 6)
    # For each degree-six monomial coordinate, the matrix on degree three
    # has at most one entry per row. Its exact rank is the count below.
    ranks = Counter()
    min_image = len(three)
    for x in three:
        row = set()
        for y in three:
            z = multiply(x, y, r)
            if z is None:
                continue
            assert z not in row
            row.add(z)
            ranks[z] += 1
        min_image = min(min_image, len(row))
    assert set(ranks) == six
    small = {m for m, rank in ranks.items() if rank <= 2}
    assert small == {m for m in six if P in m}
    assert len(small) == r*comb(n-6, 3)-comb(r, 2)
    if n < 9:
        assert (min_image == 1) == (r == 1)
    print(f'N={n:2d} r={r}: degree 3,6 = {len(three)},{len(six)}; '
          f'rank <=2 coordinates = {len(small)}; smallest basis image = {min_image}')


def coupled_pair():
    """A sextic in two variables, repeated in the three pairs (v_1i, v_2i)."""
    x, y = sp.symbols('x y')
    f = (x**6+y**6)/3+sp.Rational(7, 2)*x**4*y**2
    gx, gy = f.diff(x), f.diff(y)
    ma, mb = sp.cancel(gx/(2*x)), sp.cancel(gy/(2*y))
    g = sp.groebner([gx, gy], x, y, order='grevlex', domain=sp.QQ)
    assert g.is_zero_dimensional
    # Use the rectangular basis and check it by reduction, without assuming
    # it is a Groebner basis of standard monomials.
    mon = [x**a*y**b for a, b in product(range(5), repeat=2)]

    def rank(q):
        entries = [sp.Poly(g.reduce(sp.expand(q*m))[1], x, y).as_dict()
                   for m in mon]
        keys = sorted(set().union(*entries))
        return sp.Matrix([[col.get(k, 0) for k in keys] for col in entries]).rank()

    ranks = [rank(t) for t in (1, ma, mb, ma*mb)]
    assert ranks == [25, 5, 5, 1]
    assert not g.reduce(x*ma)[1] and not g.reduce(y*mb)[1]
    assert g.reduce(sp.expand(ma*mb))[1]
    print('Mixed binary sextic, ranks of 1, M_1, M_2, M_1*M_2 over Q:', ranks)
    print('Tensor cube before taking invariants:', [a**3 for a in ranks])


def sparse_rank(rows):
    """Exact row reduction over Q, with integer and tuple column indices."""
    pivots = {}
    for row in rows:
        v = {j: Fraction(c) for j, c in row.items() if c}
        while v:
            j = min(v)
            if j not in pivots:
                pivots[j] = {i: c/v[j] for i, c in v.items()}
                break
            coeff = v[j]
            for key, value in pivots[j].items():
                updated = v.get(key, 0)-coeff*value
                if updated:
                    v[key] = updated
                else:
                    v.pop(key, None)
    return len(pivots)


def two_parameters():
    """Degree-three relations on the origin, each axis and the punctured locus."""
    variables = sp.symbols('d0:12')
    pairs = list(combinations_with_replacement(range(3), 2))
    index = {p: i for i, p in enumerate(pairs)}
    matrices = [sp.Matrix(3, 3, lambda i, j: variables[6*a+index[tuple(sorted((i, j)))]])
                for a in range(2)]
    a, b = matrices
    g = sum((x**3+y**3)/3+sp.Rational(7, 2)*x**2*y
            for x, y in zip(a.diagonal(), b.diagonal()))
    grads = [sp.diag(*(g.diff(x) for x in d.diagonal())) for d in matrices]
    trace = [(d*m).trace()/3 for d, m in zip(matrices, grads)]
    # Two additional columns are the normal lifts P_1 and P_2.
    cubics = list(combinations_with_replacement(range(12), 3))
    columns = {m: col for col, m in enumerate(cubics)}
    assert len(columns) == 364

    def vector(f):
        out = {}
        for term, coeff in sp.Poly(f, *variables, domain=sp.QQ).terms():
            if coeff:
                mono = tuple(i for i, a in enumerate(term) for _ in range(a))
                out[columns[mono]] = Fraction(coeff)
        return out

    def lift(m):
        out = []
        for h, powers in enumerate(m):
            indices = [i for i, power in enumerate(powers) for _ in range(power)]
            out.extend(6*h+index[i, j] for i, j in zip(indices[::2], indices[1::2]))
        return {columns[tuple(out)]: 1}

    lifts = [lift(v) for v in basis(2, 0, 3) if P not in v]
    assert len(lifts) == 218
    normals = [{364+i: 1} for i in range(2)]
    for t in [(0, 0), (0, 2), (1, 0), (1, 2)]:
        rel, gradient = [], []
        for k, (d, m, p) in enumerate(zip(matrices, grads, trace)):
            q = d.adjugate()+t[k]**2*m
            gradient.extend(vector(q[i, j]*x) for i, j in pairs for x in variables)
            rel.extend(vector(v) for v in (d*m-p*sp.eye(3)))
            rel.append({**vector(p), 364+k: -t[k]})
        full = gradient+rel
        assert sparse_rank(full) == 146
        assert sparse_rank(full+lifts+normals) == 366
        proj = [{k: v for k, v in row.items() if k >= 364} for row in full]
        defect = 2-sparse_rank(proj)
        assert defect == t.count(0)
        if not defect:
            assert sparse_rank(gradient) == 144
            normal_cubics = [vector(2*p/u) for p, u in zip(trace, t)]
            assert sparse_rank(gradient+lifts+normal_cubics) == 364
        print(f't={t}: rank(relations)=146, rank(cubic image)={220-defect}, '
              f'cokernel={defect}')


def main():
    assert len(BLOCK) == 64
    for n in (7, 8, 9, 12, 13, 18):
        for r in range(n//6+1):
            product_test(n, r)
    coupled_pair()
    two_parameters()


if __name__ == '__main__':
    main()
