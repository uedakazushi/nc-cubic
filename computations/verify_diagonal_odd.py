"""Independent counts for odd-order diagonal coefficients in all_diagonal_odd.tex.

Use a symplectic plane (Z/q)^2. The first count fixes a group element
and subtracts the Jacobian relations, allowing repeated variables.
The second chooses a set of moved coordinates and a square-free monomial.
Only the second uses the reduction in the lemma. This is a test on examples,
not an enumeration of the proper locus or a proof of the inequalities.
"""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import comb, lcm

from verify_diagonal_rotation import criterion


def orbit(q, x, y):
    t = (x % q, y % q)
    ans = [t]
    while True:
        t = tuple(-2*a % q for a in t)
        if t == ans[0]:
            return ans
        ans.append(t)


def weight(w, indices):
    return (sum(w[t][0] for t in indices), sum(w[t][1] for t in indices))


def determinant(x, y):
    return x[0]*y[1] - x[1]*y[0]


def signed_count(q, w, i):
    # Four indices: group element, eigenvalue, Jacobian monomial, relation.
    # The volume character is the sum of all fixed weights, not just
    # the weights of the variables occurring in the numerator.
    n, mod = len(w), lcm(3, q)
    ans = [0, 0]
    for g in product(range(q), repeat=2):
        h = [determinant(x, g)*(mod//q) % mod for x in w]
        for a in range(0, mod, mod//3):
            fixed = [t for t in range(n) if h[t] == a]
            degree, rem = divmod(len(fixed)-3*i, 2)
            if rem or not 0 <= degree <= 3:
                continue
            vol = weight(w, fixed)
            value = 0
            for loss, sign in [(0, 1), (2, -1)]:
                if loss > degree:
                    continue
                rels = [w[t] for t in fixed] if loss else [(0, 0)]
                for u in combinations_with_replacement(fixed, degree-loss):
                    mu = weight(w, u)
                    for rel in rels:
                        if all((vol[b]+mu[b]-rel[b]-g[b]) % q == 0 for b in range(2)):
                            value += sign
            assert value >= 0
            ans[int(any(3*x % mod for x in h))] += value
    return tuple(ans)


def sets_count(q, w, i):
    n, mod = len(w), lcm(3, q)
    c = [[determinant(x, y)*(mod//q) % mod for y in w] for x in w]
    d = (n-3*i)//2
    pairs, extras = set(), {}
    rows = [sum(row) % mod for row in c]
    for h in range(d+1):
        for moved in combinations(range(n), 2*(d-h)):
            fixed = [t for t in range(n) if t not in moved]
            part = [r - sum(row[j] for j in moved) for row, r in zip(c, rows)]
            for selected in combinations(fixed, h):
                z = [(a+sum(row[j] for j in selected)) % mod for a, row in zip(part, c)]
                a = z[fixed[0]]
                if (3*a % mod or any(z[j] != a for j in fixed)
                        or any(z[j] == a for j in moved)):
                    continue
                lam = [(x-a) % mod for x in z]
                if any(3*x % mod for x in lam):
                    assert d == 3 and h == 1 and selected[0] not in extras
                    extras[selected[0]] = sum(3*x % mod != 0 for x in lam)
                    continue
                m = [int(j in fixed)+int(j in selected) for j in range(n)]
                uv = tuple(frozenset(j for j in range(n)
                                     if (m[j]+sgn*(3*lam[j]//mod)) % 3 == 2)
                           for sgn in (1, -1))
                assert sum(map(len, uv)) == 2*d and uv not in pairs
                for u in uv:
                    assert all(3*a % q == 0 for a in weight(w, u))
                    if d == 3:
                        assert len(u) % 3 == 0
                pairs.add(uv)
    for (u, v), (x, y) in combinations(pairs, 2):
        assert (len(u ^ x)-len(v ^ y)) % 3 == 0
    if d == 3:
        invalid = sum(any(3*a % q for a in weight(w, s)) for s in combinations(range(n), 3))
        assert 2*invalid >= (n-3)*(n-2)
        assert len(pairs)+n < comb(n, 3)
    return (len(pairs), len(extras)), Counter(extras.values()), c, mod


def check(q, n, extra=()):
    w = [t for a in [(1, 0), (0, 1), *extra] for t in orbit(q, *a)]
    assert len(w) <= n
    w.extend([(0, 0)]*(n-len(w)))
    d = {0: 3, 1: 2, 2: 1}[n % 3]
    i = (n-2*d)//3
    if d == 3:
        assert signed_count(q, w, n//3) == (1, 0)
    assert i >= 1
    expected = signed_count(q, w, i)
    actual, sizes, c, mod = sets_count(q, w, i)
    assert actual == expected and sum(actual) < comb(n, d)
    for scale in (1, 4):  # even denominators can encode odd orders
        for marked in (False, True):
            data = criterion([[scale*x for x in row] for row in c], mod*scale, marked, [])
            assert not data['realizable_if_proper']
            assert data['deformation_connected_if_proper'] is False
    print(f'q={q:2}, N={n:2}, i={i}: {actual}, exceptional support sizes {dict(sizes)}')
    return sizes


def main():
    assert signed_count(9, orbit(9, 1, 0)+orbit(9, 0, 1), 2) == (0, 0)
    sizes = Counter()
    for q, n, extra in [(9, 7, []), (5, 8, []), (5, 9, []), (9, 9, [(-3, -3)]),
                        (9, 9, [(-1, -1)]), (5, 10, []), (9, 11, [(1, 0)]),
                        (5, 12, []), (7, 12, []), (9, 12, [(-1, -1)]),
                        (11, 12, []), (15, 12, [(5, 5)]), (9, 15, [(-3, -3)]),
                        (9, 18, [(1, 0), (0, 1), (1, 0), (0, 1)])]:
        sizes.update(check(q, n, extra))
    assert set(sizes) == {3, 4}
    print('OK: two counts agree, including exceptional supports of both sizes.')


if __name__ == '__main__':
    main()
