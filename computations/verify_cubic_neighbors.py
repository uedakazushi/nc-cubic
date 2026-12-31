"""Finite checks for cubic-partners §§33–36, 40. Python 3.10+, no packages.

Count isotropic lines by convolution on the local blocks of (30.2).
Enumerate Lagrange subgroups and count symplectic bases in small groups,
using addition and the original alternating pairing.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import gcd, isqrt, lcm, prod


def chi(p):
    return (0, 1, -1)[p % 3]


def primes(n):
    return [p for p in range(2, n+1)
            if all(p % i for i in range(2, isqrt(p)+1))]


def local_volume(p, n):
    if p == 3:
        return prod(1-Q(1, p**i) for i in range(2, n+1, 2))
    return prod(1-Q(chi(p)**i, p**i) for i in range(1, n+1))


def sp_order(p, exponents):
    out = Q(1)
    for i in range(1, max(exponents)+1):
        s = sum(e >= i for e in exponents)
        out *= p**(s*(2*s+1))
        out *= prod(1-Q(1, p**(2*j)) for j in range(1, exponents.count(i)+1))
    assert out.denominator == 1
    return int(out)


def ratio(p, exponents):
    a = 10 if p == 3 else 11
    m = p**sum(exponents)
    v = local_volume(p, a)/local_volume(p, a-2*len(exponents))
    return Q(m**22, 3*sp_order(p, exponents))*v


def convolution(p, x, y):
    out = Counter()
    for a, i in x.items():
        for b, j in y.items():
            out[(a+b) % p] += i*j
    return out


def lines(p):
    # One 4-dimensional block: ad-bc. One plane: -(a^2-ab+b^2).
    pairs = list(product(range(p), repeat=2))
    term = Counter(a*b % p for a, b in pairs)
    block = convolution(p, term, Counter({-k: v for k, v in term.items()}))
    full = Counter(-(a*a-a*b+b*b) % p for a, b in pairs)
    for _ in range(5):
        full = convolution(p, full, block)
    assert full.total() == p**22

    # Scalar is the same on all eleven planes. The radical at 3 is stable.
    moving = full[0]-1
    for c in range(1, p):
        eig = [(a, b) for a, b in pairs
               if (c*a+b) % p == (c*b-a+b) % p == 0]
        assert all((a*a-a*b+b*b) % p == 0 for a, b in eig)
        assert all((a*z-b*y) % p == 0 for (a, b), (y, z) in product(eig, repeat=2))
        moving -= len(eig)**11 - 1
    degree, rem = divmod(moving, 3*(p-1))
    assert rem == 0
    assert degree == (p+1)*ratio(p, [1])
    assert degree == Q((p**10-1)*(p**11-chi(p)), 3*(p-1))
    return degree


def enumerate_groups(p, exponents):
    n = tuple(p**e for e in exponents for _ in range(2))
    size = p**sum(exponents)
    k = max(n)
    vectors = list(product(*map(range, n)))
    idx = {v: i for i, v in enumerate(vectors)}

    def plus(x, y):
        return idx[tuple((a+b) % d for a, b, d in zip(x, y, n, strict=True))]

    def pairing(x, y):
        return sum((x[i]*y[i+1] - y[i]*x[i+1])*(k//n[i])
                   for i in range(0, len(n), 2)) % k

    def order(x):
        return lcm(*(d//gcd(d, a) for d, a in zip(n, x, strict=True)))

    def shear(x, i):
        y = list(x)
        y[i] = (y[i]+y[i ^ 1]) % n[i]
        return idx[tuple(y)]

    # Count successive symplectic pairs, in descending order of exponent.
    rest = vectors
    bases = 1
    for e in sorted(exponents, reverse=True):
        target = k//p**e
        pairs = [(x, y) for x in rest for y in rest if pairing(x, y) == target]
        bases *= len(pairs)
        a, b = pairs[0]
        assert order(a) == order(b) == p**e
        rest = [x for x in rest if pairing(a, x) == pairing(b, x) == 0]
    assert rest == [vectors[0]] and bases == sp_order(p, exponents)

    # Generate all isotropic subgroups by adjoining one orthogonal vector.
    add = [[plus(x, y) for y in vectors] for x in vectors]
    perp = [{j for j, y in enumerate(vectors) if pairing(x, y) == 0} for x in vectors]
    zero = frozenset({0})
    seen = {zero}
    to_go = [zero]
    lag = []
    while to_go:
        group = to_go.pop()
        if len(group) == size:
            lag.append(group)
            continue
        for g in set.intersection(*(perp[i] for i in group)) - group:
            points = set(group)
            x = g
            while x not in group:
                points.update(add[x][y] for y in group)
                x = add[x][g]
            bigger = frozenset(points)
            if bigger not in seen:
                seen.add(bigger)
                to_go.append(bigger)
    fixed = [group for group in lag
             if all(shear(vectors[x], i) in group for x in group for i in range(len(n)))]
    assert len(fixed) == int(all(e % 2 == 0 for e in exponents))
    if fixed:
        expected = {i for i, v in enumerate(vectors)
                    if all(a % isqrt(d) == 0 for a, d in zip(v, n, strict=True))}
        assert expected == fixed[0]
    if len(exponents) == 1:
        assert len(lag) == sum(d for d in range(1, k+1) if k % d == 0)
    if set(exponents) == {1}:
        assert len(lag) == prod(1+p**i for i in range(1, len(exponents)+1))
    # Read the two largest exponents from the p-power filtration
    # without a preferred decomposition of a Lagrange subgroup.
    f, e = sorted([0]+exponents)[-2:]
    levels = set()
    cyclic = set()
    for group in lag:
        counts = [sum(p**j % order(vectors[x]) == 0 for x in group)
                  for j in range(e+1)]
        a = sum(y > x for x, y in zip(counts, counts[1:]))
        b = sum(y > p*x for x, y in zip(counts, counts[1:]))
        levels.add(a+b)
        cyclic.add(b == 0)
    assert levels == set(range(e+int(e == f and e % 2 == 1), e+f+1))
    assert cyclic == ({False} if f else {True, False} if e >= 2 else {True})
    assert (len(lag) * ratio(p, exponents)).denominator == 1
    assert ratio(p, exponents) >= Q(size**11, 36)
    return bases, len(lag), len(fixed)


if __name__ == "__main__":
    ps = primes(97)
    degrees = {p: lines(p) for p in ps}
    print("Prime neighbors:", len(ps), "primes; first 3:", list(degrees.items())[:3])
    tests = {2: [[1], [2], [3], [4], [1, 1], [1, 2], [2, 2], [1, 3], [1, 1, 1]],
             3: [[1], [2], [1, 1]], 5: [[1]], 7: [[1]]}
    total = 0
    for prime, shapes in tests.items():
        for shape in shapes:
            result = enumerate_groups(prime, shape)
            total += result[1]
            print(prime, shape, "symplectic bases, Lagrange, fixed:", result)
    print("Total Lagrange subgroups:", total)
