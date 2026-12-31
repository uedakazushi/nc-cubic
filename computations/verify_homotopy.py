"""Checks for complete-intersection-monodromy.tex. Run without -O."""

from itertools import combinations_with_replacement
from math import comb, gcd, prod


def quotient(numerator, poles):
    """Divide by prod (1 - a*t) up to the supplied degree."""
    out = list(numerator)
    for a in poles:
        for i in range(1, len(out)):
            out[i] += a * out[i-1]
    return out


def check_numbers(k, degrees):
    s = len(degrees)
    x = [a - 1 for a in degrees]
    d = prod(degrees)
    h = quotient([1] + [0]*(2*k-1), x)
    r = h[k]
    # Use both the first and the last equation for the conormal bundle.
    for j in {0, s-1}:
        num = [comb(k+s-1, i) * x[j]**i for i in range(k+1)]
        assert r == quotient(num, [a - x[j] for a in x])[-1]
    nu = sum(a % 2 == 0 for a in degrees)
    assert r % 2 == comb(k+nu-1, k) % 2
    c = quotient([comb(2*k+s, i) for i in range(2*k)], [-a for a in degrees])
    b = 2*k - d*c[-1]
    assert b == sum((-1)**(2*k-1-i) * (2*k-i) * (d*t - (i == 0))
                    for i, t in enumerate(h))
    assert b % 2 == 0 and b >= 2*(r-1)
    assert (b == 2*(r-1)) == (degrees in ((2,), (2, 2)))
    if s > 1:
        assert all(h[j]-h[j-1] >= h[j-1]-(h[j-2] if j > 1 else 0)
                   for j in range(1, len(h)))
    return r, b


def commutator(r, d):
    """Coordinates E, F, eta, with <F_i,E_j> = delta_ij."""
    g = r  # r-1 isotropic directions and one extra hyperbolic plane
    c = 1 + r % 2
    a = ([1, 1, -2] if r % 2 else []) + [1, -1]*((r-3*(r % 2))//2)
    assert len(a) == r and sum(a) == 0
    eye = [[int(i == j) for i in range(2*g+1)] for j in range(2*g+1)]
    delta = eye[:r-1] + [[-1]*(r-1) + [0]*(2*g+1-r) + [1]]
    v = [0]*g + a[:-1] + [0, 0]

    def pairing(x, y):
        return sum(x[g+i]*y[i] - x[i]*y[g+i] for i in range(g))

    def trans(x, y, n):
        m = n * pairing(x, y)
        z = [t + m*u for t, u in zip(x, y)]
        z[-1] %= d
        return z

    def move(x, n):
        for w, t in zip(delta, a):
            x = trans(x, w, n*c//t)
        return x

    assert [pairing(v, y) for y in delta] == a
    assert move(v, 1) == v[:-1] + [c % d]
    for x in eye:
        z = move(trans(move(trans(x, v, -1), -1), v, 1), 1)
        assert z == x[:-1] + [(x[-1]+c*pairing(x, v)) % d]


def subsets(m):
    ones = (1 << m) - 1
    pairs = [(1 << i) | (1 << j) for i in range(m) for j in range(i)]
    assert len({min(x, ones ^ x) for x in pairs}) == comb(m, 2)
    for x in range(1 << m):
        if x.bit_count() % 2:
            continue
        fixed = True
        for i in range(m-1):
            w = 3 << i
            y = x ^ (w if (x & w).bit_count() == 1 else 0)
            assert y.bit_count() == x.bit_count()
            assert ((x ^ w).bit_count()//2 - x.bit_count()//2 -
                    1 - (x & w).bit_count()) % 2 == 0
            if i > 0:
                fixed &= y in (x, ones ^ x)
        assert fixed == (x in (0, ones))


CASES = [
    (2, (5,), 16, 204),
    (2, (2, 4), 13, 180),
    (2, (3, 3), 12, 148),
    (2, (2, 2, 3), 11, 148),
    (2, (2, 2, 2, 2), 10, 132),
    (3, (2, 2, 2), 10, 54),
    (4, (3,), 16, 170),
]


def translation_lattices(D, d, c, m):
    """Compare on A and on L in the basis e_i-e_D (i<D-1), u_D."""
    r = D-1
    p = D//d
    assert D == d*p and d % c == 0

    def order(columns):
        zero = (0,)*r
        subgroup = {zero}
        todo = [zero]
        while todo:
            x = todo.pop()
            for y in columns:
                z = tuple((a+b) % m for a, b in zip(x, y))
                if z not in subgroup:
                    subgroup.add(z)
                    todo.append(z)
        return len(subgroup)

    cols = [tuple((i == j)+1 for j in range(r)) for i in range(r)]
    cols += [tuple((i == j)*p*c for j in range(r)) for i in range(r)]
    assert all(sum(v) % (p*c) == 0 for v in cols)
    # In A we use the generators e_i-e_D. Their sum is -p*u_D.
    on_L = [v[:-1]+(-sum(v)//p,) for v in cols]
    assert order(cols)*gcd(m, p*c) == m**r
    assert order(on_L)*gcd(m, c) == m**r


def quadratic_orbits(g):
    """All forms q_a(x)=q_0(x)+<a,x>, acted on by transvections."""
    mask = (1 << g)-1
    vectors = range(1 << (2*g))

    def q(a):
        return ((a & mask) & (a >> g)).bit_count() % 2

    def pairing(a, b):
        return q(a ^ b) ^ q(a) ^ q(b)

    def move(a, v):
        return a ^ v if (q(v) ^ pairing(a, v)) == 0 else a

    for a in (0, 1+(1 << g)):
        orbit = {move(a, v) for v in vectors}
        assert orbit == {b for b in vectors if q(b) == q(a)}
        assert len(orbit) == 2**(g-1)*(2**g + (-1)**q(a))
    for v in vectors:
        for x in vectors:
            # Check the action on q_0. The linear term is transformed by T_v.
            assert q(x ^ (v if pairing(v, x) else 0)) == (q(x) ^ pairing(move(0, v), x))


def relative_examples():
    for (_, degrees, r, b), D, p in zip(CASES,
                                       (2875, 1280, 1053, 720, 512, 1024, 321489),
                                       (575, 160, 117, 60, 32, 128, 107163)):
        d = prod(degrees)
        c = 1 + r % 2
        assert p*d == D and d % c == 0
        print("D, rank, one-row indices (A,L):", D, (D-1)*b, p*c, c)
    for D, d in ((4, 2), (6, 2), (6, 3), (8, 4)):
        for c in range(1, 2+(d % 2 == 0)):
            for m in range(2, 5):
                translation_lattices(D, d, c, m)
    for g in range(2, 6):
        quadratic_orbits(g)
    print("translation indices and quadratic orbits OK")


if __name__ == "__main__":
    count = 0
    for s in range(1, 7):
        for degrees in combinations_with_replacement(range(2, 10), s):
            for k in range(2, 10):
                check_numbers(k, degrees)
                count += 1
    print("Chern numbers and bound:", count)
    for k, degrees, r, b in CASES:
        assert check_numbers(k, degrees) == (r, b)
        commutator(r, prod(degrees))
        print("k, degrees, nodes, Betti, epsilon:", k, degrees, r, b, r % 2)
    for r in range(2, 21):
        for d in (2, 4, 6, 8, 12):
            commutator(r, d)
    for m in range(6, 15, 2):
        subsets(m)
    print("commutators and even subsets OK")
    relative_examples()
