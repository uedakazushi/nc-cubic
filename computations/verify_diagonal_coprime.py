"""Exact checks of the Fourier and dimension arguments for 3-prime orders.

The Fourier tests are finite group tests and need not come from a smooth
hypersurface.  Entries of a point in (Z/m)^2 are in the standard basis.
The alternating form identifies a point with a character.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import product
from math import comb


def divpoly(p, q):
    """Euclidean division by a monic integral polynomial, little endian."""
    a = [0]*max(0, len(p)-len(q)+1)
    p = list(p)
    for i in reversed(range(len(a))):
        a[i] = p.pop()
        for j, c in enumerate(q[:-1]):
            p[i+j] -= a[i]*c
    return a, p


@cache
def cyclo(m):
    a = [-1]+[0]*(m-1)+[1]
    for d in range(1, m):
        if not m % d:
            a, r = divpoly(a, cyclo(d))
            assert not any(r)
    return a


def value3(n):
    assert n
    a = 0
    while not n % 3:
        n //= 3
        a += 1
    return a


def check(m, cols):
    zero = (0, 0)
    group = list(product(range(m), repeat=2))
    def pair(a, b):
        return (a[0]*b[1]-a[1]*b[0]) % m

    @cache
    def cyclic(a):
        return frozenset((i*a[0] % m, i*a[1] % m) for i in range(m))

    # First method. Direct sum over h with exact cyclotomic reduction.
    support = {g: sum(1 << i for i, c in enumerate(cols) if pair(g, c))
               for g in group}
    assert sum(not s for s in support.values()) == 1
    direct = {}
    for g in group:
        powers = [0]*m
        for h in group:
            n = len(cols)-(support[g] | support[h]).bit_count()
            powers[pair(g, h)] += (-2)**n
        _, rem = divpoly(powers, cyclo(m))
        assert not any(rem[1:])
        direct[g] = Fraction(rem[0], m*m)

    # Second method. Expand once per distinct cyclic subgroup, keeping the
    # running sum of subgroups and grouping equal terms before evaluation.
    multiplicity = Counter(cyclic(c) for c in cols)
    scale = {s: (-2)**n-1 for s, n in multiplicity.items()}
    table = {frozenset([zero]): 1}
    for s, c in scale.items():
        new = defaultdict(int, table)
        for t, b in table.items():
            u = frozenset(((x+i) % m, (y+j) % m)
                          for x, y in t for i, j in s)
            new[u] += b*c
        table = new
    combi = defaultdict(Fraction)
    for t, c in table.items():
        for g in t:
            if not any(pair(g, h) for h in t):
                combi[g] += Fraction(c, len(t))
    assert all(combi[g] == direct[g] for g in group)

    # A nonzero translation must see a Fourier coefficient of prescribed
    # 3-adic valuation. Check every translate, including nonprimitive ones.
    generators = {cyclic(c): c for c in cols}
    counts = Counter()
    for u in group[1:]:
        choices = [s for s, c in generators.items() if pair(u, c)]
        s = min(choices, key=lambda t: (value3(scale[t]), -len(t)))
        d = direct[generators[s]]
        val = value3(scale[s])
        assert value3(d.numerator) == val
        diff = d-Fraction(scale[s], len(s))
        assert not diff or value3(diff.numerator) > val
        counts[val] += 1
    return counts


def orbit(m, a):
    ans = []
    while a not in ans:
        ans.append(a)
        a = tuple(-2*t % m for t in a)
    return ans


def examples():
    counts = Counter()
    for m in [2, 4, 5, 7, 8, 10, 11, 14, 16, 20]:
        s = orbit(m, (1, 0)) + orbit(m, (0, 1))
        for l in [1, 3, 9]:
            counts.update(check(m, s*l+[(0, 0)]))
        counts.update(check(m, s*3+orbit(m, (1, 1))*9+orbit(m, (0, 1))))
    print("translation witnesses by valuation:", sorted(counts.items()))


def profiles():
    types = []
    # Distinct nonzero coordinate functionals on a two-dimensional space.
    for num in (2, 3):
        for e in range(2, 6):
            for sizes in product(range(1, 5), repeat=num):
                for mask in (1, 2, 3):
                    subset = [i for i, v in enumerate((1, 2, 3)[:num])
                              if (mask & v).bit_count() % 2]
                    n = sum(sizes[i] for i in subset)
                    if n % 2 or n+(e-1)*len(subset) >= 6:
                        break
                else:
                    types.append((e, sizes))
    assert types == [(2, (1, 1, 1))]
    print("exponent and multiplicities before the rank test:", types)
    for n in range(15, 301):
        upper = 2*(n-4+comb(n-4, 2))
        ranks = []
        for s in range(2, n//2+1):
            f = n-2*s
            trace = comb(f, 3)+s*f
            by_trace = (comb(n, 3)-trace)//2
            # Cubic monomials with one or three nontrivial signs,
            # minus the corresponding part of the gradient ideal.
            a = n-s
            direct = s*comb(a+1, 2)+comb(s+2, 3)-2*a*s
            assert direct == by_trace
            ranks.append(direct)
        assert min(ranks) == upper+2
    print("minimum rank minus upper bound = 2 for N=15,...,300")


if __name__ == "__main__":
    examples()
    profiles()
