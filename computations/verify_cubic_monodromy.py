"""Finite tests for cubic-partners §§37–39. Python 3.10+, no dependencies.

Work in O/(p^2) using the basis (1, zeta). Pairing tests use integral
skew-adjoint matrices, not the predicted dimensions of the exceptions.
A separate three-dimensional model at 3 checks the whole permutation set.
"""
from itertools import combinations, product
from random import Random


def add(x, y):
    return x[0]+y[0], x[1]+y[1]


def neg(x):
    return -x[0], -x[1]


def mul(x, y):
    a, b = x
    c, d = y
    return a*c-b*d, a*d+b*c-b*d


def bar(x):
    return x[0]-x[1], -x[1]


def red(x, n):
    return x[0] % n, x[1] % n


zero, one, u, theta = (0, 0), (1, 0), (0, 1), (1, 2)


def skew(x, y, n):
    a = neg(mul(theta, mul(bar(x[10]), y[10])))
    for i in range(0, 10, 2):
        a = add(a, mul(bar(x[i]), y[i+1]))
        a = add(a, neg(mul(bar(x[i+1]), y[i])))
    return red(a, n)


def isotropic(rng, p):
    n = p*p
    z = [(rng.randrange(n), rng.randrange(n)) for i in range(11)]
    i = 2*rng.randrange(5)
    z[i] = (1+p*rng.randrange(p), z[i][1])
    a, b = z[i]
    # S(z,z)/theta is integral, linear in the second coordinate of z[i+1].
    q = sum(z[j][0]*z[j+1][1]-z[j][1]*z[j+1][0] for j in range(0, 10, 2))
    q -= mul(z[10], bar(z[10]))[0]
    c, d = z[i+1]
    z[i+1] = (c, (d-pow(a, -1, n)*q) % n)
    assert skew(z, z, n) == zero
    return z


def transvection(z, t, x, n):
    a = mul((t, 0), skew(z, x, n))
    return [red(add(xi, mul(a, zi)), n) for zi, xi in zip(z, x, strict=True)]


def tests(v, w, n):
    # H = SX is Hermitian for skew-adjoint X. For the last row to be
    # divisible by theta, use the diagonal entry 3m, and off-diagonal
    # entries theta and theta*zeta. The trace of X is theta times
    # m + sum b_{2i,2i+1}, where H_ij = a_ij + b_ij*zeta.
    # Return the zeta coefficients of v* H w = -S(Xv,w).
    prod = [[mul(bar(x), y) for y in w] for x in v]
    row = [prod[i][i][1] for i in range(10)]
    for i, j in combinations(range(11), 2):
        k = theta if j == 10 else one
        for t in [k, mul(k, u)]:
            val = add(mul(t, prod[i][j]), mul(bar(t), prod[j][i]))[1]
            if j < 10 and j == (i ^ 1) and t == u:
                val -= 3*prod[10][10][1]
            row.append(val)
    assert len(row) == 120
    return [x % n for x in row]


def ranks(rows, p, n):
    # Unit pivots by row operations over Z/n. All remaining rows are
    # multiples of p; divide by p and take rank over the prime field.
    pivots = {}
    residual = []
    for row in rows:
        for j, base in pivots.items():
            if row[j]:
                t = row[j]
                row = [(a-t*b) % n for a, b in zip(row, base, strict=True)]
        for j, x in enumerate(row):
            if x % p:
                t = pow(x, -1, n)
                pivots[j] = [t*a % n for a in row]
                break
        else:
            if n > p:
                residual.append([a//p for a in row])
    if n == p:
        return len(pivots)
    full = ranks(list(pivots.values()) + residual, p, p)
    return len(pivots), full-len(pivots)


def probe(p, unit):
    n = p*p
    rng = Random(77*p+unit)
    v = [one] + [zero]*10
    w = [zero]*11
    w[1 if unit else 2] = one
    rows = []
    for j in range(210):
        for _ in range(3):
            z = isotropic(rng, p)
            t = rng.randrange(1, n)
            v = transvection(z, t, v, n)
            w = transvection(z, t, w, n)
        assert skew(v, v, n) == skew(w, w, n) == zero
        assert skew(v, w, n) == (one if unit else zero)
        rows.append(tests(v, w, n))
    rank, extra = ranks(rows, p, n)
    print(p, int(unit), "unit and valuation-one pivots:", rank, extra)
    defect = (10+int(not unit) if p == 3 else int(p == 11 and not unit))
    assert (rank, extra) == (120-defect, defect)


def check_ramified_model():
    """Use one hyperbolic block instead of five, and enumerate modulo 3."""
    field = range(3)
    pairs = list(product(field, repeat=2))
    matrices = list(product(field, repeat=4))

    def mv(a, x):
        i, j, r, s = a
        return ((i*x[0]+j*x[1]) % 3, (r*x[0]+s*x[1]) % 3)

    def dot(x, y):
        return (x[0]*y[0]+x[1]*y[1]) % 3

    def det(x, y):
        return (x[0]*y[1]-x[1]*y[0]) % 3

    def shift(y, i, x):
        return ((y[0]+i*x[0]) % 3, (y[1]+i*x[1]) % 3)

    def canonical(x, y, t, z):
        return min((shift(zero, k, x), shift(shift(zero, k, y), j, x),
                    k*t % 3, (k*z+j*t) % 3) for k in (1, 2) for j in field)

    canon = {(x, y, t, z): canonical(x, y, t, z)
             for x, y, t, z in product(pairs[1:], pairs, field, field)
             if (2*det(x, y)-t*t) % 3 == 0}
    points = sorted(set(canon.values()))
    index = {v: j for j, v in enumerate(points)}
    assert len(canon) == 216 and len(points) == 36
    actions = {}
    for a in matrices:
        i, j, r, s = a
        if (i*s-j*r) % 3 != 1:
            continue
        inv = (s, -j, -r, i)
        ax, ay = mv(a, (1, 0)), mv(a, (0, 1))
        for d in pairs:
            # Solve the skew-Hermitian equations directly on columns.
            good_c = [c for c in pairs if (det(ax, c), det(ay, c)) == d]
            assert len(good_c) == 1
            c, = good_c
            good_b = []
            for b in matrices:
                bx, by = mv(b, (1, 0)), mv(b, (0, 1))
                if ((2*det(ax, bx)-d[0]**2) % 3 == 0
                        and (2*det(ay, by)-d[1]**2) % 3 == 0
                        and (det(ax, by)+det(ay, bx)-d[0]*d[1]) % 3 == 0):
                    good_b.append(b)
            assert len(good_b) == 3
            for b in good_b:
                w = (dot(d, mv(inv, c))-mv(inv, mv(b, one))[0]
                     - mv(inv, mv(b, u))[1]) % 3
                for h in pairs:
                    perm = []
                    for x, y, t, z in points:
                        image = (mv(a, x), shift(shift(mv(a, y), 1, mv(b, x)), t, c),
                                 (dot(d, x)+t) % 3,
                                 (dot(h, x)+dot(d, y)+z+w*t) % 3)
                        perm.append(index[canon[image]])
                    assert len(set(perm)) == 36
                    actions[tuple(perm)] = actions.get(tuple(perm), 0)+1
    assert len({perm[0] for perm in actions}) == 36
    # Unlike rank 11, rank 3 is divisible by 3: scalar u has determinant one.
    assert set(actions.values()) == {3}
    assert len(actions) == 1944 and sum(actions.values()) == 5832
    print("Ramified rank 3: 5832 elements, 1944 actions on 36 points")



if __name__ == "__main__":
    for prime in (2, 3, 5, 7, 11, 13):
        for nonzero in (False, True):
            probe(prime, nonzero)
    check_ramified_model()
