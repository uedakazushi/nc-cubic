"""Seven variables with nontrivial two-part or a primitive ninth root.

Exact finite test in the section adl:sec:low of nc-cubic.tex. No CAS.
We enumerate necessary conditions, not just matrices with a smooth cover.
For such extra matrices the signed count need not be a Hodge number.
The pure cube-root case is treated separately by the permutation theorem.
"""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import comb

N = 7
COORDS = tuple(range(N))
ZERO = (0, 0)


def pairing(weights, scale=1):
    """Rows of the alternating matrix in a chosen symplectic basis."""
    return tuple(tuple(scale * (a*d - b*c) for c, d in weights)
                 for a, b in weights)


def mixed(weights, exponent):
    """Enumerate translated ternary matrices, assigning copies to nonzero weights.

    All zero weights in the two-part are placed last. For a fixed list of
    weights we eliminate repeated matrices, without conjugating by permutations.
    """
    m = weights.count(ZERO)
    assert m and weights[-m:] == [ZERO]*m
    edges = list(combinations(range(m-1), 2))
    two = pairing(weights, 3)
    for values in product(range(3), repeat=len(edges)):
        sub = [[0]*m for _ in range(m)]
        for (i, j), a in zip(edges, values):
            sub[i][j], sub[j][i] = a, (-a) % 3
        seen = set()
        for copies in product(range(m), repeat=N-m):
            idx = copies + tuple(range(m))
            ternary = tuple(tuple(sub[i][j] for j in idx) for i in idx)
            if ternary not in seen:
                seen.add(ternary)
                yield tuple(tuple((a+exponent*b) % (3*exponent)
                                  for a, b in zip(r, s))
                            for r, s in zip(two, ternary))


def fourths():
    """A primitive pair, its two successors, zero, and a multiset of size two."""
    nodes = list(product(range(4), repeat=2))
    for tail in combinations_with_replacement(nodes, 2):
        weights = [(1, 0), (0, 1), (2, 0), (0, 2), ZERO, *tail]
        if all((-2*a % 4, -2*b % 4) in weights for a, b in weights):
            yield sorted(weights, key=lambda w: w == ZERO)


def ninths():
    weights = [(1, 0), (7, 0), (4, 0), (0, 1), (0, 7), (0, 4)]
    for u, v in product(range(3), repeat=2):
        for scale in (1, 2, 4, 5, 7, 8):
            yield pairing(weights+[(3*u, 3*v)], scale)


def residues():
    """(exact level, multiset of row indices) with signs for the Jacobian."""
    for triple in combinations(COORDS, 3):
        yield triple, triple, 1
    for five in combinations(COORDS, 5):
        for i in five:
            yield five, five+(i,), 1
    for i, j in combinations_with_replacement(COORDS, 2):
        yield COORDS, COORDS+(i, j), 1
    for i in COORDS:
        yield COORDS, COORDS[:i]+COORDS[i+1:], -1


# Check the first comparison in the level before computing other coordinates.
TESTS = [(indices, sign, level[0], level[1:],
          tuple(j for j in COORDS if j not in level))
         for level, indices, sign in residues()]


def count(matrix, mod):
    ans = 0
    for indices, sign, first, inside, outside in TESTS:
        a = sum(matrix[i][first] for i in indices) % mod
        if 3*a % mod:
            continue
        if any(sum(matrix[i][j] for i in indices) % mod != a for j in inside):
            continue
        if all(sum(matrix[i][j] for i in indices) % mod != a for j in outside):
            ans += sign
    return ans


def sectors(matrix, mod):
    """Second evaluation, starting with the group rather than with residues."""
    group = {(0,)*N}
    for row in matrix:
        if tuple(x % mod for x in row) in group:
            continue
        group = {tuple((x+t*y) % mod for x, y in zip(g, row))
                 for g in group for t in range(mod)}
    result = Counter()
    for h in group:
        for a in range(0, mod, mod//3):
            level = [i for i in COORDS if h[i] == a]
            r = len(level)
            if r not in (3, 5, 7):
                continue
            target = tuple((h[j]-sum(matrix[i][j] for i in level)) % mod
                           for j in COORDS)
            chars = Counter({(0,)*N: 1})
            if r == 5:
                chars = Counter(tuple(x % mod for x in matrix[i]) for i in level)
            if r == 7:
                chars = Counter(tuple((x+y) % mod for x, y in zip(p, q))
                                for p, q in combinations_with_replacement(matrix, 2))
                chars.subtract(tuple(-x % mod for x in row) for row in matrix)
            result[r] += chars[target]
    return result


def balanced(matrix):
    # For exponent two, C=3*C_2+2*D mod 6, so D=2*C mod 3.
    d = [[2*x % 3 for x in row] for row in matrix]
    sums = list(map(sum, d))
    return tuple(tuple((x+sums[j]-sums[i]) % 3 for j, x in enumerate(row))
                 for i, row in enumerate(d))


def triangles():
    yield ((0,)*N,)*N
    for i, j, k in combinations(range(3, 7), 3):
        for a in (1, 2):
            d = [[0]*N for _ in COORDS]
            for u, v in ((i, j), (j, k), (k, i)):
                d[u][v], d[v][u] = a, 3-a
            yield tuple(map(tuple, d))


def check(label, matrices, mod, expected, full):
    freq = Counter()
    winners = []
    checked = 0
    for t, matrix in enumerate(matrices):
        n = count(matrix, mod)
        freq[n] += 1
        if n == 21:
            winners.append(matrix)
        # Include each new bin, every 101st matrix and all values >=20.
        if full or freq[n] == 1 or t % 101 == 0 or n >= 20:
            assert sum(sectors(matrix, mod).values()) == n, (label, t, n)
            checked += 1
    summary = (sum(freq.values()), max(freq), len(winners))
    assert summary == expected, (label, summary)
    if winners:
        assert label == '111'
        assert Counter(map(balanced, winners)) == Counter(triangles())
        parts = Counter(tuple(sectors(c, mod)[r] for r in (3, 5, 7)) for c in winners)
        assert parts == {(0, 12, 9): 1, (9, 9, 3): 8}
    print(label, 'total/max/at 21:', summary, 'sector checks:', checked)
    print('   signed count:frequency', sorted(freq.items()))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--all-sectors', action='store_true',
                        help='recompute every entry by summing over all group elements')
    full = parser.parse_args().all_sectors
    assert len(TESTS) == comb(7, 3)+5*comb(7, 5)+comb(8, 2)+7 == 175
    for p, q, r, expected in (
            (1, 1, 0, (16141, 16, 0)),
            (1, 1, 1, (1221, 21, 9)),
            (2, 1, 0, (1221, 11, 0)),
            (2, 1, 1, (163, 10, 0))):
        weights = [(1, 0)]*p+[(0, 1)]*q+[(1, 1)]*r+[ZERO]*(N-p-q-r)
        check(f'{p}{q}{r}', mixed(weights, 2), 6, expected, full)
    blocks = list(fourths())
    assert len(blocks) == 82
    check('order 4', (c for w in blocks for c in mixed(w, 4)), 12, (244, 12, 0), full)
    check('order 9', ninths(), 9, (54, 0, 0), full)


if __name__ == '__main__':
    main()
