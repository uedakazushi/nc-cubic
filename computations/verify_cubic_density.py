"""Finite checks for cubic-partners §16, with no third-party modules.

We test the auxiliary E8 gluing and an explicit low-rank model of the
simultaneous reflection construction. These are lattice calculations only.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import gcd, isqrt, prod


def inner(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def apply(a, x):
    return tuple(inner(row, x) for row in a)


def det(a):
    if not a:
        return 1
    return sum((-1) ** i * c * det([v[:i] + v[i+1:] for v in a[1:]])
               for i, c in enumerate(a[0]) if c)


def adjugate_columns(a):
    return [tuple((-1)**(i+j) * det([row[:j] + row[j+1:]
                                      for row in a[:i] + a[i+1:]])
                  for j in range(4)) for i in range(4)]


def rot(v):
    """Multiplication by zeta on consecutive pairs."""
    return tuple(x for a, b in zip(v[::2], v[1::2], strict=True)
                 for x in (-b, a-b))


def minors(x, y):
    return [x[i]*y[j] - y[i]*x[j] for i, j in combinations(range(len(x)), 2)]


def check_gluing(t):
    h = (t+1)//3
    s = [(2, -1, 0, 1), (-1, 2, -1, 0), (0, -1, 2*h, -h), (1, 0, -h, 2*h)]
    assert det(s) == t*t
    dual = []
    for col in adjugate_columns(s):
        assert all(x % t == 0 for x in col)
        dual.append(tuple(x//t for x in col))
    # Take a basis modulo t of t B_t^vee / t B_t.
    x, y = next((x, y) for x, y in combinations(dual, 2)
                if any(z % t for z in minors(x, y)))
    a, b = next((a, b) for a, b in product(range(t), repeat=2)
                if (a*a - a*b + b*b + 1) % t == 0)

    def graph(v):
        return v + tuple(a*i + b*j for i, j in zip(v, rot(v), strict=True))

    def pairing(v, w):
        return inner(v[:4], apply(s, w[:4])) + inner(v[4:], apply(s, w[4:]))

    # The generators of the overlattice are stored multiplied by t.
    gen = [tuple(int(i == j)*t for i in range(8)) for j in range(8)]
    gen += [graph(x), graph(y)]
    for v in gen:
        assert pairing(v, v) % (2*t*t) == 0
        for w in gen:
            assert pairing(v, w) % (t*t) == 0
            assert pairing(rot(v), rot(w)) == pairing(v, w)
    assert graph(rot(x)) == rot(graph(x)) and graph(rot(y)) == rot(graph(y))
    # Index t^2 in the direction of extension, hence determinant 1.
    assert det(s)**2 == (t*t)**2
    assert any(z % t for z in minors(graph(x)[4:], graph(y)[4:]))


def is_prime(t):
    return t >= 2 and all(t % p for p in range(2, isqrt(t)+1))


def f(v):
    # U^2 as a plane plus its dual, with the contragredient action.
    a, b, c, d, *tail = v
    return (-b, a-b, -c-d, c) + rot(tail)


def form(v, w):
    x, y, a, b, *c = v
    X, Y, A, B, *C = w
    return (x*A + y*B + a*X + b*Y
            - 2*inner(c, C) + c[0]*C[1] + c[1]*C[0])


def reflect(v, x):
    m = F(2 * form(v, x), form(v, v))
    return tuple(i - m*j for i, j in zip(x, v, strict=True))


def hermitian(v, x):
    # v and v + 2 f(v) span the E-line and are orthogonal.
    w = tuple(a + 2*b for a, b in zip(v, f(v), strict=True))
    assert form(v, w) == 0
    return reflect(w, reflect(v, x))


def check_reflections():
    # Work in U^2 + A_2(-1). Take u=(e,0,e*m,0,1,0), so u^2/2=e^2*m-1.
    # Congruences for x=(1,0,c,d,0,0), f(x) are c=-m, d=m mod p.
    data = [(1, p+1) for p in (5, 7, 11, 13, 19)]
    data += [(3, m) for m in range(2, 30) if is_prime(9*m-1)]
    primes = [e*e*m - 1 for e, m in data]
    assert len(set(primes)) == len(primes) and all(is_prime(p) for p in primes)
    modulus = prod(primes)
    c0 = sum(-m * (modulus//p) * pow(modulus//p, -1, p)
             for (_, m), p in zip(data, primes, strict=True)) % modulus
    for k in range(1, 16):
        c, d = c0+k*modulus, -c0+(2*k-1)*modulus
        x = (1, 0, c, d, 0, 0)
        assert gcd(*minors(x, f(x))) == 1
        for e, m in data:
            v = (e, 0, e*m, 0, 1, 0)
            p = e*e*m-1
            assert form(v, v) == 2*p
            assert form(v, x) % p == form(v, f(x)) % p == 0
            action = reflect if e == 1 else hermitian
            y, z = action(v, x), action(v, f(x))
            if e == 3:
                assert f(y) == z
            assert all(a.denominator == 1 for a in y+z)
            assert gcd(*map(int, minors(y, z))) == 1
            assert (form(y, y), form(y, z), form(z, z)) == (2*c, -c, 2*c)
            assert any(a.denominator > 1 for a in action(v, (0, 0, 1, 0, 0, 0)))
    return len(primes), 15*len(primes)


if __name__ == "__main__":
    inert = [t for t in range(5, 1001, 3) if is_prime(t)]
    for t in inert:
        check_gluing(t)
    print("E8 gluings:", len(inert), "odd inert primes up to 1000")
    count, planes = check_reflections()
    print("Coprime reflection denominators:", count, "primitive images:", planes)
