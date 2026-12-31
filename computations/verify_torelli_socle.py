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


def test(b, n, m, target, modulus, seed=1):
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
