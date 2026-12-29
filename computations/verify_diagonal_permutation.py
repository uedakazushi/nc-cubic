"""Exact extremal Hochschild count for cubic-root commutation matrices.

For N=7 we enumerate affine solution spaces of the individual indicator
conditions instead of forming 14,348,907 large matrices at once.  For each
pair (A,B) the action on their summed indicator determines a star in the
independent (N-1) by (N-1) alternating block.  All other entries are free.
"""
from itertools import combinations, permutations
from math import comb

import numpy as np


def pairs(n, weight):
    for subset in combinations(range(2*n), weight):
        signs = np.zeros(2*n, dtype=np.int16)
        signs[list(subset)] = 1
        yield signs[:n], signs[n:]


def alternating(n, values):
    result = np.zeros((n, n), dtype=np.int16)
    for (i, j), x in zip(combinations(range(n-1), 2), values):
        result[i, j] = x
        result[j, i] = -x
    result[:, -1] = -result.sum(axis=1)
    result[-1, :] = -result[:, -1]
    return result % 3


def cayley(d):
    """Test rowwise equality (I-D) = T(I+D) for a permutation T."""
    n = len(d)
    e = np.eye(n, dtype=np.int16)
    return sorted(map(tuple, (e-d) % 3)) == sorted(map(tuple, (e+d) % 3))


def from_permutation(p):
    n = len(p)
    d = np.zeros((n, n), dtype=np.int16)
    for i in range(n):
        j, sign = p[i], -1
        while j != i:
            d[j, i] = sign
            j, sign = p[j], -sign
        if sign != -1:
            return None
    t = np.eye(n, dtype=np.int16)[list(p), :].T
    e = np.eye(n, dtype=np.int16)
    assert not np.any((e-d-t@(e+d)) % 3)
    assert not np.any((d+d.T) % 3) and not np.any(d.sum(axis=0) % 3)
    return d % 3


def expected_indices(n):
    indices = set()
    for p in permutations(range(n)):
        d = from_permutation(p)
        if d is None:
            continue
        assert cayley(d)
        index = sum(int(d[i, j])*3**k for k, (i, j) in enumerate(combinations(range(n-1), 2)))
        assert index not in indices
        indices.add(index)
    return indices


def all_counts(n):
    d = (3-n % 3)
    edges = list(combinations(range(n-1), 2))
    free_size = comb(n-2, 2)
    size = 3**free_size
    ids = np.arange(size, dtype=np.int32)
    free = ((ids[:, None] // (3**np.arange(free_size))) % 3).astype(np.int16)
    weights = (3**np.arange(len(edges))).astype(np.int32)
    counts = np.zeros(3**len(edges), dtype=np.uint16)
    for a, b in pairs(n, 2*d):
        total = a+b
        m = (total[:-1] - total[-1]) % 3
        v = ((a-b) - n*(a-b).sum()) % 3   # 1/n = n in F_3
        if not m.any():
            if not v.any():
                counts += 1
            continue
        if m@v[:-1] % 3:
            continue
        pivot = int(np.flatnonzero(m)[0])
        # D_0 m=v[:-1] for the alternating principal block D_0.
        acc = np.tile(v[:-1], (size, 1)).astype(np.int16)
        index = np.zeros(size, dtype=np.int32)
        k = 0
        for w, (i, j) in zip(weights, edges):
            if pivot in (i, j):
                continue
            acc[:, i] -= m[j]*free[:, k]
            acc[:, j] += m[i]*free[:, k]
            index += w*free[:, k].astype(np.int32)
            k += 1
        assert k == free_size
        for w, (i, j) in zip(weights, edges):
            if pivot not in (i, j):
                continue
            rhs = acc[:, i] if pivot == j else -acc[:, j]
            index += w*((m[pivot]*rhs) % 3).astype(np.int32)
        # The free positions uniquely recover the row of "free".
        counts[index] += 1
    bound = comb(n, d)
    assert counts.max() == bound
    indices = expected_indices(n)
    assert set(np.flatnonzero(counts == bound)) == indices
    print(f"N={n}: {len(counts)} matrices; maximum {bound} attained by exactly"
          f" the {len(indices)} odd-cycle permutations.")
    print(dict(zip(*[a.tolist() for a in np.unique(counts, return_counts=True)])))
    return counts


def independent_residues(d, level):
    # Count signed exponents of a Fermat residue directly, with no Cayley test.
    n = len(d)
    ans = 0
    for deficit in range(n+1):
        extra = n-3*level-deficit
        if extra < 0 or extra % 2:
            continue
        for complement in combinations(range(n), deficit):
            mask = np.ones(n, dtype=np.int16)
            mask[list(complement)] = 0
            if not mask.any():
                continue
            indices = np.flatnonzero(mask)
            for negatives in combinations(indices, extra//2):
                w = mask.copy()
                w[list(negatives)] = -1
                g = d @ w % 3
                if np.array_equal(g == g[indices[0]], mask):
                    ans += 1
    return ans


def spot_checks(n, counts):
    level = n//3 - (n % 3 == 1)
    rng = np.random.default_rng(124)
    choose = set(range(len(counts))) if n == 5 else set(rng.choice(len(counts), 100))
    choose.update(np.flatnonzero(counts == counts.max())[:30])
    for i in choose:
        d = alternating(n, (int(i)//3**j % 3 for j in range(comb(n-1, 2))))
        assert int(counts[i]) == independent_residues(d, level)
    print(f"Direct sector counts agree on {len(choose)} matrices.")


if __name__ == "__main__":
    for size_n in (5, 7):
        spot_checks(size_n, all_counts(size_n))
