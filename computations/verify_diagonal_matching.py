"""Exact checks of the matching and overlap arguments.

A weight of the sign group is stored as the mask of its support.
No assumption that the tested representations come from smooth cubics.
"""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product, permutations
from math import comb
from verify_diagonal_effective import outside, compatible


def cubic_character(n, edges):
    """Jacobian degree three as a virtual character."""
    b = n-len(edges)
    assert b >= 2
    variables = [0]*b+edges
    c = Counter(x ^ y ^ z for x, y, z in
                combinations_with_replacement(variables, 3))
    c.subtract(Counter(x ^ y for x, y in product(variables, repeat=2)))
    assert sum(c.values()) == comb(n, 3)
    return c


def check_graph(s, edges):
    n = max(15, 3*((len(edges)+4)//3))
    b = n-len(edges)
    c = cubic_character(n, edges)
    m2, m3, paths = Counter(), Counter(), Counter()
    for x, y in combinations(edges, 2):
        if x & y == 0:
            m2[x ^ y] += 1
    for x, y, z in combinations(edges, 3):
        p = x ^ y ^ z
        if p.bit_count() == 6:
            m3[p] += 1
        if p.bit_count() == 4:
            paths[p] += 1
    for p in range(1 << s):
        if p.bit_count() == 4:
            assert c[p] == (b-2)*m2[p]+paths[p]
        if p.bit_count() == 6:
            assert c[p] == m3[p]
    for x, y in combinations(edges, 2):
        if x & y:
            continue
        plus = sum(1 for e in (x, y) for a, d in combinations(edges, 2)
                   if a ^ d == e)
        assert c[x ^ y] >= (b-2)*m2[x ^ y]+plus

    # Compute ranks directly, then recover the vertex-pair multiplicities.
    cuts = []
    for u in range(1 << s):
        j = sum((u & x).bit_count() % 2 for x in edges)
        if 2*j > n:
            return
        cuts.append(j)
    rank_list = [(comb(n, 3)-comb(n-2*j, 3)-j*(n-2*j))//2
                 for j in range(n//2+1)]
    assert all(x < y for x, y in zip(rank_list, rank_list[1:]))
    traces = []
    for u, j in enumerate(cuts):
        rank = sum(a for x, a in c.items() if (x & u).bit_count() % 2)
        assert rank_list.index(rank) == j
        traces.append(n-2*j)
    for i in range(s):
        k = 1 << i
        for j in range(1 << s):
            if j & k == 0:
                a, d = traces[j], traces[j+k]
                traces[j], traces[j+k] = a+d, a-d
    counts = Counter([0]*b+edges)
    assert all(x == counts[i]*(1 << s) for i, x in enumerate(traces))


def graphs():
    for s in range(2, 7):
        pairs = [(1 << i)+(1 << j) for i, j in combinations(range(s), 2)]
        total = 0
        for k in range(len(pairs)+1):
            for e in combinations(pairs, k):
                check_graph(s, list(e))
                total += 1
        print("simple graphs", s, total)
    pairs = [(1 << i)+(1 << j) for i, j in combinations(range(4), 2)]
    total = 0
    for counts in product(range(4), repeat=len(pairs)):
        check_graph(4, [x for x, k in zip(pairs, counts) for _ in range(k)])
        total += 1
    print("multigraphs", 4, total)


def overlap():
    # First correspondence has domain 0,...,4 and is the identity there
    # after independent relabeling on the two sides. Any other five images
    # are allowed. Orthogonality of all differences is tested on a basis.
    for n in range(5, 10):
        count = 0
        for d in combinations(range(n), 5):
            # Extra values outside the first domain have interchangeable names.
            if sorted(set(d)-set(range(5))) != list(range(5, max(d)+1)):
                continue
            for f in permutations(range(n), 5):
                def row(i):
                    return [(int(x == i)-int(y == i)) % 3
                            for x, y in zip(d, f)]
                start = row(0)
                if not all(len(set((a-b) % 3 for a, b in zip(row(i), start))) == 1
                           for i in range(1, 5)):
                    continue
                assert all(a == b or min(a, b) >= 5 for a, b in zip(d, f))
                assert any(a == b < 5 for a, b in zip(d, f))
                count += 1
        print("partial permutations", n, count)


def common_sign():
    # Anchor a same-sign pair by a permutation and a simultaneous sign change.
    for n in (6, 12):
        rows = list(outside(n, 4))
        anchor = rows[n]
        assert anchor[1][:2] == (-1, -1)

        def visit(left):
            return 1+max((visit([b for b in left[i+1:] if compatible(a, b)])
                          for i, a in enumerate(left)), default=0)
        maximum = visit([b for b in rows if compatible(anchor, b)])
        assert maximum == 4
        print("anchored maximum", n, maximum)


if __name__ == "__main__":
    common_sign()
    overlap()
    graphs()
    print("OK")
