"""Exact checks for the mapping class group calculation, without -O."""

from itertools import combinations, combinations_with_replacement
from math import gcd, lcm, prod

DISC = (0, 0, 8)


def det3(u, v, w):
    a, b, c = u
    d, e, f = v
    g, h, i = w
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def index(columns):
    return gcd(*(det3(*t) for t in combinations(columns, 3)))


def lattice(d, a, w):
    # Original columns in (alpha^2, alpha*beta, beta^2 - signature).
    b = -a * d
    assert b % 2 == 0
    common = [
        (0, 0, -224),
        (d**2, -d * (b - 1), b**2 - 2 * b),
        (2 * d**2, -2 * d * b, 2 * b**2),
    ]
    if w:
        return common + [(6, -6, 8), (1, -3, 8), (-2 * d, b + 2 * d, -4 * b)]
    return common + [(24, 0, 0), (2, -2, 0), (-2 * d, b, 0)]


def quotient_order(d, a, w, c):
    if w:
        modulus = gcd(12, d)
        return modulus // gcd(modulus, (3 + a) * c)
    modulus = gcd(24, (1 if d % 2 == 0 else 2) * d)
    first = modulus // gcd(modulus, (1 + a) * c)
    second = 2 if d % 2 == 0 and a * c % 2 else 1
    return lcm(first, second)


def parameters(ds):
    d = prod(ds)
    nu = sum(t % 2 == 0 for t in ds)
    w = nu % 2
    a, rem = divmod(sum(t * t for t in ds) - 4 - len(ds) - w, 2)
    assert rem == 0 and a % 2 == nu * (nu + 1) // 2 % 2
    assert (-a * d - d * (1 if w else 2)) % (24 if w else 12) == 0
    c = 1 if a % 2 and ds not in [(2,), (2, 2)] else 2
    return d, a, w, c


def check(ds):
    d, a, w, c = parameters(ds)
    cols = lattice(d, a, w)
    z = (c, a * c, 0)
    full = index(cols)
    disk = index(cols + [DISC])
    generated = index(cols + [DISC, z])
    od, oz = full // disk, full // index(cols + [z])
    oq = quotient_order(d, a, w, c)
    assert disk == generated * oq
    assert 28 % od == 0 and (d // gcd(c, d)) % oq == 0
    nu3 = sum(t % 3 == 0 for t in ds)
    assert (oq % 3 == 0) == (nu3 > 0 and nu3 % 3 != 1)
    assert gcd(oq, 4) == gcd(oq, 8)
    if len(ds) == 1 or ds == (2, 2):
        assert oq == 1
    if len(ds) == 1 and d >= 3:
        exponent = [2, 2, 0, 1, 0, 1, 0, 2, 1, 2, 0, 1, 0, 1, 0, 2][d % 16]
        assert od == 2**exponent * (7 if d % 7 == 0 else 1)
    large = lcm(od, oz)
    small = od * oq // large
    assert large % small == 0
    return od, oq, small, large


def minor(A):
    """Bareiss, with positive leading pivots for the matrices used here."""
    if len(A) == 1:
        return A[0][0]
    B = [r.copy() for r in A]
    den = 1
    for i in range(len(B) - 1):
        v = B[i][i]
        assert v
        for j in range(i + 1, len(B)):
            for k in range(i + 1, len(B)):
                h = v * B[j][k] - B[j][i] * B[i][k]
                assert h % den == 0
                B[j][k] = h // den
        den = v
    return B[-1][-1]


def pair(x, y):
    return sum(a * d - b * c for a, b, c, d in zip(x[::2], x[1::2], y[::2], y[1::2]))


def word(vectors, h, signs, expected):
    """Coordinates are the symplectic pairs in H followed by e, eta."""
    vec = [v + [0, z] for v, z in zip(vectors, h, strict=True)]
    size = len(vec[0])
    for j in range(size):
        x = [int(i == j) for i in range(size)]
        ans = x.copy()
        if j == size - 2:
            ans[-1] += expected
        for v, s in zip(vec, signs, strict=True):
            a = s * pair(x, v)
            x = [b + a * c for b, c in zip(x, v)]
        assert x == ans
    return [
        [s if i == j else pair(u, v) if j < i else 0 for j, v in enumerate(vectors)]
        for i, (u, s) in enumerate(zip(vectors, signs))
    ]


def relations():
    p = [1, 0]
    q = [0, 1]
    word([p] * 4, [1, -1, 0, 0], [1, 1, -1, -1], 2)
    lines = [
        [int(i in subset) for i in (1, 0, 2, 0, 3, 0)]
        for r in (1, 2, 3)
        for subset in combinations((1, 2, 3), r)
    ]
    word(lines, [1] * 7, [1, 1, 1, -1, -1, -1, 1], 1)
    # Isotropic relations in the abelianisation, for even a and for (2, 2).
    def vec(a, b):
        return [a, 0, b, 0]

    vectors = [vec(3, 1), vec(3, -1), vec(1, 1), vec(1, -1)] + [vec(1, 0)] * 16
    word(vectors, [0] * 20, [1, 1] + [-1] * 18, 0)
    vectors = [vec(1, 1), vec(1, -1), vec(1, 0), vec(1, 0), vec(0, 1), vec(0, 1)]
    word(vectors, [1, 1, 1, 1, 1, -1], [1, 1, -1, -1, -1, -1], -2)
    T = word([p, q] * 6, [0] * 12, [1] * 12, 0)
    A = [
        [T[i][j] - T[i][j + 2] - T[i + 2][j] + T[i + 2][j + 2] for j in range(10)]
        for i in range(10)
    ]
    assert all(A[i][j] == A[j][i] for i in range(10) for j in range(10))
    assert [minor([row[:r] for row in A[:r]]) for r in range(1, 9)] == [
        2,
        3,
        4,
        4,
        4,
        3,
        2,
        1,
    ]
    for u in (8, 9):
        for v in (8, 9):
            rows = list(range(8)) + [u]
            cols = list(range(8)) + [v]
            assert minor([[A[i][j] for j in cols] for i in rows]) == 0


if __name__ == "__main__":
    relations()
    examples = {
        (2, 2): (1, 1, 1, 1),
        (2, 2, 2): (2, 2, 1, 4),
        (5,): (2, 1, 1, 2),
        (2, 4): (14, 2, 2, 14),
        (3, 3): (4, 3, 1, 12),
        (2, 2, 3): (1, 2, 1, 2),
        (2, 2, 2, 2): (4, 4, 4, 4),
        (6, 6): (1, 6, 1, 6),
        (12, 12): (4, 12, 4, 12),
    }
    for ds, result in examples.items():
        assert check(ds) == result
        print(ds, "disc, quotient, two invariant factors:", result)
    # In the 4- and 7-letter words the signatures before the common sign
    # are 0 and 1 respectively. Use the 6-letter word for (2, 2).
    # Compare integral lifts by lattice membership.
    for ds in examples:
        d, a, w, c = parameters(ds)
        cols = lattice(d, a, w)
        stamp = index(cols)
        J = 1 if c == 1 else 0
        if ds == (2, 2):
            c = J = -2
        for h in range(-4, 5):
            L = c * (1 + h * d) ** 2
            assert (a * a * L - J) % 8 == 0
            delta = L - c
            assert index(cols + [(delta, a * delta, a * a * delta)]) == stamp
    count = 0
    orders = set()
    for s in range(1, 7):
        for ds in combinations_with_replacement(range(2, 14), s):
            orders.add(check(ds)[1])
            count += 1
    assert orders == {1, 2, 3, 4, 6, 12}
    for d in range(2, 2 + 3 * 7 * 16):
        check((d,))
    print("OK:", count, "complete intersections and a full period for hypersurfaces")
