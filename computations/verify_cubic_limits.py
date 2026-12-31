"""Checks for the two limiting measures in cubic-partners §19.

Count primitive two-frames locally at 3, without gluing, genus masses or
orthogonal group orders. The quadratic form here is half the square.
"""
from collections import Counter
from fractions import Fraction
from itertools import product

LINES = [(1, 0), (0, 1), (1, 1), (1, 2)]


def vanish(x, y):
    return sum(1 << i for i, (a, b) in enumerate(LINES) if (a*x + b*y) % 3 == 0)


def frame_counts(dimension):
    """The nonsingular projection over F_3, keeping its projective kernel."""
    assert dimension % 2 == 1
    counts = Counter({(0, 0, 0, 15): 1})
    # A sum of hyperbolic planes and the negative unit from -A_2.
    for sign in [1, -1] * (dimension//2) + [-1]:
        out = Counter()
        for x, y in product(range(3), repeat=2):
            mask = vanish(x, y)
            for (a, b, c, ker), n in counts.items():
                out[((a+sign*x*x) % 3, (b+2*sign*x*y) % 3,
                     (c+sign*y*y) % 3, ker & mask)] += n
        counts = out
    assert sum(counts.values()) == 3**(2*dimension)
    return counts


def primitive_ratio(counts, A, B, C):
    # In the 3-adic lattice the final coordinate contributes -3*z^2
    # to the quadratic form up to a unit square. A rank-one projection
    # requires a congruence modulo 9 on the kernel line. Once satisfied,
    # that equation is divided by 3, giving a factor 3; the coordinate
    # in the radical is a unit and its derivative now has full rank.
    totals = Counter()
    for (a, b, c, ker), n in counts.items():
        if (a, b, c) != (A % 3, B % 3, C % 3):
            continue
        for x, y in product(range(3), repeat=2):
            if vanish(x, y) & ker:
                continue
            if ker == 0:
                totals[1] += n
                continue
            assert ker.bit_count() == 1
            u, v = LINES[ker.bit_length()-1]
            value = A*u*u + B*u*v + C*v*v
            if (value + 3*(u*x+v*y)**2) % 9 == 0:
                totals[3 if ker & 1 else 1] += 3*n
    return Fraction(totals[3], sum(totals.values()))


def ratio(A, B, C, m=10):
    if A % 9 != 6 or B % 3:
        return 0
    u = 4*A*C-B*B
    assert u > 0
    j = 0
    while u % 3 == 0:
        j += 1
        u //= 3
    sign = 1 if u % 3 == 1 else -1
    extra = (2*sign*3**(m-1)+1 if j == 1 else sign if j == 2 else 3)
    return Fraction(2, 3**(2*m-1)+extra)


def check_lifts():
    # Enumerate all lifts from 3 to 9 for representative rank-two and
    # rank-one reductions after projecting off the radical. Use a small
    # nonsingular part of dimension three to check the normalization.
    def gram(x, y):
        def dot(v, w):
            return sum(c*i*j for c, i, j in zip((1, -1, -1, -3), v, w))
        return dot(x, x) % 9, (2*dot(x, y)) % 9, dot(y, y) % 9

    cases = [((1, 1, 0, 1), (0, 0, 1, 1), 27),
             ((0, 0, 0, 1), (0, 1, 0, 0), 9),
             ((1, 1, 0, 0), (2, 2, 0, 1), 9)]
    for x, y, size in cases:
        vals = Counter()
        for z in product(range(3), repeat=8):
            X = tuple(i+3*j for i, j in zip(x, z[:4]))
            Y = tuple(i+3*j for i, j in zip(y, z[4:]))
            vals[gram(X, Y)] += 1
        assert len(vals) == size and set(vals.values()) == {3**8//size}


if __name__ == "__main__":
    check_lifts()
    for m in [2, 3, 4, 5, 10]:
        counts = frame_counts(2*m+1)
        seen = Counter()
        for A, B, c in product(range(1, 10), range(9), range(9)):
            C = 27+c
            expected = ratio(A, B, C, m)
            got = primitive_ratio(counts, A, B, C)
            assert expected == got, (m, A, B, C, expected, got)
            seen[got] += 1
        if m == 10:
            print("dimension 22:", sorted((str(w), n) for w, n in seen.items()))
    print("3 lift tests; 5 dimensions, 729 residue triples each: OK")
