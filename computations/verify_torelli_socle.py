"""Ranks for multiplication in C = F2[x_1,...,x_n]/(x_i^b).

A monomial is the integer with its exponents as base-(2b) digits.
Integer addition on these indices realizes multiplication before
truncation. The weight is only a device to make the blocks small.
All column operations below are over F2.
"""
from collections import defaultdict
from math import comb


def basis(n, b, degree, modulus):
    blocks = defaultdict(list)

    def extend(i, left, index, weight):
        if i == n:
            if not left:
                blocks[weight % modulus].append(index)
            return
        for power in range(max(0, left - (n - i - 1) * (b - 1)), min(b-1, left) + 1):
            extend(i+1, left-power, index*(2*b)+power, weight+i*power)

    extend(0, degree, 0, 0)
    return blocks


def test(b, n, m, target, modulus, seed=1, detect_seven=0):
    s = b + 1
    entries = basis(n, b, s, modulus)
    coefficients = basis(n, b, target - s, modulus)
    output = basis(n, b, target, modulus)
    columns = m * sum(map(len, coefficients.values()))
    forms = []
    u = seed
    for j in range(m):
        support = []
        weight = j % modulus
        for a in entries[weight]:
            u = (1664525*u + 1013904223) % (1 << 32)
            if u >= 1 << 31:
                support.append(a)
        forms.append((weight, support))

    rank = 0
    pair_images = defaultdict(list)
    quotient = []
    for w in range(modulus):
        rows = {a: 1 << i for i, a in enumerate(output[w])}
        echelon = {}
        for v, support in forms:
            for a in coefficients[(w-v) % modulus]:
                x = 0
                for term in support:
                    x ^= rows.get(a + term, 0)
                while x:
                    p = x.bit_length()
                    if p not in echelon:
                        echelon[p] = x
                        break
                    x ^= echelon[p]
        rank += len(echelon)
        if detect_seven:
            quotient.append((rows, echelon))
        if b == 2:
            # For every H in C_3, record C_2 -> C_5/(f)_5, z |-> Hz.
            # Each block gives a disjoint group of coordinates in the target.
            for v, monomials in basis(n, b, 2, modulus).items():
                for a in entries[(w-v) % modulus]:
                    frame = []
                    for z in monomials:
                        x = rows.get(a + z, 0)
                        for p in sorted(echelon, reverse=True):
                            if x >> (p - 1) & 1:
                                x ^= echelon[p]
                        frame.append(x)
                    pair_images[v].append(frame)
    if b == 2:
        detection = 0
        for frames in pair_images.values():
            pivots = {}
            for col in zip(*frames):
                x = 0
                for a in col:
                    x = (x << max(len(q) for q in output.values())) ^ a
                while x:
                    p = x.bit_length()
                    if p not in pivots:
                        pivots[p] = x
                        break
                    x ^= pivots[p]
            detection += len(pivots)
        assert detection == comb(n, 2)
        print(f"C_2 to Hom(C_3, quotient_5): rank {detection}")

    if detect_seven:
        # Form columns indexed by degree-seven monomials. Stack the
        # remainders of their products with the individual variables.
        assert (b, m, target) == (3, n-1, 8)
        width = max(len(q) for q in output.values())
        detection = 0
        for w, block in basis(n, b, 7, modulus).items():
            pivots = {}
            for mon in block:
                column = 0
                for i in range(n):
                    rows, echelon = quotient[(w+i) % modulus]
                    product = mon + (2*b)**(n-1-i)
                    x = rows.get(product, 0)
                    remainder = 0
                    while x:
                        pos = x.bit_length()
                        if pos in echelon:
                            x ^= echelon[pos]
                        else:
                            bit = 1 << (pos-1)
                            remainder |= bit
                            x ^= bit
                    column = (column << width) | remainder
                while column:
                    pos = column.bit_length()
                    if pos not in pivots:
                        pivots[pos] = column
                        break
                    column ^= pivots[pos]
            detection += len(pivots)
        dim7 = sum(map(len, basis(n, b, 7, modulus).values()))
        dim7 -= m * sum(map(len, basis(n, b, 3, modulus).values()))
        assert detection == dim7 == detect_seven
        print(f"n={n}, C_7 to Hom(C_1, quotient_8): rank {detection}")

    expected = columns - (comb(m, 2) if target == 2*s else 0)
    print(f"b={b}, n={n}, m={m}, L={target}, mod={modulus}, seed={seed}: "
          f"{sum(map(len, output.values()))} x {columns}, rank {rank}, deficit {expected-rank}",
          flush=True)
    return expected - rank


if __name__ == "__main__":
    for row in [(2, 14, 16, 5, 5), (3, 11, 15, 8, 17),
                (4, 10, 15, 10, 23), (5, 9, 15, 12, 21),
                (6, 8, 16, 14, 19)]:
        b, n, m, target, modulus = row
        if b >= 3:
            assert test(b, n, m, target - 1, modulus) == 0
        assert test(*row) == 0
    for n, dim7 in [(10, 2850), (11, 6292), (12, 12364)]:
        assert test(3, n, n-1, 7, 13) == 0
        assert test(3, n, n-1, 8, 13, detect_seven=dim7) == 0
