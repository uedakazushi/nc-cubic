"""Checks for two-coordinate sign weights and equality.

The set bound is checked directly for the two extra sizes and size seven.
The graph check uses a virtual character, not an existence assertion.
"""
from itertools import combinations, combinations_with_replacement, product
from collections import Counter
from math import comb
from verify_diagonal_matching import cubic_character


def sets(n):
    for k in range(5):
        for a in combinations(range(n), k):
            for b in combinations(range(n), 4-k):
                yield sum(1 << x for x in a), sum(1 << y for y in b)


def compatible(a, b):
    i, j = a
    p, q = b
    return ((i ^ p).bit_count()-(j ^ q).bit_count()) % 3 == 0


def anchored(n, k):
    # By independent permutations on both sides all pairs of this type agree.
    anchor = (2**k-1, 2**(4-k)-1)
    vertices = [s for s in sets(n) if s != anchor and compatible(anchor, s)]
    adj = [sum(1 << i for i, b in enumerate(vertices)
               if a != b and compatible(a, b)) for a in vertices]
    best = 0

    def expand(active, used):
        nonlocal best
        best = max(used, best)
        colors = 0
        order = []
        left = active
        while left:
            colors += 1
            independent = left
            while independent:
                bit = independent & -independent
                i = bit.bit_length()-1
                order.append((bit, i, colors))
                left ^= bit
                independent = (independent ^ bit) & ~adj[i]
        for bit, i, count in reversed(order):
            if used+count <= best:
                break
            expand(active & adj[i], used+1)
            active ^= bit
    expand(2**len(vertices)-1, 1)
    assert best < comb(n, 2)
    return best


def permutation(n, lengths):
    T = {}
    offset = 0
    for a in lengths:
        assert a % 2
        for i in range(a):
            T[offset+i] = offset+(i+1) % a
        offset += a
    assert offset == n
    D = [[0]*n for _ in range(n)]
    for i in range(n):
        j, t = T[i], -1
        while j != i:
            D[j][i] = t
            j, t = T[j], -t
    assert all(D[i][j] == -D[j][i] for i, j in product(range(n), repeat=2))
    for i, j in combinations(range(n), 2):
        U, W = {i, j}, {T[i], T[j]}
        d = [1 if k in U & W else -1 if k in U ^ W else 0 for k in range(n)]
        tau = [sum(x*y for x, y in zip(row, d)) % 3 for row in D]
        assert all((x+y) % 3 == int(k in U) and (x-y) % 3 == int(k in W)
                   for k, (x, y) in enumerate(zip(d, tau)))
        assert all(D[k][i]+D[k][j] == 0 for k in range(n)) == (
            T[i] == i and T[j] == j)


def parts(n, low=1):
    if n == 0:
        yield ()
    for x in range(low, n+1, 2):
        for p in parts(n-x, x):
            yield (x,)+p


def graph(n, mult):
    pairs = [1 << i | 1 << j for i, j in combinations(range(4), 2)]
    D = dict(zip(pairs, mult))
    edges = [x for x in pairs for _ in range(D[x])]
    c = cubic_character(n, edges)
    b = n-len(edges)
    total = sum(comb(x+1, 2) for x in mult)
    t, u = Counter(), Counter()
    for x, y in combinations(pairs, 2):
        t[x ^ y] += D[x]*D[y]
    for x, y, z in combinations(pairs, 3):
        u[x ^ y ^ z] += D[x]*D[y]*D[z]
    for e, m in D.items():
        a = m*(b*(b-3)//2+total-comb(m+1, 2))+comb(m+2, 3)
        assert c[e] == a+(b-2)*t[e]+u[e]


def component_bounds():
    # All possible star and triangle component parameters with at most 8 edges.
    comps = set()
    for s in range(1, 9):
        for m in combinations_with_replacement(range(1, 9), s):
            M, d = sum(m), m[-1]
            if M > 8:
                continue
            comps.add((M, s+1, d, 0, 0))
            if s == 3:
                comps.add((M, 3, d, m[0], m[0]*m[1]))
    count = 0
    for c, r in combinations_with_replacement(sorted(comps), 2):
        M, n, d, a, t = c
        Q, h, e, w, u = r
        for N in range(15, 37, 3):
            b = N-M-Q
            if b < max(4, M+Q-2*a-2*w):
                continue
            l = N-n-h
            coeff = (b-2)*d*e+e*t+d*u
            assert (coeff <= l) == (d == e == 1)
            count += 1
    print("two components", len(comps), count)


if __name__ == "__main__":
    for n in (7, 8, 9):
        print("asymmetric maxima", n, anchored(n, 3), anchored(n, 4), flush=True)
    tests = 0
    for n in range(7, 21):
        for p in parts(n):
            permutation(n, p)
            tests += 1
    print("odd cycle types", tests)
    for m in product(range(4), repeat=6):
        graph(21, m)
    print("cubic weights", 4**6)
    component_bounds()
    print("OK")
