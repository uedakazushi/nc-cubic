"""Independent checks of projections, shadows, and the weight argument.

No external libraries. All assertions are on integers. Run without -O.
"""

from collections import Counter
from itertools import combinations
from math import comb


def shadow_formula(n):
    """Blocks of triples through the first vertex, as in the proof."""
    f = [0]
    for r in range(n - 2, 0, -1):
        a = f[-1]
        f.extend(a + comb(r, 4) - comb(r - j, 4) for j in range(1, r + 1))
    assert len(f) == comb(n - 1, 2) + 1
    return f


def shadow_count(n):
    """Count the 6-sets directly, inserting one triple at a time."""
    seen = set()
    yield 0
    for a in combinations(range(n), 3):
        if 0 not in a:
            break
        u = sum(1 << i for i in a)
        for b in combinations([i for i in range(n) if i not in a], 3):
            seen.add(u | sum(1 << i for i in b))
        yield len(seen)


def lower_by_splitting(n, d, j, bound):
    """Lower shadow via cases with or without the last vertex.

    Truncate at 'bound' and iterate on the ground set size.  Only indices
    with d - j <= 3 are required when eliminating successive vertices.
    """
    from functools import cache

    @cache
    def rec(m, t, s):
        if m < t:
            return (0,)
        length = min(comb(m, t), bound)
        if t == s:
            return tuple(range(length + 1))
        if not s:
            return (0,) + (1,) * length
        u, v, w = rec(m - 1, t, s), rec(m - 1, t - 1, s), rec(m - 1, t - 1, s - 1)
        r = [comb(m, s)] * (length + 1)
        for i, a in enumerate(u):
            for k, b in enumerate(v[: length - i + 1]):
                # The two lower shadows avoiding the last vertex may overlap.
                r[i + k] = min(r[i + k], max(a, b) + w[k])
        return tuple(r)

    return list(rec(n, d, j))


def inequalities(n):
    m, M, P = comb(n, 2), comb(n - 1, 2), comb(n, 5)
    H = M - 2
    f = shadow_formula(n)
    assert f[M] == comb(n - 1, 5)
    assert 2 * (n + 1) < H and 2 * H - m > n - 4
    assert 3 * (n - 1) > 2 * (n + 1)
    for r in range(n - 2, n + 1):
        assert r * H > 4 * m
        assert 2 * r // (r - 3) <= 2
    a = min(f[s] + f[m - s] for s in range(n + 2, m // 2 + 1))
    b = min(f[s] + f[H - s] for s in range((H - n) // 2, H // 2 + 1))
    assert min(a, b) > P
    if n <= 14:
        print(n, "P and both minima:", P, a, b)
        assert (a, b) == [(793, 812), (1317, 1401), (2077, 2231)][n - 12]
        assert f == list(shadow_count(n))
        assert f == lower_by_splitting(n, n - 3, n - 6, M)
        assert all(f[x] + f[y] >= f[x + y] for x in range(M + 1) for y in range(M - x + 1))
    if n >= 15:
        assert 4 * comb(n - 2, 4) + 7 * comb(n - 4, 3) > 4 * comb(n - 1, 4)
        assert 2 * n - 3 <= comb(n - 6, 2)
        assert H - n - 1 >= 2 * (2 * n - 5)
    z, v = n - 12, n - 14
    assert 2 * (f[n + 2] - comb(n - 1, 4)) == z**3 + 13 * z**2 + 44 * z + 2
    diff = 120 * (comb(n - 3, 4) - comb(n - 2, 3))
    diff -= 2 * (2 * n - 3) * (n - 8) * (n - 9) * (n - 10)
    assert diff == v**4 + 60 * v**3 + 989 * v**2 + 5490 * v + 7200


def weights(n):
    """Check differences of triples and normalisation of all pairs."""
    vertices = set(range(n))
    triples = list(map(frozenset, combinations(range(n), 3)))
    pairs = list(map(frozenset, combinations(range(n), 2)))
    counts = Counter((a - b, b - a) for a in triples for b in triples if a != b)
    for (a, b), v in counts.items():
        assert len(a) == len(b)
        assert v == comb(n - 2 * len(a), 3 - len(a))
    for q in range(3):
        high = set(range(n - q))
        hits = Counter()
        for x in pairs:
            for y in triples:
                if x.isdisjoint(y):
                    left = high - (x | y)
                    assert left
                    hits[x | y] += 1
        assert len(hits) == comb(n, 5) and set(hits.values()) == {10}
        for x in pairs:
            for y in pairs:
                # Any two pairs fit in a five-set even after omitting two rows.
                assert len(high - (x | y)) >= 2
                assert len(vertices - (x | y)) - 2 >= 5 - len(x | y)
    print(n, "weights:", len(triples), "triples and", len(hits), "five-sets")


if __name__ == "__main__":
    for N in range(12, 151):
        inequalities(N)
    for N in range(12, 15):
        weights(N)
    print("OK: N = 12..150 for inequalities, 12..14 for direct counts and weights.")
