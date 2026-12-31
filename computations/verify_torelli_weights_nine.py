"""Checks for cubic-torelli §12, nine variables. Python 3.10+, no packages.

Compute in actual quotient rings over F_101, using sparse elimination in
degrees 2, 3 and 6.  No tensor-product decomposition is used for this.
Separately test weight multiplicities on bounded integer multisets.
"""
from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import comb

P = 101


def add(row, key, c):
    y = (row.get(key, 0)+c) % P
    if y:
        row[key] = y
    else:
        row.pop(key, None)


class Span:
    def __init__(self, rows=()):
        self.pivots = {}
        for row in rows:
            self.insert(row)

    def normal(self, row):
        row = dict(row)
        out = {}
        while row:
            k = max(row)
            t = row.pop(k)
            if k not in self.pivots:
                out[k] = t
            else:
                for j, x in self.pivots[k].items():
                    add(row, j, -t*x)
        return out

    def insert(self, row):
        row = self.normal(row)
        if row:
            k = max(row)
            inv = pow(row.pop(k), -1, P)
            self.pivots[k] = {j: inv*x % P for j, x in row.items()}

    def __len__(self):
        return len(self.pivots)


@cache
def monomials(k):
    return tuple(combinations_with_replacement(range(9), k))


def times(u, v):
    return tuple(sorted(u+v))


def equations(a):
    middle = 8-a
    assert pow(-2, middle, P) != 1
    for i in list(range(a))+[8]:
        yield {(i, i): 1}
    for i in range(middle):
        j, k = a+(i+1) % middle, a+(i+2) % middle
        q = {(a+i, a+i): 1, times((j,), (k,)): 2}
        for r in range(a):
            q[r, 8] = pow(i+1, r, P)
        yield q


def ring(a):
    q = list(equations(a))
    weights = (0,)*a + (1,)*(8-a) + (2,)
    assert len(q) == 9

    def wt(u):
        return sum(weights[i] for i in u)

    def filt(j, r):
        return Span(normal(x) for x in monomials(j) if sum(i < a for i in x) >= r)

    def degree(j):
        rows = Span({times(x, u): t for x, t in f.items()}
                    for f in q for u in monomials(j-2))
        assert len(rows) + comb(9, j) == comb(8+j, j)
        return rows

    @cache
    def normal(x):
        return relations[len(x)].normal({x: 1})

    relations = {j: degree(j) for j in (2, 3, 6)}
    bases = {j: [u for u in monomials(j) if u not in rel.pivots]
             for j, rel in relations.items()}
    for j in (2, 3, 6):
        assert Counter(map(wt, bases[j])) == Counter(map(wt, combinations(range(9), j)))
    for j in (3, 6):
        for r in range(min(a, j)+1):
            sub = filt(j, r)
            assert len(sub) == sum(comb(a, i)*comb(9-a, j-i) for i in range(r, min(j, a)+1))
            assert Counter(map(wt, sub.pivots)) == Counter(
                wt(m) for m in combinations(range(9), j) if sum(i < a for i in m) >= r)

    def deriv(i, j):
        row = {}
        for s, f in enumerate(q):
            for x, t in f.items():
                for k in range(2):
                    if x[k] == i:
                        for z, c in normal(times((j,), (x[1-k],))).items():
                            add(row, (s, z), t*c)
        return row

    dim = 81-len(Span(deriv(i, j) for i, j in product(range(9), repeat=2)))
    assert dim == 2

    def ann(j, r):
        # F^r A_j is spanned by products of the specified monomials.
        source = [x for x in monomials(j) if sum(i < a for i in x) >= r]
        if j == 6:
            # For degree 6 use the perfect pairing with A_3. Recover the
            # product space in A_6 using actual degree-three multiplications.
            b = min(3, r//2)
            xs = [x for x in monomials(3) if sum(i < a for i in x) >= b]
            ys = [x for x in monomials(3) if sum(i < a for i in x) >= r-b]
            lhs = Span(normal(times(x, y)) for x, y in product(xs, ys))
            rhs = Span(normal(x) for x in source)
            assert len(lhs) == len(rhs) and all(not lhs.normal(normal(x)) for x in source)
            return 84-len(lhs)
        mat = Span()
        for m in bases[3]:
            row = {}
            for i, x in enumerate(source):
                for w, c in normal(times(x, m)).items():
                    add(row, (i, w), c)
            mat.insert(row)
        return 84-len(mat)

    tests = {1: [(3, 1, 1)], 2: [(3, 2, 1), (3, 1, 2)],
             3: [(3, 3, 1), (6, 2, 2)], 4: [(3, 3, 2), (6, 4, 1)]}
    dims = []
    for j, r, level in tests[a]:
        observed = ann(j, r)
        assert observed == len(filt(3, level))
        dims.append(observed)
    print("weight-zero variables:", a, "derivations:", dim, "annihilators:", dims)


def star():
    # Necessary conditions in the squarefree model.  A nonzero component
    # forces every complementary pair, including its multiplicity.
    triples = list(combinations(range(8), 3))
    pairs = list(combinations(range(8), 2))
    rest = [[i for i, b in enumerate(pairs) if not set(t).intersection(b)] for t in triples]
    checked = 0
    for w in combinations_with_replacement(range(1, 9), 8):
        t = [w[i]+w[j]+w[k] for i, j, k in triples]
        p = [w[i]+w[j] for i, j in pairs]
        keep = {i for i, x in enumerate(t) if x in p}
        while keep:
            available = Counter(t[i] for i in keep)
            new = {i for i in keep if Counter(p[j] for j in rest[i]) <= available}
            assert len(new) < len(keep)
            keep = new
        checked += 1
    assert checked == comb(15, 8)
    print("positive weight lists:", checked)


if __name__ == "__main__":
    moments = [36-9*2**i+3**i for i in range(9)]
    assert moments == [28, 21, 9, -9, -27, -9, 189, 1071, 4293]
    print("power sum coefficients:", moments)
    for n in range(1, 5):
        ring(n)
    star()
