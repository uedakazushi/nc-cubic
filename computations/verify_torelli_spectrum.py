"""Nine-variable cubic: elementary exact checks of the operator and its equality case.

Only standard Python.  Test matrices over the integers.  Polynomials in
noncommuting matrix variables are dictionaries of words and integer coefficients.
"""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import comb


@cache
def sets(n, k):
    return tuple(frozenset(x) for x in combinations(range(n), k))


def singular_values(n):
    """Check the Gram operator on the filtration by sums through a j-set."""
    total = Counter()
    for r in range(4):
        size, k = n - 2*r, 3 - r
        source = sets(size, k)
        target = sets(size, k + 3)
        channels = comb(n, r)*comb(n-r, r)
        multiplicity = 0
        for j in range(k + 1):
            # Characteristic vector of k-sets through a fixed j-set.
            # After applying the Gram matrix, the highest coefficient
            # is recovered by Boolean inclusion and exclusion.
            fixed = frozenset(range(j))
            value = {y: sum(fixed <= x <= y for x in source) for y in target}
            gram = {}
            for x in source:
                count = sum(v for y, v in value.items() if x <= y)
                assert gram.setdefault(x & fixed, count) == count
            eigen = sum((-1)**(j-len(u))*c for u, c in gram.items())
            assert eigen == comb(6-r-j, 3)*comb(n-3-r-j, 3)
            count = comb(size, j) - (comb(size, j-1) if j else 0)
            total[eigen] += count * channels
            multiplicity += count
        assert multiplicity == len(source)
    assert sum(total.values()) == comb(n, 3)**2
    assert sum(x*t for x, t in total.items()) == comb(n, 3)*comb(n-3, 3)**2
    if n == 9:
        assert total == {400: 1, 100: 80, 16: 1215, 1: 5760}
    assert total[20*comb(n-3, 3)] == 1 and total[10*comb(n-4, 3)] == n*n-1
    print("N", n, "squared singular values and multiplicities", sorted(total.items(), reverse=True))


def check_constants(n):
    m, z, p = comb(n, 2), comb(n, 3), comb(n, 5)
    p0 = Fraction(m*m, n*z)
    tr = m*comb(n-3, 3)
    c = 20*comb(n-3, 3)*p0 + 10*comb(n-4, 3)*(m-p0)
    assert tr*tr/c == p
    assert Fraction(tr, p) == Fraction(10*(n-5), n-2)
    assert Fraction(comb(n-1, 2), n-2) == Fraction(m, n)
    if n == 9:
        assert (p0, tr, c, p) == (Fraction(12, 7), 720, Fraction(28800, 7), 126)


def linear(x, y):
    """Entry of L_k, as a sum of ordered matrix variable indices."""
    if x == y:
        return [(i, i) for i in x]
    if len(x-y) == 1:
        return [(next(iter(x-y)), next(iter(y-x)))]
    return []


def check_channel():
    n = 9
    # Apply every M_I to all matrix entries, with no spectral formula.
    got = defaultdict(Counter)
    for i in sets(n, 3):
        away = {x: x | i for x in sets(n, 3) if x.isdisjoint(i)}
        for x, u in away.items():
            for y, v in away.items():
                got[u, v].update(linear(x, y))
    for u in sets(n, 6):
        for v in sets(n, 6):
            assert got[u, v] == Counter(linear(u, v)*10)


def equations(n, k):
    """Diagonal and distance-one entries before putting H^2 = nH."""
    words = {}
    for x in sets(n, k):
        near = {z: linear(x, z) for z in sets(n, k) if len(x-z) <= 1}
        for y in near:
            result = Counter((a, b) for z, row in near.items()
                             for a in row for b in linear(z, y))
            for letter in near[y]:
                result[(letter,)] -= n-k+1
            words[x, y] = result
    return words


def average(terms):
    c = Counter()
    length = 0
    for v in terms:
        c.update(v)
        length += 1
    assert length
    return {w: Fraction(v, length) for w, v in c.items() if v}


def mix(*weighted):
    c = Counter()
    for scale, term in weighted:
        c.update({key: scale * v for key, v in term.items()})
    return {key: v for key, v in c.items() if v}


def check_interpolation(n):
    """Recover every matrix identity at k=1 from k=3 and k=6."""
    level = {k: equations(n, k) for k in (1, 3, 6)}
    singles = [frozenset((i,)) for i in range(n)]
    means = {k: average(level[k][x, x] for x in sets(n, k)) for k in level}
    # mean_k = k*mean_1 + binom(k,2)*quadratic_term
    assert mix((Fraction(5, 9), means[3]), (Fraction(-1, 9), means[6])) == means[1]
    for i in singles:
        for j in singles:
            if i == j:
                continue
            diff, off = {}, {}
            for k in level:
                rest = [x for x in sets(n, k-1) if x.isdisjoint(i | j)]
                off[k] = average(level[k][x | i, x | j] for x in rest)
                diff[k] = average(mix((1, level[k][x | i, x | i]),
                                      (-1, level[k][x | j, x | j])) for x in rest)
            for seq in (diff, off):
                assert mix((Fraction(5, 3), seq[3]), (Fraction(-2, 3), seq[6])) == seq[1]
    print("N", n, "channel and ordered matrix identities OK")


if __name__ == "__main__":
    for N in range(7, 13):
        singular_values(N)
    for N in range(7, 151):
        check_constants(N)
    check_channel()
    check_interpolation(9)
    print("OK: Gram matrices for N=7..12; exact rank and trace for N=7..150.")
