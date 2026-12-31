"""Six endpoints of a matching.  Integer checks for the three-edge lemma.

The first calculation keeps the six vertices labeled. The second groups
the supports under the 48 relabelings preserving the marked matching,
uses matchings of vertex sets and enumerates one orientation of each cut.
No external packages are used.
"""
from collections import Counter
from itertools import combinations, permutations, product
from math import prod

FIXED = (3, 12, 48)
ALL = tuple(1 << i | 1 << j for i, j in combinations(range(6), 2))
BLOCKS = tuple(tuple(x for x in ALL if x & i and x & j)
               for i, j in combinations(FIXED, 2))
CUTS = {x: tuple(int((x & i).bit_count() == 1) for i in range(32))
        for x in ALL}


def grouped(rows):
    d = {}
    counts = Counter()
    for k, gap in rows:
        counts[k] += 1
        d[k] = min(d.get(k, gap), gap)
    return tuple(counts[i] for i in range(1, 7)), tuple(d[i] for i in range(1, 7))


def options(block):
    yield ()
    for x in block:
        for m in range(1, 5):
            yield ((x, m),)
    for x, y in combinations(block, 2):
        if x & y:
            for m, n in product(range(1, 5), repeat=2):
                yield ((x, m), (y, n))


def labeled():
    # A support determines which polynomial terms to evaluate.
    allowed = [tuple({tuple(x for x, _ in a) for a in options(block)})
               for block in BLOCKS]
    assert all(len(a) == 9 for a in allowed)
    for blocks in product(*allowed):
        supp = FIXED + sum(blocks, ())
        k = len(supp)-3
        pairs = [(i, j) for i, j in combinations(range(k+3), 2)
                 if not supp[i] & supp[j]]
        if any(i >= 3 and (supp[i] ^ supp[j] ^ supp[h]) == 63
               for i, j, h in combinations(range(k+3), 3)):
            continue
        q = int(sum(bool(a) for a in blocks) <= 1)
        tri = [(i, j, h) for i, j, h in combinations(range(k+3), 3)
               if (supp[i] ^ supp[j] ^ supp[h]).bit_count() == 4]
        cuts = [tuple(j for j, x in enumerate(supp) if CUTS[x][u])
                for u in range(32)]
        # Only maximal supports of cuts matter for positive weights.
        cuts = [J for J in cuts if not any(set(J) < set(I) for I in cuts)]
        for mult in product(range(1, 5), repeat=k):
            v = (1, 1, 1)+mult
            m = sum(v)
            c = max(sum(v[i] for i in J) for J in cuts)
            b = max(4, 2*c-m, 14-2*q-m)
            if b > max(6, m+q-2):
                continue
            A, B = Counter(), Counter()
            for i, j in pairs:
                A[supp[i] ^ supp[j]] += v[i]*v[j]
            for i, j, h in tri:
                B[supp[i] ^ supp[j] ^ supp[h]] += v[i]*v[j]*v[h]
            yield k, max((b-2)*(A[x]-1)+B[x] for x in A) - (m+q-4)


def matchings(vertices, supp):
    if not vertices:
        yield ()
        return
    i = vertices & -vertices
    for x in supp:
        if i & x and x & vertices == x:
            for rest in matchings(vertices ^ x, supp):
                yield (x,)+rest


def orbits():
    perms = []
    for a in permutations(range(3)):
        for z in product(range(2), repeat=3):
            t = [2*a[i//2]+((i % 2) ^ z[i//2]) for i in range(6)]
            perms.append({x: sum(1 << t[i] for i in range(6) if x & (1 << i))
                          for x in ALL})
    seen = set()
    extra = [x for x in ALL if x not in FIXED]
    for k in range(1, 7):
        for E in combinations(extra, k):
            if E in seen:
                continue
            supp = FIXED+E
            if len(list(matchings(63, supp))) != 1:
                continue
            orbit = {tuple(sorted((p[x] for x in E), key=extra.index)) for p in perms}
            seen.update(orbit)
            q = int(any(all(not u & x for x in E) for u in FIXED))
            table = {}
            for T in combinations(range(6), 4):
                x = sum(1 << i for i in T)
                pm = list(matchings(x, supp))
                if pm:
                    # Find the third edge from the first two and the desired mask.
                    triples = [(i, j, i ^ j ^ x) for i, j in combinations(sorted(supp), 2)
                               if (i ^ j ^ x) in supp and i ^ j ^ x > j]
                    table[x] = (pm, triples)
            stab = [tuple(E.index(p[e]) for e in E) for p in perms
                    if all(p[e] in E for e in E)]
            for weights in product(range(1, 5), repeat=k):
                if any(tuple(weights[i] for i in g) < weights for g in stab):
                    continue
                D = dict(zip(supp, (1, 1, 1)+weights))
                m = sum(D.values())
                b = max([4, 14-m-2*q]+[
                    sum(v*(1 if x & u not in (0, x) else -1) for x, v in D.items())
                    for u in range(32)])
                if b > 6 and b > m+q-2:
                    continue

                def count(rows):
                    return sum(prod(D[x] for x in row) for row in rows)
                bound = b+m+q-6
                yield k, max((b-2)*count(pm)+count(tr) for pm, tr in table.values())-bound


if __name__ == "__main__":
    assert all(len(list(options(block))) == 81 for block in BLOCKS)
    a, d = grouped(labeled())
    print("labeled", a, "gaps", d, flush=True)
    c, e = grouped(orbits())
    print("orbits", c, "gaps", e)
    assert d == e == (5, 1, 2, 2, 3, 6)
    assert a == (12, 180, 7680, 48960, 110592, 98304)
    assert c == (1, 9, 189, 1107, 2416, 2176)
    print("OK")
