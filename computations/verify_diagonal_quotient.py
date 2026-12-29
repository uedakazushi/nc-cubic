"""Hochschild counts and the quotient by the scalar line when 3 divides N.

Run from the repository root with python3 computations/verify_diagonal_quotient.py.
The full enumeration is only for six variables. All arithmetic is integral.
"""

from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb

import numpy as np

from verify_diagonal_permutation import alternating, from_permutation, independent_residues
from verify_diagonal_rotation import normalize


def inverse(a):
    """Inverse over F_3, or None if singular."""
    n = len(a)
    aug = np.hstack((a, np.eye(n, dtype=int))) % 3
    for j in range(n):
        choices = np.flatnonzero(aug[j:, j])
        if not len(choices):
            return None
        k = int(choices[0]) + j
        aug[[j, k]] = aug[[k, j]]
        aug[j] = aug[j]*aug[j, j] % 3
        factors = aug[:, j].copy()
        factors[j] = 0
        aug = (aug - factors[:, None]*aug[j]) % 3
    assert np.array_equal(aug[:, n:] @ a % 3, np.eye(n))
    return aug[:, n:]


def reduced(a):
    """Endomorphism of 1^perp / <1> in the basis e_i-e_{N-1} (i<=N-2)."""
    n = len(a)
    assert n % 3 == 0
    assert not np.any((a.sum(0) - a.sum(0)[0]) % 3)
    assert not np.any((a.sum(1) - a.sum(1)[0]) % 3)
    diff = a[:, :-2] - a[:, [-2]]
    return (diff[:-2] - diff[-1]) % 3


def cayley(a):
    e = np.eye(len(a), dtype=int)
    b = inverse(e+a)
    return None if b is None else (e-a) @ b % 3


def anchor(a):
    """Apply the last-column twist."""
    s = a[:, [-1]]
    return (a + s.T - s) % 3


def signature(a):
    return tuple(int(x) for x in a.ravel())


def cycle_type(p):
    left = set(range(len(p)))
    result = []
    while left:
        x = min(left)
        length = 0
        while x in left:
            left.remove(x)
            length += 1
            x = p[x]
        result.append(length)
    return tuple(sorted(result))


@lru_cache(None)
def indicators(n, r):
    result = np.zeros((comb(n, r), n), dtype=int)
    for j, subset in enumerate(combinations(range(n), r)):
        result[j, list(subset)] = 1
    return result


def indicator_counts(d):
    """Return dimensions in degrees k-1, k-2 by counting (3,0), (3,3), etc."""
    n = len(d)
    triple = indicators(n, 3)
    sextuple = indicators(n, 6)
    # For (U,V) the condition is (I-D)1_U=(I+D)1_V modulo <1>.
    def labels(x, sign):
        out = x + sign*(x@d.T)
        return Counter(map(tuple, (out[:, :-1]-out[:, [-1]]) % 3))
    zero = (0,)*(n-1)
    a, b = labels(triple, -1), labels(triple, 1)
    hh1 = a[zero]+b[zero]
    hh2 = sum(v*b[u] for u, v in a.items())
    hh2 += labels(sextuple, -1)[zero] + labels(sextuple, 1)[zero]
    return hh1, hh2


@lru_cache(None)
def cubics(n):
    return np.array([np.bincount(subset, minlength=n) for subset
                     in combinations_with_replacement(range(n), 3)], dtype=int)


def central(d):
    m = cubics(len(d))
    return {tuple(row) for row in m[(m @ d.T % 3 == 0).all(axis=1)]}


def six_variables():
    actions = {}
    for p in permutations(range(6)):
        t = reduced(np.eye(6, dtype=int)[list(p), :].T)
        for sign in (1, -1):
            key = signature(sign*t % 3)
            assert key not in actions
            actions[key] = (sign, cycle_type(p), p)
    assert len(actions) == 1440
    counts, sectors = Counter(), Counter()
    negative = {}
    for values in product(range(3), repeat=6):
        d = np.pad(alternating(5, values), ((0, 1), (0, 1)))
        assert np.array_equal(d, anchor(d))
        q = cayley(reduced(d))
        h1, h0 = indicator_counts(d)
        assert h1 == independent_residues(d, 1)
        assert h0 == independent_residues(d, 0)+2
        sectors[h1, h0] += 1
        assert (q is None) == bool(h1)
        if q is None:
            continue
        assert h0 == 22
        sign, kind, p = actions[signature(q)]
        counts[sign, kind] += 1
        if sign == 1:
            e = from_permutation(p)
            assert np.array_equal(d, anchor(e)) and central(d) == central(e)
        else:
            m = central(d)
            assert len(m) == {(1, 5): 6, (2, 4): 12}[kind]
            if kind == (2, 4):
                short = tuple(i for i in range(6) if p[p[i]] == i)
                assert len(short) == 2
                long_pairs = {tuple(sorted((i, p[p[i]]))) for i in range(6)
                              if i not in short}
                predicted = {tuple(3*row) for row in np.eye(6, dtype=int)}
                predicted.update(tuple(np.bincount(t, minlength=6))
                                 for t in combinations_with_replacement(short, 3))
                predicted.update(tuple(np.bincount((i, j, a), minlength=6))
                                 for i, j in long_pairs for a in short)
                assert m == predicted
            negative.setdefault(kind, (p, d))
    assert sum(sectors.values()) == 729
    assert counts == {(1, (1,)*6): 1, (1, (1, 1, 1, 3)): 40,
                      (1, (3, 3)): 40, (1, (1, 5)): 144,
                      (-1, (1, 5)): 144, (-1, (2, 4)): 90}
    print("N=6, anchored forms by (HH_1, HH_0):", dict(sorted(sectors.items())))
    print("N=6, sign and cycle types when HH_1 vanishes:", dict(sorted(counts.items())))
    for kind, (p, d) in sorted(negative.items()):
        print("Negative type", kind, "permutation", p, "sample:")
        print(d)


def samples():
    rng = np.random.default_rng(35957)
    for n in (9, 12, 15):
        dcount = comb(n-2, 2)
        checked, extremal, singular = 0, 0, 0
        for trial in range(50):
            perm = None
            if trial < 10:
                while perm is None:
                    p = rng.permutation(n)
                    perm = from_permutation(p)
                d = anchor(perm)
                assert central(d) == central(perm)
                assert np.array_equal(cayley(reduced(d)),
                                      reduced(np.eye(n, dtype=int)[p, :].T))
            else:
                d = np.pad(alternating(n-1, rng.integers(0, 3, dcount)),
                           ((0, 1), (0, 1)))
            h1, h2 = indicator_counts(d)
            checked += 1
            if n == 9:
                assert h1 == independent_residues(d, 2)
                assert h2 == independent_residues(d, 1)
            assert h2 <= comb(n, 3)
            normalized = normalize(d.tolist(), 3, False)
            assert (normalized is not None) == (h2 == comb(n, 3))
            if cayley(reduced(d)) is None:
                singular += 1
                assert h2 < comb(n, 3)
            if h2 == comb(n, 3):
                assert h1 == 0
                extremal += 1
            if perm is not None:
                assert np.array_equal(perm, normalized)
                assert (h1, h2) == (0, comb(n, 3))
        print(f"N={n}: {checked} tests, {extremal} extremal, "
              f"{singular} singular quotient matrices.")


if __name__ == "__main__":
    six_variables()
    samples()
