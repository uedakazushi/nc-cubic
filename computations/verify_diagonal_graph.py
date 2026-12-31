"""Small independent checks for the one-component case.

Use the character identity for the symmetric cube and measure cuts
directly. The proof for arbitrary graphs is in the manuscript.
"""
from collections import Counter
from itertools import combinations, product
from math import comb


def edge(i, j):
    return 1 << i | 1 << j


def support_type(n, E):
    """Classify by induced subgraphs, without choosing a longest path."""
    all_vertices = (1 << n)-1
    if any(all(x & e for e in E) for x in (edge(i, j)
           for i, j in combinations(range(n), 2))):
        return 'cover'
    if n <= 5:
        if any(all(edge(i, j) in E for i, j in combinations(q, 2))
               for q in combinations(range(n), 4)):
            return 'complete'
        if n == 5 and all(sum(bool(x & (1 << i)) for x in E) == 2
                          for i in range(n)):
            return 'pentagon'
    for t in combinations(range(n), 3):
        if not all(edge(i, j) in E for i, j in combinations(t, 2)):
            continue
        out = all_vertices ^ sum(1 << i for i in t)
        for v in range(n):
            if not out & (1 << v):
                continue
            if not all(edge(v, j) in E for j in range(n)
                       if v != j and out & (1 << j)):
                continue
            if n == 5:
                return 'attached'
            if all(sum(bool(x & (1 << j)) for x in E) == 1
                   for j in range(n) if v != j and out & (1 << j)):
                return 'attached'
    raise AssertionError((n, E))


def connected(n, E):
    seen = 1
    while True:
        old = seen
        for x in E:
            if x & seen:
                seen |= x
        if seen == old:
            return seen == (1 << n)-1


def test_shapes():
    # The vertices 0,1 and 2,3 carry marked disjoint edges.
    # All other vertices form an independent set.
    for n in range(4, 9):
        count = Counter()
        C = [edge(i, j) for i in (0, 1) for j in (2, 3)]
        for k in range(16):
            E = frozenset([3, 12]+[e for j, e in enumerate(C) if k >> j & 1])
            # Incremental test for a matching of size three.
            def visit(i, F):
                if i == n:
                    if connected(n, F):
                        count[support_type(n, F)] += 1
                    return
                forbidden = 0
                for x, y in combinations(F, 2):
                    if x & y == 0:
                        forbidden |= 15 & ~(x | y)
                for a in range(1, 16):
                    if a & forbidden:
                        continue
                    visit(i+1, F | {edge(i, j) for j in range(4) if a >> j & 1})
            visit(4, E)
        print("marked simple supports", n, dict(sorted(count.items())), flush=True)


def convolution(a, b):
    out = Counter()
    for x, i in a.items():
        for y, j in b.items():
            out[x ^ y] += i*j
    return out


def test_weighted(n, cap):
    pairs = tuple(edge(i, j) for i, j in combinations(range(n), 2))
    cuts = [[x for x in pairs if (x & v).bit_count() == 1]
            for v in range(1 << (n-1))]
    stats = Counter()
    for z in product(range(cap+1), repeat=len(pairs)):
        D = {x: k for x, k in zip(pairs, z) if k}
        if not connected(n, D) or not any(x & y == 0 for x, y in combinations(D, 2)):
            continue
        M = sum(z)
        c = max(sum(D.get(x, 0) for x in cut) for cut in cuts)
        # Choose the least admissible multiple of three.
        N = 3*((max(15, 2*c, M+max(z))+2)//3)
        b, l = N-M, N-n
        chars = Counter(D)
        chars[0] = b
        two = convolution(chars, chars)
        three = convolution(two, chars)

        def mu(x):
            s = three[x]+(3*N+2)*chars[x]
            assert s % 6 == 0
            return s//6-two[x]
        if any(mu(x) > l for x in two if x.bit_count() == 4):
            stats['four'] += 1
            continue
        bound = comb(l, 2)+n-2
        peak = max(mu(x) for x in pairs)
        if peak > bound:
            stats['two'] += 1
        elif peak == bound:
            stats['equality'] += 1
        else:
            # A pair of edges with a common neighbor and a third disjoint
            # edge forces the two outside endpoints to be interchangeable.
            def obstruction():
                for x, y in combinations(D, 2):
                    if not x & y:
                        continue
                    if not any(not e & (x | y) and
                               2*min(mu(e ^ x), mu(e ^ y)) > max(8, l) for e in D):
                        continue
                    if any(D.get(f, 0) != D.get(f ^ x ^ y, 0)
                           for f in pairs if (f & (x ^ y)).bit_count() == 1):
                        return True
                return False
            assert obstruction(), (n, D, N)
            stats['exchange'] += 1
    print("weighted supports", n, cap, dict(sorted(stats.items())), flush=True)


def star():
    count = mixed = 0
    for N in range(15, 301, 3):
        for d in range(3, N//2+1):
            l = N-d-1
            for q in range(1, min(d, N//2-d)+1):
                b = N-d-q
                target = b*(b-3)+2*d+4*q-2
                rho = comb(l, 2)+d-1-target
                assert 2*rho == -b*b+(2*q+3)*b+q*q-11*q+4-2*d
                count += 1
                if rho < 0:
                    continue
                assert q >= 7 and l >= 3*q-1 and 2*rho <= q*q
                assert comb(l, 2)-rho > max(4*l+2, 5*l-10)
                assert 2*rho+4*(l-1) < comb(l, 2)
                assert min(Q*(3*l-2-2*Q) for Q in range(q, l+1)) > 4*(rho+2*l)
                mixed += 1
    print("star parameters", count, mixed)


if __name__ == "__main__":
    test_shapes()
    test_weighted(4, 4)
    test_weighted(5, 2)
    star()
    print("OK")
