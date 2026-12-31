"""Cross-check the ramified denominator calculation in cubic-partners §§30–32.

Use the original two actions on a finite discriminant group. Compute indices
from their commutators and, independently, from a single alternating pairing.
Requires only Python 3.10 or later.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import gcd, lcm, prod


def theta(p):
    a, b, _ = p
    return -3*b, a, 0


def diff(p, q, c):
    return tuple(a-c*b for a, b in zip(p, q, strict=True))


def order(p, mod):
    return lcm(*(n // gcd(x, n) for x, n in zip(p, mod, strict=True)))


def subgroup_size(p, q, mod):
    """Compute the index of the preimage by all maximal minors in rank 3."""
    n = prod(mod)
    index = gcd(n, *(n//m * x for m, a, b in zip(mod, p, q, strict=True)
                    for x in (a, b)))
    for k in range(3):
        i, j = (k+1) % 3, (k+2) % 3
        index = gcd(index, mod[k]*(p[i]*q[j]-p[j]*q[i]))
    return n // index


def ramified(e, unit):
    n = 3**e
    mod = 3*n, n, 3

    def pairing(p, q):
        return (p[0]*q[0] + 3*p[1]*q[1] - unit*n*p[2]*q[2]) % (3*n)

    def vectors(step):
        return product(range(0, 3*n, step), range(n), range(3))

    # Images of the two orthogonal generators, with their original norms.
    xs = [p for p in vectors(1) if pairing(p, p) == 1]
    ys = [p for p in vectors(3) if pairing(p, p) == 3]
    threes = [(a*n, b*(n//3), c) for a, b, c in product(range(3), repeat=3)
              if (a, b, c) != (0, 0, 0)]
    counts = Counter()
    for x in xs:
        for y in ys:
            if pairing(x, y):
                continue
            # The two nonzero elements of the perpendicular line specify H.
            zs = [z for z in threes if not pairing(z, x) and not pairing(z, y)]
            assert len(zs) == 2 and all(pairing(z, z) == -unit*n % (3*n) for z in zs)
            stable = all(order(theta(z), mod) == 1 for z in zs)
            pair = []
            for sign in (1, -1):
                # h j - j c^sign, multiplied by 2 (a unit).
                p, q = diff(theta(x), y, sign), diff(theta(y), x, -3*sign)
                b = lcm(order(p, mod), order(q, mod))
                assert subgroup_size(p, q, mod) == b*b
                val = pairing(x, theta(y)) + 3*sign
                assert b == 3*n // gcd(3*n, val)
                det = x[0]*y[1] - x[1]*y[0]
                assert b == n // gcd(n, sign-det)
                pair.append(b)
            assert sorted(pair) == [1 if stable else 3, n]
            for z in zs:
                counts[z, *pair] += 1
    keys = {z for z, _, _ in counts}
    w = (6 if unit == 1 else 12) if e == 1 else 18
    assert len(keys) == w
    assert sum(order(theta(z), mod) == 1 for z in keys) == 6
    for z in keys:
        terms = {(a, b): m for (t, a, b), m in counts.items() if t == z}
        assert sum(terms.values()) == 4*n
        assert all(terms[b, a] == m for (a, b), m in terms.items())
    return counts.total()//2


def factors(k):
    for p in range(2, k+1):
        if not k % p:
            q = 1
            while not k % p:
                k //= p
                q *= p
            yield p, q


def weighted(k, rho):
    pieces = list(factors(k))
    out = Counter()
    for a in range(1, k+1):
        if k % a or gcd(a, k//a) != 1:
            continue
        for s, prob in ((1, rho), (3, 1-rho)):
            x, y = lcm(a, s), lcm(k//a, s)
            if not prob:
                continue
            assert x*y == k*s and gcd(x, y) == s
            assert min(x, y) <= 3*min(a, k//a)
            out[min(x, y)] += prob * (3 if min(x, y) == 1 else 1)
    size = 2**len(pieces)
    assert out.total() == size + 4*rho and out[1] == 6*rho
    return {x: v/out.total() for x, v in out.items()}


def check_weights():
    results = {}
    for k in range(2, 1501):
        rho = (Fraction(1, 3) if k % 9 == 0 else
               Fraction(1, 2) if k % 9 == 6 else Fraction(1))
        results[k] = weighted(k, rho)
    assert results[9] == {1: Fraction(3, 5), 3: Fraction(2, 5)}
    assert results[35] == {1: Fraction(3, 4), 5: Fraction(1, 4)}
    return len(results)


if __name__ == "__main__":
    checks = {(e, u): ramified(e, u) for e in range(1, 6) for u in (1, -1)}
    print("Ramified isometric inclusions:", checks, "total", sum(checks.values()))
    print("Weighted distributions:", check_weights())
