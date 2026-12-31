"""Checks for the bounds and extremal examples in cubic-partners §13.

Only integer arithmetic and the standard library are used. All the values of
the quadratic maps for the small constituents below are directly enumerated.
"""
from collections import Counter
from itertools import combinations_with_replacement, product
from math import gcd


def small_primes(n):
    return [p for p in range(2, n+1) if all(p % k for k in range(2, p))]


def constituent(p, e, unit, block, denominator):
    """Pairs (order, Q(x) * denominator mod denominator) for one Jordan block."""
    q = p**e
    if block == 1:
        return [(q//gcd(q, x), (unit*x*x*(denominator//(q*(2 if p == 2 else 1))))
                 % denominator) for x in range(q)]
    assert p == 2 and block == 2
    return [(q//gcd(q, x, y), (x*y + unit*(x*x + y*y))*(denominator//q)
             % denominator) for x, y in product(range(q), repeat=2)]


def check_local(p, jordan, length):
    a = sum(e*block for e, _, block in jordan)
    assert (sum(t[2] for t in jordan) <= length
            or (p == 3 and jordan[0][0] == 1 and len(jordan) == length+1))
    top = max(t[0] for t in jordan)
    den = 2*p**top
    terms = [constituent(p, *t, den) for t in jordan]
    values = Counter()
    for v in product(*terms):
        order = max(t[0] for t in v)
        y = sum(t[1] for t in v) % den
        values[order, y] += 1
    assert values[1, 0] == 1 and sum(values.values()) == p**a
    up_to = Counter()
    for j in range(top+1):
        up_to.update({y: count for (q, y), count in values.items() if q == p**j})
        # The bound for the entire p^j-torsion, for every value of Q.
        # Multiply exponents by 2*length to make them integral.
        L = length
        integer_max = max(-2*L*u + L*min(2*L*j, 2*a, a+u*L) for u in range(a+2))
        # Real maximum in the lemma. Breakpoints have denominator dividing L.
        e2 = max(-2*u + L*min(2*L*j, 2*a, a+u) for u in range(a+1))
        e2_closed = 2*min(L*L*j, L*(L-2)*j+a, (L-1)*a)
        assert integer_max <= e2 == e2_closed
        assert e2 <= 2*(L-1)*a
        assert e2-2*L*j <= max(2*(L-2), L-1)*a
        coeff = (a+2)*(3 if p == 3 else 1)
        assert max(up_to.values())**(2*L) <= coeff**(2*L)*p**integer_max
        if L == 2 and a % 2 and p > 3:
            assert up_to[0] <= p**min(2*j, a//2)
        if 2*j > a:
            assert values[p**j, 0] == 0
    return top+1


def test_maps():
    total = maps = 0
    for p, budget in ((2, 9), (3, 7), (5, 5), (7, 5), (11, 4), (13, 4)):
        units = (1, 3, 5, 7) if p == 2 else (1, next(
            u for u in range(2, p) if pow(u, (p-1)//2, p) == p-1))
        choices = [(e, u, 1) for e in range(1, budget+1) for u in units]
        if p == 2:
            choices += [(e, u, 2) for e in range(1, budget//2+1) for u in (0, 1)]
        for parts in range(1, 5):
            for jordan in combinations_with_replacement(choices, parts):
                if sum(e*rank for e, _, rank in jordan) > budget:
                    continue
                length = max(2, sum(t[2] for t in jordan))
                total += check_local(p, jordan, length)
                maps += 1
                if p == 3 and parts >= 3 and jordan[0][0] == 1:
                    total += check_local(p, jordan, length-1)
                    maps += 1
    print("Jordan forms with length bound:", maps, "torsion tests:", total)


def binary_shape(v, w):
    """Unoriented Gauss reduction for a lattice in the Euclidean plane."""
    def inner(x, y):
        return x[0]*y[0] + x[1]*y[1]

    a, b, c = inner(v, v), inner(v, w), inner(w, w)
    while True:
        if a > c:
            a, c = c, a
        h = (2*b+a)//(2*a)
        b, c = b-a*h, c-2*h*b+h*h*a
        if a <= c:
            return a, abs(b), c


def rank_two():
    tests = 0
    for p in small_primes(250):
        if p % 4 != 3:
            continue
        bases = [((1, k), (0, p)) for k in range(p)] + [((0, 1), (p, 0))]
        shapes = Counter(binary_shape(v, w) for v, w in bases)
        assert all(a*c-b*b == p*p for a, b, c in shapes)
        assert max(shapes.values()) <= 8
        # Orbits of lines under sign changes and exchanging the axes.
        orbits = Counter()
        for k in range(1, p):
            u = pow(k, -1, p)
            orbits[min(k, p-k, u, p-u)] += 1
        orbits[0] = 2
        assert sorted(orbits.values()) == sorted(shapes.values())
        assert len(shapes) == (p+5)//4
        tests += 1
    print("Rank two, p = 3 mod 4, p <= 250:", tests, "primes")


def middle_ranks():
    tests = 0
    for p in small_primes(200):
        if p % 12 != 1:
            continue
        values = [1] + [0]*(p-1)
        for ell in range(1, 12):
            values = [sum(values[(v-x*x) % p] for x in range(p)) for v in range(p)]
            if ell >= 3:
                expected = p**(ell-1) + ((p-1)*p**(ell//2-1) if ell % 2 == 0 else 0)
                assert values[0] == expected
                assert values[0]-1 >= p**(ell-1)-1
                tests += 1
    print("Sums of squares over finite fields, lengths 3 to 11:", tests)


def rank_twenty_one():
    tests = 0
    for p in small_primes(500):
        if p % 3 != 1 or p <= 7:
            continue
        r = next(x for x in range(1, p) if (x*x+3) % p == 0)
        s = r - p*((r*r+3)//p)*pow(2*r, -1, p)
        t = s + p*p*((5-s)*pow(p*p, -1, 28) % 28)
        modulus = 28*p*p
        u = pow(t, -1, modulus)
        assert (3*u*u+1) % modulus == 0
        assert (14*p*p-2) % 6 == 0
        tests += 1
    print("Rank twenty-one, lattice of discriminant 14p^2:", tests, "primes")


if __name__ == "__main__":
    test_maps()
    rank_two()
    middle_ranks()
    rank_twenty_one()
