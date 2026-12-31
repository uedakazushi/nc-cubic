"""Twelve-variable diagonal cubics with a nontrivial two-primary part.

Generate finite lists of two-primary matrices and ternary multiplicities.
Inputs for verify_diagonal_twelve.cpp are emitted on standard output.  All
diagnostics go to standard error.  The lists are necessary conditions only.
No test of smoothness or properness is performed.
"""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import comb
import sys


N = 12


def report(*args):
    print(*args, file=sys.stderr, flush=True)


def rank(rows):
    pivots = {}
    for x in rows:
        while x:
            i = x.bit_length()
            if i not in pivots:
                pivots[i] = x
                break
            x ^= pivots[i]
    return len(pivots)


def xor_sum(v):
    s = 0
    for x in v:
        s ^= x
    return s


def alternating(n, u):
    rows = [0]*n
    for bit, (i, j) in zip(u, combinations(range(n), 2)):
        rows[i] ^= bit << j
        rows[j] ^= bit << i
    return rows


def canonical(matrix, q):
    """Refine ordered cells by counts, individualize in the first tied cell."""
    def search(cells):
        while True:
            refined = []
            for cell in cells:
                if len(cell) == 1:
                    refined.append(cell)
                    continue
                parts = defaultdict(list)
                for i in cell:
                    key = tuple(tuple(sorted(matrix[i][j] for j in group))
                                for group in cells)
                    parts[key].append(i)
                refined.extend(tuple(parts[t]) for t in sorted(parts))
            if len(cells) == len(refined):
                break
            cells = refined
        for k, cell in enumerate(cells):
            if len(cell) > 1 and len({matrix[i] for i in cell}) > 1:
                return min(search(cells[:k]+[(i,), tuple(j for j in cell if i != j)]
                                  + cells[k+1:]) for i in cell)
        order = sum(cells, ())
        return tuple(tuple(matrix[i][j] for j in order) for i in order)

    active = tuple(i for i, row in enumerate(matrix) if any(row))
    assert all(not row[i] and not sum(row) % q for i, row in enumerate(matrix))
    return search([active])


def support(values, target):
    """Check the support inequality in the indicated projection."""
    c = Counter(values)
    for k in range(1, len(c)+1):
        for s in combinations(c, k):
            image = {target(i, j) for i in s for j in s}
            if sum(c[y] for y in image) < sum(c[x] for x in s):
                return False
    return True


def signs():
    """Rank two or four. Skip the single triangle."""
    for r in (2, 4):
        forms = []
        for bits in product(range(2), repeat=comb(r, 2)):
            form = alternating(r, bits)
            if rank(form) == r:
                forms.append(form)
        assert len(forms) == (1 if r == 2 else 28)
        max_m = 6*((1 << r)-1)//(1 << (r-1))
        for m in range(max(r+1, 4), max_m+1):
            seen = set()
            candidates = 0
            for extra in combinations_with_replacement(range(1, 1 << r), m-r):
                v = tuple(1 << i for i in range(r))+extra
                if xor_sum(v) or any(sum((x & y).bit_count() & 1 for x in v) > 6
                                     for y in range(1, 1 << r)):
                    continue
                if not support(v+(0,)*(N-m), int.__xor__):
                    continue
                candidates += 1
                for form in forms:
                    cov = [xor_sum(u for j, u in enumerate(form) if x >> j & 1) for x in v]
                    rows = tuple(tuple((u & y).bit_count() & 1 for y in v) for u in cov)
                    if all(sum(row) == 2 for row in rows) and all(
                            not a[j] or set(k for k in range(m) if k == i or a[k])
                            == set(k for k in range(m) if k == j or rows[j][k])
                            for i, a in enumerate(rows) for j in range(m)):
                        continue
                    seen.add(canonical(rows, 2))
            report('signs', r, m, 'lists', candidates, 'matrices', len(seen))
            yield from sorted(seen)


def base(e):
    p = 1 << e
    return [((a*(-2)**i) % p, (b*(-2)**i) % p)
            for i in range(e) for a, b in ((1, 0), (0, 1))]+[(0, 0)]


def planes(e):
    """Two basis weights, their forced successors, zero, and sorted extras."""
    p = 1 << e
    fixed = base(e)
    a, b = map(sum, zip(*fixed))

    def target(u, v):
        return (-(u[0]+v[0]) % p, -(u[1]+v[1]) % p)
    counts = [0]*4
    for extra in combinations_with_replacement(product(range(p), repeat=2), N-len(fixed)-1):
        last = (-(a+sum(x[0] for x in extra)) % p, -(b+sum(x[1] for x in extra)) % p)
        if extra and last < extra[-1]:
            continue
        counts[0] += 1
        v = fixed+list(extra)+[last]
        c = Counter(v)
        if any(c[u] > c[target(u, u)] for u in c):
            continue
        counts[1] += 1
        if any(sum((i*x+j*y) & 1 for x, y in v) > 6 for i, j in ((1, 0), (0, 1), (1, 1))):
            continue
        counts[2] += 1
        if support(v, target):
            counts[3] += 1
            yield v
    report('plane', p, 'counts', counts)
    assert counts == {4: [10659, 341, 340, 122], 8: [162877, 398, 398, 5],
                      16: [11051, 0, 0, 0], 32: [1, 0, 0, 0]}[p]


@cache
def extras(n):
    """Balanced binary matrices, with the last row determined by the others."""
    table = defaultdict(list)
    for bits in product(range(2), repeat=comb(n-1, 2)):
        h = alternating(n-1, bits)
        for i, x in enumerate(h):
            if x.bit_count() & 1:
                h[i] |= 1 << (n-1)
        h.append(xor_sum(h))
        # The ambient rank over F2, including the plane, is at most six.
        if rank(h) <= 4:
            table[tuple(i for i, x in enumerate(h) if not x)].append(tuple(h))
    return table


def high(e):
    p = 1 << e
    start = 2*e+1
    found = set()
    tested = 0
    for v in planes(e):
        need = {(-2*x % p, -2*y % p) for x, y in v}-set(base(e))
        # Each target has at least one occurrence with zero extra row.
        # Permute equal projections to use the first such occurrence.
        fixed = [v.index(t)-start for t in need]
        for zeros, rows in extras(N-start).items():
            if not set(fixed).issubset(zeros):
                continue
            for h in rows:
                z = (0,)*start+h
                u = [(a, b, c) for (a, b), c in zip(v, z)]
                parity = [((a & 1) << (N-start+1)) | ((b & 1) << (N-start)) | c
                          for a, b, c in u]
                code = {0}
                for i in range(N-start+2):
                    r = sum(((x >> i) & 1) << j for j, x in enumerate(parity))
                    code |= {w ^ r for w in code}
                if max(x.bit_count() for x in code) > 6:
                    continue
                tested += 1

                def target(x, y):
                    return (-(x[0]+y[0]) % p, -(x[1]+y[1]) % p, x[2] ^ y[2])
                if not support(u, target):
                    continue
                for scale in range(1, p, 2):
                    c = tuple(tuple((scale*(a*d-b*c)+(p//2)*((z[i] >> (j-start)) & 1
                                                            if j >= start else 0)) % p
                                    for j, (c, d) in enumerate(v)) for i, (a, b) in enumerate(v))
                    found.add(canonical(c, p))
    report('high', p, 'tested', tested, 'counts', Counter(map(len, found)))
    assert (tested, len(found)) == {4: (150629, 52), 8: (10, 6)}[p]
    yield from sorted(found)


def placements(matrix, p):
    """Partition the active weights by their odd component.

    Only three-torsion odd weights are present. Split a piece if the same
    label can be repeated on a smaller partition using no more neutral slots.
    Equality between different labels is allowed.
    """
    m = len(matrix)
    neutral = N-m
    if neutral <= 2:
        yield (0,)*N
        return
    top = (1 << m)-1
    indices = [tuple(i for i in range(m+1) if k >> i & 1) for k in range(2 << m)]
    rows = matrix+((0,)*m,)
    masks = defaultdict(int)
    for i, row in enumerate(rows):
        masks[row] |= 1 << i
    value = [[masks[tuple((-x-y) % p for x, y in zip(u, v))]
              for v in rows] for u in rows]
    targets = [0]*(2 << m)
    for k in range(1, 2 << m):
        i = indices[k][0]
        t = targets[k ^ (1 << i)]
        for j in indices[k]:
            t |= value[i][j]
        targets[k] = t
    costs = {}
    infinity = N+1
    for s in range(1, 1 << m):
        cost = 1
        t = s
        while t:
            d = t.bit_count()-(targets[t] & s).bit_count()
            if d > 0 and not targets[t] >> m:
                cost = infinity
                break
            cost = max(cost, d)
            if (targets[t | (1 << m)] & s).bit_count() < t.bit_count():
                cost = infinity
                break
            t = (t-1) & s
        if cost <= neutral:
            costs[s] = cost

    saved = {}
    for s, cost in costs.items():
        t = (s-1) & s
        while t:
            if costs.get(t, infinity)+costs.get(s ^ t, infinity) <= cost:
                break
            t = (t-1) & s
        if not t:
            saved[s] = cost

    def build(todo, parts, left):
        if not todo:
            labels = [0]*m
            for j, s in enumerate(parts):
                for i in indices[s]:
                    labels[i] = j
                labels.extend([j]*saved[s])
            labels.extend(range(len(parts), len(parts)+left))
            assert len(labels) == N
            yield tuple(labels)
            return
        first = todo & -todo
        for s, cost in saved.items():
            if cost <= left and s & first and not s & ~todo:
                yield from build(todo ^ s, parts+(s,), left-cost)

    yield from build(top, (), neutral)


def dimension(labels):
    # Translate the last label to zero. Divide further by the weighted sum.
    c = Counter(labels)
    return len(c)-1-int(any(c[i] % 3 for i in range(len(c)-1)))


def ordinary(table, stream):
    cases = defaultdict(Counter)
    for mod, rows in sorted(table.items()):
        for c in rows:
            m = len(c)
            seen = set()
            for tags in placements(c, mod):
                r = dimension(tags)
                if r < 2:
                    tags, r = (0,)*N, 0
                if tags in seen:
                    continue
                seen.add(tags)
                cases[mod, m][r] += 1
                print(mod, m, *[x for row in c for x in row], *tags, file=stream)
    for k, v in sorted(cases.items()):
        report(k, sorted(v.items()), sum(3**comb(r, 2)*n for r, n in v.items()))


def six(stream):
    """The saturated rank-six case needs no odd part after translation."""
    v = [1, 2, 3, 4, 8, 12, 16, 32, 48]
    n = 0
    for bits in product(range(2), repeat=15):
        form = alternating(6, bits)
        if rank(form) != 6:
            continue
        cov = [xor_sum(u for j, u in enumerate(form) if x >> j & 1) for x in v]
        rows = tuple(tuple((u & y).bit_count() & 1 for y in v) for u in cov)
        if all(rows[i][j] == int(i != j and i//3 == j//3) for i in range(9) for j in range(9)):
            continue
        print(2, 9, *[x for row in rows for x in row], *([0]*N), file=stream)
        n += 1
    report('rank six:', n)
    assert n == 13887


def main():
    table = {2: list(signs()), 4: list(high(2)), 8: list(high(3))}
    assert not list(planes(4)) and not list(planes(5))
    assert list(map(len, table.values())) == [90, 52, 6]
    ordinary(table, sys.stdout)
    six(sys.stdout)


if __name__ == '__main__':
    main()
