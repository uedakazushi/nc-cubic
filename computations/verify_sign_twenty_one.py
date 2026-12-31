"""Euler equality for even sign codes of rank 8 in at most 21 variables.

The reduction to lengths 12 and 13 and the rank >=4 estimate are in
papers/sections/sign_twenty_one.tex.  All transforms are integral.
"""
from itertools import combinations, combinations_with_replacement

import numpy as np


R = 8
SIZE = 1 << R
WALSH = np.array([[(-1)**((u & g).bit_count()) for g in range(SIZE)]
                  for u in range(SIZE)], dtype=np.int64)
PAIRS = np.array([(u, v) for u in range(1, SIZE) for v in range(u+1, SIZE)
                  if v < (u ^ v)])
assert len(PAIRS) == 10795


def checks(q):
    """Parity-check matrix (T^t | I_q), as a list of columns."""
    units = tuple(1 << i for i in range(q))
    odds = [i for i in range(1, 1 << q) if i.bit_count() & 1]
    for left in combinations_with_replacement(odds, R):
        if any(left.count(a) < left.count(b) for a, b in zip(units, units[1:])):
            continue
        if not all(any(x & u for x in left) for u in units):
            continue
        cols = left+units
        total = 0
        for x in cols:
            total ^= x
        # At length 12 or 13 the forbidden weights >10, if even, are 12.
        if total == 0 or total in cols:
            continue
        yield cols


def dual(cols):
    return [sum(1 << j for j, x in enumerate(cols) if (x & a).bit_count() & 1)
            for a in range(1 << (len(cols)-R))]


def smooth_possible(words, m):
    """Look for m0+1 coordinates, no two in any weight-three dual word."""
    triples = [w for w in words if w.bit_count() == 3]
    for bits in combinations(range(m), 22-m):
        mask = sum(1 << k for k in bits)
        if all((mask & w).bit_count() <= 1 for w in triples):
            return False
    return True


def primal(cols):
    result = []
    for g in range(SIZE):
        p = 0
        for j in range(R):
            if g >> j & 1:
                p ^= cols[j]
        result.append(g | (p << R))
    return np.array(result)


def test_alternating(cols, numerator):
    """Check rank zero, all rank two, and the upper bound for rank >=4."""
    m = len(cols)
    unit = SIZE << m
    code = primal(cols)
    assert max(int(v).bit_count() for v in code) <= 10
    weight = np.array([1 << (m-k.bit_count()) for k in range(1 << m)])
    matrix = weight[code[:, None] | code[None, :]]
    assert matrix.sum() == numerator
    # Each entry of either transform has absolute value at most 2^(m+2R).
    one = matrix @ WALSH
    loss = one[:, 0] - one[:, 1:].max(axis=1)
    assert min(loss) > 0
    bound = numerator-int(np.sort(loss)[:240].sum())
    assert bound < unit

    both = WALSH @ one
    u, v = PAIRS.T
    values4 = (both[0, 0]+3*(both[u, 0]+both[v, 0]+both[u ^ v, 0])
               -6*both[u, v])
    assert np.all(values4 % 4 == 0)
    values = values4//4
    assert not np.any(values == unit)
    lo = max(values[values < unit], default=0)
    hi = min(values[values > unit], default=2*unit)
    # Check an extremal rank-two form directly, without the double transform.
    idx = values.argmax()
    i, j = PAIRS[idx]
    s = np.array([(k & int(i)).bit_count() & 1 for k in range(SIZE)])
    t = np.array([(k & int(j)).bit_count() & 1 for k in range(SIZE)])
    sign = 1-2*((s[:, None]*t[None, :]) ^ (t[:, None]*s[None, :]))
    assert np.sum(matrix*sign) == values[idx]
    return int(bound), int(lo), int(hi)


def run(q):
    m = R+q
    unit = SIZE << m
    counts = [0]*4
    bounds = []
    for cols in checks(q):
        counts[0] += 1
        words = dual(cols)
        if not smooth_possible(words, m):
            continue
        counts[1] += 1
        # Fourier expansion of 2^(-|g union h|) on the dual binary code.
        numerator = sum(5**(m-(s | t).bit_count()) for s in words for t in words)
        assert numerator % (1 << (2*q)) == 0
        numerator >>= 2*q
        if numerator < unit:
            continue
        counts[2] += 1
        bounds.append(test_alternating(cols, numerator))
        if numerator == unit:
            counts[3] += 1
            triples = [w for w in words if w.bit_count() == 3]
            assert len(triples) == 4 and all(not a & b for a, b in combinations(triples, 2))
    print(f'm={m}: {counts}, unit={unit}')
    if bounds:
        a, b, c = zip(*bounds)
        print('rank >=4 maximum bound; rank 2 below/above:', max(a), max(b), min(c))
    return counts, bounds


if __name__ == '__main__':
    c12, values = run(4)
    assert c12 == [871, 284, 84, 1]
    high, below, above = zip(*values)
    assert (max(high), max(below), min(above)) == (959998, 953158, 1093774)
    assert run(5) == ([36400, 2385, 0, 0], [])
    print('OK: rank 8 under the stated weight and smoothness constraints.')
