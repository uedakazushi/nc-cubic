"""Nine variables, arbitrary diagonal coefficients outside the pure ternary case.

Finite proof in nc-cubic.tex, section "九変数の対角交換型". Requires NumPy.
We retain necessary conditions for properness. A row of the table need not
admit a smooth cover. The optional --all-sectors recomputes the signed counts
directly from the elements of the finite groups.
"""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb

import numpy as np


N = 9
INDICES = tuple(range(N))


def skew(n, upper, order):
    rows = [[0]*n for _ in range(n)]
    for a, (i, j) in zip(upper, combinations(range(n), 2)):
        rows[i][j], rows[j][i] = a, (-a) % order
    return tuple(map(tuple, rows))


def plane(weights, mod, scale=1):
    return tuple(tuple((a*y-b*x)*scale % mod for x, y in weights)
                 for a, b in weights)


def add_coprime(c, d, e, f):
    """c/d + e/f, with denominator d*f."""
    return tuple(tuple((f*x+d*y) % (d*f) for x, y in zip(row, col))
                 for row, col in zip(c, e))


def balanced(c, mod):
    s = sum(c[0]) % mod
    return 3*s % mod == 0 and all(sum(row) % mod == s for row in c)


def expand(c, labels):
    return tuple(tuple(c[i][j] for j in labels) for i in labels)


def fifths():
    orbit = (1, 3, 4, 2)
    base = [(i, 0) for i in orbit]+[(0, i) for i in orbit]+[(0, 0)]
    for scale in range(1, 5):
        c = plane(base, 5, scale)
        for q in product(range(3), repeat=3):
            e = expand(skew(3, q, 3), (0,)*4+(1,)*4+(2,))
            if balanced(e, 3):
                yield add_coprime(c, 5, e, 3)


NINE_BASE = [(1, 0), (7, 0), (4, 0), (0, 1), (0, 7), (0, 4)]
UNITS = (1, 2, 4, 5, 7, 8)


def ninths():
    for scale in UNITS:
        # A further orbit, possibly coinciding with one of the first two.
        for a, b in product(range(9), repeat=2):
            if a % 3 == b % 3 == 0:
                continue
            v = NINE_BASE+[(j*a, j*b) for j in (1, 7, 4)]
            c = plane(v, 9, scale)
            if balanced(c, 9):
                yield c
        # Three fixed weights. Their pairings in the orthogonal complement
        # are allowed to be any ternary alternating form on three labels.
        for fixed in product(product((0, 3, 6), repeat=2), repeat=3):
            c = plane(NINE_BASE+list(fixed), 9, scale)
            if len({sum(row) % 9 for row in c[:6]}) > 1:
                continue
            for q in product(range(3), repeat=3):
                e = skew(3, q, 3)
                m = c[:6]+tuple(row[:6]+tuple(3*k for k in r)
                                for row, r in zip(c[6:], e))
                if balanced(m, 9):
                    yield m


def repeated_ninths_with_signs():
    triangle = tuple(tuple(int(i != j and min(i, j) >= 6)
                           for i in INDICES) for j in INDICES)
    for start in (0, 3):
        for scale in UNITS:
            c = plane(NINE_BASE+NINE_BASE[start:start+3], 9, scale)
            yield add_coprime(c, 9, triangle, 2)


def fourths():
    """Only necessary smoothness conditions on the mod-four projection."""
    base = [(1, 0), (0, 1), (2, 0), (0, 2), (0, 0)]
    steps = Counter()
    accepted = []

    def target(x, y):
        return (-(x[0]+y[0]) % 4, -(x[1]+y[1]) % 4)

    for extra in combinations_with_replacement(product(range(4), repeat=2), 4):
        v = base+list(extra)
        if any(sum(coord) % 4 for coord in zip(*v)):
            continue
        steps['sum'] += 1
        mult = Counter(v)
        if any(mult[x] > mult[target(x, x)] for x in mult):
            continue
        steps['successor'] += 1
        if any(sum((a*i+b*j) % 2 for i, j in v) > 4
               for a, b in product(range(2), repeat=2)):
            continue
        steps['signs'] += 1
        for size in range(1, len(mult)+1):
            for subset in combinations(mult, size):
                targets = {target(x, y) for x, y in product(subset, repeat=2)}
                if sum(mult[t] for t in targets) < sum(mult[t] for t in subset):
                    break
            else:
                continue
            break
        else:
            accepted.append(extra)
    assert steps == {'sum': 240, 'successor': 24, 'signs': 22}
    assert accepted == [((0, 0), (0, 0), (2, 2), (3, 3))]
    v = [(1, 0), (0, 1), (3, 3), (2, 0), (0, 2), (2, 2)]+[(0, 0)]*3
    assert Counter(v) == Counter(base+list(accepted[0]))
    print("mod 4: 3876 -> 240 -> 24 -> 22 -> 1")
    return plane(v, 4)


def binary_rank(rows):
    pivots = {}
    for vector in rows:
        while vector:
            i = vector.bit_length()
            if i not in pivots:
                pivots[i] = vector
                break
            vector ^= pivots[i]
    return len(pivots)


def pack(rows):
    return tuple(sum(int(bit) << i for i, bit in enumerate(row)) for row in rows)


def canonical_graph(c):
    """Remove zero rows, order by degrees, then permute equal degrees."""
    degrees = sorted(set(map(sum, c))-{0})
    groups = [permutations([i for i, row in enumerate(c) if sum(row) == d])
              for d in degrees]
    return min(tuple(c[i][j] for a, i in enumerate(order) for j in order[:a])
               for parts in product(*groups) for order in [sum(parts, ())])


def sign_graphs():
    seen = set()
    for rank in (2, 4):
        forms = []
        for u in product(range(2), repeat=comb(rank, 2)):
            c = skew(rank, u, 2)
            if binary_rank(pack(c)) == rank:
                forms.append(c)
        assert len(forms) == (1 if rank == 2 else 28)
        max_m = 4*(2**rank-1)//(2**(rank-1))
        for m in range(rank+1, max_m+1):
            for extra in combinations_with_replacement(range(1, 2**rank), m-rank):
                v = tuple(1 << j for j in range(rank))+extra+(0,)*(N-m)
                if any(sum((x & y).bit_count() % 2 for x in v) not in (2, 4)
                       for y in range(1, 2**rank)):
                    continue
                a = np.array([[k >> i & 1 for i in range(rank)] for k in v])
                for form in forms:
                    c = tuple(map(tuple, (a @ np.array(form) @ a.T % 2).tolist()))
                    can = canonical_graph(c)
                    if can in seen:
                        continue
                    seen.add(can)
                    yield rank, m, c
    assert len(seen) == 11


def copies(m, b, labels=()):
    """Names of the copied neutral indices are assigned in order of first use."""
    if len(labels) == m:
        yield labels
        return
    for j in range(min(b, max(labels, default=-1)+2)):
        yield from copies(m, b, labels+(j,))


@lru_cache(None)
def ternary(multiplicity):
    b = len(multiplicity)
    result = []
    for u in product(range(3), repeat=comb(b-1, 2)):
        c = skew(b-1, u, 3)
        if any(sum(r*v for r, v in zip(row, multiplicity)) % 3 for row in c):
            continue
        result.append(tuple(row+(0,) for row in c)+((0,)*b,))
    return result


def mixed(c, active, mod):
    b = N-active
    seen = set()
    for copied in copies(active, b):
        mult = tuple((1+copied.count(i)) % 3 for i in range(b))
        for d in ternary(mult):
            expanded = expand(d, copied+tuple(range(b)))
            if expanded not in seen:
                seen.add(expanded)
                yield add_coprime(c, mod, expanded, 3)

def tests(i):
    """Rows (indicator of exact level, exponent with volume, sign)."""
    for r in range(3*i, N+1, 2):
        d = (r-3*i)//2
        for subset in combinations(INDICES, r):
            level = tuple(int(j in subset) for j in INDICES)
            for monomial in combinations_with_replacement(subset, d):
                exps = [k+monomial.count(j) for j, k in enumerate(level)]
                yield level, exps, 1
            if d >= 2:
                for derivative in subset:
                    for monomial in combinations_with_replacement(subset, d-2):
                        exps = [k+monomial.count(j)-int(j == derivative)
                                for j, k in enumerate(level)]
                        yield level, exps, -1


def residues(i):
    level, exps, sgn = (np.array(t, dtype=np.int64) for t in zip(*tests(i)))
    assert len(level) == {1: 2220, 2: 156, 3: 1}[i]
    first = level.argmax(axis=1)
    columns = np.arange(len(level))

    def evaluate(matrices, mod):
        # Largest possible unreduced entry is 12*(mod-1), mod <= 18.
        y = matrices @ exps.T % mod
        a = y[:, first, columns]
        exact = np.all((y == a[:, None, :]) == level.T, axis=1)
        return (((a*3 % mod == 0) & exact)*sgn).sum(axis=1)

    return evaluate


HH = {i: residues(i) for i in (1, 2, 3)}


def elements(rows, mod):
    group = {(0,)*N}
    for row in rows:
        if row in group:
            continue
        multiple = row
        generators = []
        while multiple not in group:
            generators.append(multiple)
            multiple = tuple((x+y) % mod for x, y in zip(multiple, row))
        group |= {tuple((x+y) % mod for x, y in zip(h, g))
                  for h in generators for g in group}
    return group


def sectors(rows, mod):
    """Independent check by iterating the group and all three eigenvalues."""
    counts = Counter()
    for g in elements(rows, mod):
        for a in range(0, mod, mod//3):
            level = [j for j in INDICES if g[j] == a]
            r = len(level)
            if r < 3 or r == 4:
                continue
            i = 1 if r % 2 else 2
            d = (r-3*i)//2
            target = tuple((g[j]-sum(rows[k][j] for k in level)) % mod
                           for j in INDICES)
            if r == 9:
                counts[3] += int(not any(target))
            if d == 0:
                counts[i] += int(not any(target))
            elif d == 1:
                counts[i] += sum(rows[k] == target for k in level)
            else:
                for mon in combinations_with_replacement(level, d):
                    counts[i] += int(all(sum(rows[k][j] for k in mon) % mod
                                         == target[j] for j in INDICES))
                for k in level:
                    for mon in combinations_with_replacement(level, d-2):
                        counts[i] -= int(all((sum(rows[m][j] for m in mon)
                                             - rows[k][j]) % mod == target[j]
                                             for j in INDICES))
    return tuple(counts[i] for i in (3, 2, 1))


def all_tables():
    yield '5', 15, fifths()
    yield '9', 9, ninths()
    yield '9+2', 18, repeated_ninths_with_signs()
    yield '4', 12, mixed(fourths(), 6, 4)
    for index, (rank, m, c) in enumerate(sign_graphs(), 1):
        print(f'  graph {index}: rank={rank}, m={m}, row masks={pack(c)[:m]}')
        # Rank four and five nonzero labels forces five independent square
        # coefficients among just four neutral coordinates. No smooth cover.
        if rank == 4 and m == 5:
            continue
        yield f'G{index}', 6, mixed(c, m, 2)


def pure_examples():
    """Two Fermat cases separating the two numerical hypotheses."""
    from verify_diagonal_rotation import normalize
    basis = np.eye(9, dtype=np.int64)
    r, s = basis[0]-basis[2], basis[1]-basis[3]
    balanced_bad = (np.outer(r, s)-np.outer(s, r)) % 3
    paired = np.zeros((9, 9), dtype=np.int64)
    for i in (0, 2):
        paired[i, i+1], paired[i+1, i] = 1, 2
    for matrix, expected in ((balanced_bad, (1, 0, 40)), (paired, (0, 0, 84))):
        rows = tuple(map(tuple, matrix.tolist()))
        assert sectors(rows, 3) == expected
        assert tuple(int(HH[i](matrix[None, :, :], 3)[0]) for i in (3, 2, 1)) == expected
        assert normalize(rows, 3, False) is None
    print('Pure ternary examples (HH3, HH2, HH1): (1,0,40), (0,0,84)')


def check(full):
    from verify_diagonal_rotation import blocks, normalize, criterion
    pure_examples()
    tested = rechecked = 0
    special = Counter()
    summary = {}

    for name, mod, stream in all_tables():
        matrices = list(dict.fromkeys(stream))
        freq = Counter()
        for start in range(0, len(matrices), 64):
            chunk = matrices[start:start+64]
            batch = np.asarray(chunk, dtype=np.int64)
            assert (batch % mod == batch).all()
            assert ((batch+batch.transpose(0, 2, 1)) % mod == 0).all()
            assert not batch.diagonal(axis1=1, axis2=2).any()
            h = [HH[i](batch, mod) for i in (3, 2, 1)]
            for c, h3, h2, h1 in zip(chunk, *h):
                tested += 1
                assert h3 == 1 and balanced(c, mod)
                if full or (h2, h1) not in freq or h1 >= 84:
                    assert sectors(c, mod) == (h3, h2, h1), (name, c)
                    rechecked += 1
                freq[int(h2), int(h1)] += 1
                normalized = normalize(c, mod, False)
                assert (blocks(normalized, mod) is not None) == (h1 == 84)
                if h1 == 84:
                    assert h2 == 0 and name in ('G1', 'G10')
                    # Extract the ternary column and make it zero. The
                    # binary part is unchanged by this Zhang twist.
                    s = [2*c[j][0] % 3 for j in INDICES]
                    change = [[(c[i][j]+2*(s[j]-s[i])) % 6 for j in INDICES]
                              for i in INDICES]
                    assert normalized == change
                    shape = blocks(change, 6)
                    assert shape is not None
                    signs = tuple(tuple(t) for t in shape['sign_triangles'])
                    cycles = tuple(map(len, shape['ternary_cycles']))
                    assert criterion(c, mod, False, list(signs))['realizable_if_proper']
                    if len(shape['zero_columns']) >= len(signs)+2:
                        assert not criterion(c, mod, False, [])['realizable_if_proper']
                    special[signs, cycles] += 1

        maximum = max(b for a, b in freq)
        winners = sum(t for (a, b), t in freq.items() if b == 84)
        positive = sum(t for (a, b), t in freq.items() if a > 0)
        summary[name] = len(matrices), maximum, winners, positive
        print(f'{name}: total={len(matrices)}, max={maximum}, at 84={winners}, '
              f'HH2 positive={positive}', flush=True)
    assert summary == {
        '5': (36, 12, 0, 0), '9': (4536, 12, 0, 108), '9+2': (12, 7, 0, 12),
        '4': (31, 30, 0, 0), 'G1': (3513, 84, 45, 816), 'G2': (341, 48, 0, 36),
        'G3': (103, 48, 0, 0), 'G4': (31, 30, 0, 0), 'G8': (31, 30, 0, 0),
        'G9': (31, 30, 0, 0), 'G10': (31, 84, 1, 0), 'G11': (31, 48, 0, 0)}
    assert tested == 8727
    assert special == {(((0, 1, 2),), ()): 1, (((0, 1, 2),), (3,)): 20,
                       (((0, 1, 2),), (5,)): 24, (((0, 1, 4), (2, 3, 5)), ()): 1}
    print('Equality:', dict(special))
    print('Total:', tested, 'Independent checks:', rechecked)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--all-sectors', action='store_true')
    check(parser.parse_args().all_sectors)
