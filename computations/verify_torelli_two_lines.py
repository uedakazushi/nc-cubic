"""Checks for cubic-torelli 12.14--12.18. Run from the repo root, Python >= 3.10.

Use integer arithmetic for the minor in the example, graph enumeration for
squarefree quotients, and F_101 for direct linear equations in nine variables.
"""
from functools import cache
from itertools import combinations
from math import comb

from verify_torelli_weights_nine import P, Span, add, times


def det(a):
    # Integer elimination with exact divisions (Bareiss).
    sign = 1
    prev = 1
    for i in range(len(a)-1):
        if a[i][i] == 0:
            k = next(k for k in range(i+1, len(a)) if a[k][i])
            a[i], a[k] = a[k], a[i]
            sign *= -1
        p = a[i][i]
        for k in range(i+1, len(a)):
            for j in range(i+1, len(a)):
                b = p*a[k][j]-a[k][i]*a[i][j]
                assert b % prev == 0
                a[k][j] = b//prev
            a[k][i] = 0
        prev = p
    return sign*a[-1][-1]


def pairs(s):
    return [tuple(int(i)-1 for i in k) for k in s.split()]


p = pairs("12 34 56")
q = pairs("57 67 47 36")


def example():
    omit = pairs("37 45 46 47 56 57 67")
    m = []
    for f in (p, q):
        for b in combinations(range(7), 2):
            if f == q and b in omit:
                continue
            m.append([int(set(b) <= set(a) and tuple(i for i in a if i not in b) in f)
                      for a in combinations(range(7), 4)])
    assert len(m) == 35 and len(m[0]) == 35
    d = det(m)
    assert d == -16
    print("35 x 35 minor:", d)


def graph_test():
    # Keep exactly t squarefree products of two of the seven variables.
    # The survivors in degree j are the j-cliques.
    edges = list(combinations(range(7), 2))
    counts = [0]*8
    maxima = [[0]*3 for _ in range(8)]
    for t in range(8):
        for keep in combinations(edges, t):
            counts[t] += 1
            link = [0]*7
            for i, j in keep:
                link[i] |= 1 << j
            three = four = five = verts = 0
            used = set()
            for i, j in keep:
                tail = link[i] & link[j]
                while tail:
                    k = tail.bit_length()-1
                    tail ^= 1 << k
                    three += 1
                    verts |= (1 << i) | (1 << j) | (1 << k)
                    used.update(((i, j), (i, k), (j, k)))
                    after = link[i] & link[j] & link[k]
                    while after:
                        l = after.bit_length()-1
                        after ^= 1 << l
                        four += 1
                        five += (link[i] & link[j] & link[k] & link[l]).bit_count()
            assert verts.bit_count() <= len(used) <= t
            assert not five and (len(used) > 6 or four <= 1)
            maxima[t] = list(map(max, maxima[t], (three, four, five)))
        assert counts[t] == comb(21, t)
    print("graphs:", sum(counts), "maxima in degrees 3, 4, 5:", maxima)


@cache
def sf(j):
    return tuple(combinations(range(9), j))


@cache
def mul(m, b, mixed):
    """Trivial squares or two additional triangular relations, x_8^2=p, x_9^2=q."""
    u = times(m, b)
    for i in range(9):
        if u.count(i) < 2:
            continue
        if not mixed or i < 7:
            return {}
        v = list(u)
        v.remove(i)
        v.remove(i)
        out = {}
        for t in (p, q)[i-7]:
            for a, c in mul(t, tuple(v), mixed).items():
                add(out, a, c)
        return out
    return {u: 1}


def symmetry(keep, mixed, change):
    # A basis of E. The omitted seven coordinates need not be complementary
    # to a monomial space defined by the generators of (E).
    basis = []
    for j, e in enumerate(sf(2)):
        if e in keep:
            continue
        a = {e: 1}
        if change and j % 4 == 0:
            a[keep[j % len(keep)]] = j+2
        basis.append(a)
    assert len(basis) == 29

    def prod(i, u):
        out = {}
        for a, c in basis[i].items():
            for b, e in mul(a, u, mixed).items():
                add(out, b, c*e)
        return out

    def image(degree):
        return Span(prod(i, u) for i in range(len(basis)) for u in sf(degree-2))

    assert len(image(5)) == 126
    values = [[prod(i, u) for u in sf(3)] for i in range(len(basis))]
    kernel = Span()
    # Unknown f(a_j) in the squarefree cubic basis. One scalar equation
    # for each output monomial in the fifth graded piece.
    for i, j in combinations(range(len(basis)), 2):
        equations = {}
        for r, s, sign in ((i, j, 1), (j, i, -1)):
            for k, value in enumerate(values[r]):
                for b, c in value.items():
                    add(equations.setdefault(b, {}), (s, k), sign*c)
        for equation in equations.values():
            kernel.insert(equation)
    nullity = len(basis)*len(sf(3))-len(kernel)
    assert nullity == 9
    # Also check the dimension of the known solutions.
    multiples = Span({(i, b): c for i in range(len(basis))
                      for b, c in prod(i, v).items()} for v in sf(1))
    assert len(multiples) == nullity
    print("mixed:", mixed, "changed:", change, "nullity:", nullity,
          "R in degrees 3,4:", [comb(9, j)-len(image(j)) for j in (3, 4)])


def two_forms():
    # Both columns have the same source; the two equations are concatenated.
    y = (7,), (8,)
    joint = Span({(i, a): c for i in range(2) for a, c in mul(y[i], u, True).items()}
                 for u in sf(2))
    target = Span(mul(x, u, True) for x in y for u in sf(3))
    assert len(joint) == 36 and len(target) == 126
    # Recover x_1,x_2 from the rank-two equation for phi = identity.
    rows = Span()
    for j in range(2):
        for v in sf(1):
            rows.insert({(u, a): c*(1-2*j) % P for u in sf(2)
                         for a, c in mul(v+y[1-j], u, True).items()})
    assert len(rows) == 17
    print("G:", len(joint), "kernel:", 168-len(target), "pair solutions:", 18-len(rows))


if __name__ == "__main__":
    assert P == 101
    example()
    graph_test()
    two_forms()
    for keep in ("12 13 14 23 24 34 89", "12 13 14 23 24 34 15",
                 "12 13 23 45 46 56 17", "12 23 34 45 56 67 17"):
        symmetry(pairs(keep), False, False)
    symmetry(pairs("12 13 14 23 24 34 89"), True, False)
    symmetry(pairs("12 13 14 23 24 34 89"), True, True)
