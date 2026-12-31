"""Check the four fixed-support blocks in the cubic calculation.

Python integers represent bit planes of vectors over F_7. Only the input
quadrics are prescribed. The maps use multiplication in the square-free
quotient and all the coefficients of the indicated t-degree, including
the relations from each t_k q_k except the last one.
"""
from itertools import combinations, combinations_with_replacement
from math import comb


def scaled(v, z):
    """Multiply by a nonzero field element. Three ones may encode zero."""
    a, b, c = v
    if z in (3, 5, 6):
        a, b, c = ~a, ~b, ~c
    if z in (2, 5):
        return c, a, b
    if z in (4, 3):
        return b, c, a
    return a, b, c


def add(x, y):
    # Carry out of the last plane contributes to the first since 8 = 1.
    a, b, c = x
    d, e, f = y
    s, u = a ^ d, a & d
    t, v = b ^ e ^ u, (b & e) | ((b ^ e) & u)
    q, w = c ^ f ^ v, (c & f) | ((c ^ f) & v)
    q ^= w & s & t
    t ^= w & s
    s ^= w
    keep = ~(s & t & q)
    return s & keep, t & keep, q & keep


def encode(vector):
    out = [0, 0, 0]
    for j, value in enumerate(vector):
        for k in range(3):
            out[k] |= (value >> k & 1) << j
    return tuple(out)


def check_field():
    x = [i for i in range(7) for j in range(7)]
    y = [j for i in range(7) for j in range(7)]
    for k in range(1, 7):
        assert add(encode(x), scaled(encode(y), k)) == encode(
            [(a+k*b) % 7 for a, b in zip(x, y)])


def insert(pivots, column):
    while True:
        a, b, c = column
        row = (a | b | c).bit_length()-1
        if row < 0:
            return
        z = (a >> row) + 2*(b >> row) + 4*(c >> row)
        if row not in pivots:
            pivots[row] = scaled(column, pow(z, -1, 7))
            return
        column = add(column, scaled(pivots[row], 7-z))


def subs(m, degree):
    return sorted(sum(1 << i for i in part)
                  for part in combinations(range(m), degree))


def test(r):
    m = 16-r
    pairs = subs(m, 2)
    cubics = subs(m, 3)
    fourth = subs(m, 4)
    quads = []
    v = 1
    for _ in range(r):
        form = {}
        for pair in pairs:
            v = (1664525*v + 1013904223) % (1 << 32)
            form[pair] = (v >> 12) % 7
        quads.append(form)

    def powers(d):
        return combinations_with_replacement(range(r), d)

    rows = {(t, x): j*len(fourth) + i
            for j, t in enumerate(powers(5-r)) for i, x in enumerate(fourth)}
    pivots = {}
    columns = 0
    for t in powers(4-r):
        for pair in pairs:
            for i in range(15):
                if pair >> i & 1:
                    continue
                col = [0, 0, 0]
                for k, q in enumerate(quads):
                    if i >= m and k != i-m:
                        continue
                    u = tuple(sorted(t + (k,)))
                    for edge, z in q.items():
                        if not z or edge & pair or (i < m and not (edge >> i & 1)):
                            continue
                        p = 1 << rows[u, pair | edge]
                        for h in range(3):
                            if z >> h & 1:
                                col[h] |= p
                insert(pivots, col)
                columns += 1
    rank = len(pivots)
    assert columns == comb(m, 2)*13*comb(3, r-1)
    assert columns-rank == comb(15, 2)*comb(2, r-1)

    # Add all images of x_i t^alpha times the sum of square-free cubics.
    for t in powers(5-r):
        for i in range(m):
            col = sum(1 << rows[t, cubic | (1 << i)]
                      for cubic in cubics if not (cubic >> i & 1))
            insert(pivots, (col, 0, 0))
    assert len(pivots)-rank == m*comb(4, r-1)
    print(f"r={r}: {len(rows)} x {columns}, rank {rank}, augmented {len(pivots)}")


if __name__ == "__main__":
    check_field()
    for r in range(1, 5):
        test(r)
