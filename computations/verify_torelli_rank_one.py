"""Test the rank-one reconstruction for P_3 tensor M_2 -> M_5.

Over F_3 enumerate *all* projective alpha, using linear equations for beta.
The two nets of quadrics are diagonal and cyclic respectively. The projective
coordinates are dual to the monomial basis (no multinomial coefficients).
A second check uses the reduced diagonal discriminant in dimensions 6 and 7.
"""
from collections import Counter
from itertools import combinations_with_replacement as monomials, product
from math import comb, prod

P = 3


def lines(n):
    for i in range(n):
        for w in product(range(P), repeat=n-1-i):
            yield (0,)*i+(1,)+w


def rank(rows):
    echelon = {}
    for original in rows:
        row = list(original)
        for j, value in enumerate(row):
            if not value:
                continue
            if j not in echelon:
                echelon[j] = [x*pow(value, -1, P) % P for x in row]
                break
            row[:] = [(x-value*y) % P for x, y in zip(row, echelon[j])]
    return len(echelon)


def base_relations(alpha, groups, size):
    """beta restricted to v tensor P_2, before the linear relations H."""
    for pairs in groups:
        a, b = pairs[0]
        for c, d in pairs[1:]:
            row = [0]*size
            row[b] = alpha[a]
            row[d] = (row[d]-alpha[c]) % P
            yield row


def matrix(cyclic):
    """H_k, with q_k=x_k^2 or x_k^2+x_(k+1)x_(k+2) in F_3."""
    return [[[int(i == j == k)+2*int(cyclic and len({i, j, k}) == 3)
              for j in range(3)] for i in range(3)] for k in range(3)]


def fiber(alpha, relations, h, p2, p3):
    # Impose the shuffle relations for each of three basis vectors, followed
    # by the pullback of all H-column relations in V tensor P_5.
    size = len(p2)
    rows = [[0]*(i*size)+row+[0]*((2-i)*size)
            for i in range(3) for row in relations]
    for j in range(3):
        for u in monomials(range(3), 4):
            row = [0]*(3*size)
            for k, hk in enumerate(h):
                word = sorted(u+(k,))
                a, b = p3.index(tuple(word[:3])), p2.index(tuple(word[3:]))
                for i in range(3):
                    row[i*size+b] = (row[i*size+b]+alpha[a]*hk[i][j]) % P
            rows.append(row)
    return 3*size-rank(rows)


def check():
    p2 = list(monomials(range(3), 2))
    p3 = list(monomials(range(3), 3))
    groups = {}
    for a, u in enumerate(p3):
        for b, v in enumerate(p2):
            groups.setdefault(tuple(sorted(u+v)), []).append((a, b))
    expected = {tuple(prod(t[i] for i in m) % P for m in p3): t for t in lines(3)}
    seen = Counter()
    stats = [Counter(), Counter()]
    for alpha in lines(len(p3)):
        relations = list(base_relations(alpha, groups.values(), len(p2)))
        dim = len(p2)-rank(relations)
        seen[dim] += 1
        assert dim == int(alpha in expected)
        if not dim:
            continue
        t = expected[alpha]
        for cy in (0, 1):
            h = matrix(cy)
            evaluated = [[sum(t[k]*h[k][i][j] for k in range(3)) % P
                          for j in range(3)] for i in range(3)]
            d = fiber(alpha, relations, h, p2, p3)
            assert d == 3-rank(evaluated)
            stats[cy][d] += 1
    assert sum(seen.values()) == (P**10-1)//(P-1)
    print('alpha nullities:', dict(seen))
    print('fiber dimensions on v_3(P^2):', [dict(s) for s in stats])

    # Over the algebraic closure, restrict all quadratic monomials on P_3^*
    # to the union of the coordinate hyperplanes. Different monomials in t
    # survive independently, except those divisible by all coordinates.
    for n in (6, 7):
        cubics = list(monomials(range(n), 3))
        products = {tuple(sorted(u+v)) for u, v in monomials(cubics, 2)}
        assert len(products) == comb(n+5, 6)
        lost = sum(len(set(m)) == n for m in products)
        assert lost == int(n == 6)
        print(f'n={n}: {len(products)} sextics, {lost} extra relation(s)')
    print('OK: finite rank-one and monomial checks.')


if __name__ == '__main__':
    check()
