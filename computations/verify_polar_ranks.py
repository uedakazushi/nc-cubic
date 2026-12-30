"""Ternary polar rank and the term B_3 of the seven-variable formula.

The labels are the names of the integrals in notes/polar-ranks.md.
The inputs use plane coordinates (weights of D). A point with label x is
a coordinate point of P(D dual), with tautological line of weight -x.
All characteristic numbers are computed in rational arithmetic.
"""

from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product, permutations
from collections import Counter, defaultdict
from math import prod


def minus(allseq, sub):
    a = list(allseq)
    for s in sub:
        a.remove(s)
    return tuple(a)


def exc(a, x):
    return minus(a, (x,))


def other(a, x):
    (b,) = exc(a, x)
    return b


def sym(S, k):
    return tuple(sum(u) for u in combinations_with_replacement(S, k))


def delta(I, J):
    return tuple(j - i for i in I for j in J)


def coeff(k, positive, negative):
    if k < 0:
        return 0
    v = [1] + [0] * k
    for a in positive:
        for j in range(k, 0, -1):
            v[j] += a * v[j - 1]
    for a in negative:
        for j in range(1, k + 1):
            v[j] += a * v[j - 1]
    return v[k]


class Point:
    """Tangent weights T, boundary normals L and (point, divisor) for the
    successive length-one quotients of the evaluation bundle.
    """

    def __init__(self, tangent, log=(), R=()):
        self.T = tangent
        self.L = log
        self.R = R

    def add(self, t, b=()):
        return Point(self.T + t, self.L + b, self.R)

    def addR(self, x, e=0):
        return Point(self.T, self.L, self.R + ((x, e),))

    def ev(self, d):
        return tuple(d * x - e for x, e in self.R)

    def proj(self, S, avoid=None):
        for u in S:
            rel = delta((u,), exc(S, u))
            if u == avoid:
                assert len(rel) == 1
            yield self.add(rel, rel if u == avoid else ()), u


def curve(D, line):
    L = exc(D, line)
    for a in L:
        yield a, a - other(L, a)


def split_blow(P, d, e):
    # center of codimension 2 in a smooth pair, d log, e regular
    assert d in P.L
    for x in (d, e):
        y = other((d, e), x) - x
        log = (x,) if x == d else (x, y)
        N = Point(minus(P.T, (d, e)), exc(P.L, d), P.R)
        yield N.add((x, y), log), x


def X_points(D, l, base, a, b):
    """Planes of x, blown up at a then at b on the strict transform of l."""

    L = exc(D, l)
    for x in D:
        U = delta(exc(D, x), (x,))
        one = []
        if x != a:
            one = [(U, 0, sum(D) - x - a)]
        else:
            one = [((d, other(U, d) - d), d, sum(D) - x - a + d) for d in U]
        for T1, e1, M1 in one:
            at2 = x == b and M1 == l
            if at2:
                tau = b - other(L, b)
                n = b - l - e1
                assert sorted(T1) == sorted([tau, n])
                two = [((tau, n - tau), tau, True), ((n, tau - n), n, False)]
            else:
                two = [(T1, 0, M1 == l)]
            for T2, e2, in_line in two:
                p = base.add(T2).addR(x, e1 + e2)
                yield p, x, M1, e1, e2, in_line


def line_points(D, l, base, a, b, section=None):
    L = exc(D, l)
    for x, w in curve(D, l):
        if section is not None and section != x:
            continue
        p = base if section is not None else base.add((w,))
        yield p.addR(x, w * ((x == a) + (x == b))), x


def E_points(D, l, base, a, b):
    """Strict transform of the first exceptional divisor in the family."""

    L = exc(D, l)
    for p, M in base.proj(exc(D, a)):
        e1 = M + 2 * a - sum(D)
        if a == b and M == l:
            for q, f in split_blow(p, a - other(L, a), other(L, a) - l):
                yield q.addR(a, e1 + f), M
        else:
            yield p.addR(a, e1), M


def Z_points(D, l, base, a, b):
    """Common resolution of the two pencils for 3iz, blowing up Gamma."""

    L = exc(D, l)
    for p, x, M1, e1, e2, in_line in X_points(D, l, base, a, b):
        if a == b and x == a and not in_line:
            for q, f in split_blow(p, a - other(L, a), e1 - e2):
                M2 = sum(D) - b - x + e2 + f
                assert M2 in exc(D, b)
                yield q, M1, M2
        else:
            M2 = sum(D) - b - x + e2
            assert M2 in exc(D, b)
            yield p, M1, M2


def pairs(D, B, mode):
    for p, l in B.proj(D):
        L = exc(D, l)
        for (a, s), (b, t) in product(curve(D, l), repeat=2):
            if mode == "same" and a != b:
                continue
            if mode == "same":
                n = p.add((s,))
            else:
                n = p.add((s, t), (s,) if a == b and mode == "open" else ())
            yield n.addR(a).addR(b, t if a == b else 0), l, a, b


def table(D, B, put):
    """Pass a compact chart with its boundary and the conic weight to put."""

    s2 = sym(D, 2)
    # I0
    for n, q in B.proj(s2):
        put("0a", n, q)
    for n, l in B.proj(D):
        put("0d", n, l + l)
        for p, m in n.proj(D):
            put("0b", p, l + m)
    # I1
    for n, na in B.proj(tuple(-a for a in D)):
        p = n.addR(-na)
        for s, q in p.proj(exc(s2, -2 * na)):
            put("1a", s, q)
        for s, l in p.proj(exc(D, -na)):
            put("1d", s, l + l)
            for m, r in s.proj(D):
                put("1b", m, l + r)
            for m, r in s.proj(exc(D, -na)):
                put("1c", m, l + r)
    # I2
    for p, l, a, b in pairs(D, B, "all"):
        for s, q in p.proj(minus(s2, p.ev(2))):
            put("2a", s, q)
        for s, m in p.proj(D):
            put("2l", s, l + m)
        for s, m in p.proj(exc(D, a), l):
            for t, n in s.proj(exc(D, b), l):
                put("2b", t, m + n)
    for p, l, a, b in pairs(D, B, "same"):
        for s, m in p.proj(exc(D, a), l):
            put("2d", s, 2 * m)
            for t, n in s.proj(exc(D, a), l):
                put("2c", t, m + n)
    # I3 ordered p1,p2
    for p, l, a, b in pairs(D, B, "open"):
        for n, x, M1, e1, e2, line in X_points(D, l, p, a, b):
            for s, q in n.proj(minus(s2, n.ev(2))):
                put("3a", s, q)
            for s, m in n.proj(exc(D, x)):
                put("3m", s, l + m)
            boundary = ()
            if line:
                boundary += (x - l - e1 - e2,)
            if e2:
                boundary += (e2,)
            for s, m in n.add((), boundary).proj(exc(D, b), l):
                put("3s", s, M1 + m)
        for n, x in line_points(D, l, p, a, b):
            for s, m in n.proj(D):
                put("3l", s, l + m)
            for s, m in n.proj(exc(D, x)):
                put("3n", s, l + m)
            put("3il", n, 2 * l)
        for n, x in line_points(D, l, p, a, b, a):
            put("3ix", n, 2 * l)
        for n, m in E_points(D, l, p, a, b):
            put("3ie", n, m + l)
        for n, m1, m2 in Z_points(D, l, p, a, b):
            put("3iz", n, m1 + m2)


def counts(vals):
    s = vals
    x0 = s["0a"] - (s["0b"] + s["0d"]) / 2
    x1 = s["1a"] - s["1b"] + (s["1c"] - s["1d"]) / 2
    x2 = s["2a"] - s["2l"] - s["2b"] + (s["2c"] - s["2d"]) / 2
    z = s["3iz"] - s["3il"] - 2 * s["3ie"] + 2 * s["3ix"]
    x3 = (s["3a"] - s["3l"] - s["3m"] + s["3n"] - 2 * s["3s"] + z) / 2
    return x0, x1, x2, x3


def compute(S, external=True):
    tot = defaultdict(F)
    for D in combinations(S, 3):
        B = Point(delta(D, minus(S, D)))
        sy3 = sym(D, 3)

        def put(name, p, q):
            roots = minus(sy3, p.ev(3))
            if external:
                roots += tuple(q + h for h in minus(S, D))
            num = minus(p.T, p.L)
            den = prod(p.T)
            assert den
            assert len(roots) == 10 - len(p.R) + 4 * external
            tot[name] += F(
                prod(-u for u in roots) * coeff(len(p.T) - len(roots), num, roots), den
            )

        table(D, B, put)
    return dict(tot)


def sign(s):
    return (-1) ** sum(i > j for k, i in enumerate(s) for j in s[k + 1 :])


def contraction():
    pol = Counter()
    for a, b, c, d in product(list(permutations(range(3))), repeat=4):
        m = sorted(
            [a[0] + b[0] + c[0], a[1] + b[1] + d[0], a[2] + c[1] + d[1], b[2] + c[2] + d[2]]
        )
        pol[tuple(m)] += sign(a) * sign(b) * sign(c) * sign(d)
    return {k: v for k, v in pol.items() if v}


def hankel():
    pol = Counter()
    for p in permutations(range(4)):
        m = sorted(i + j for i, j in enumerate(p))
        pol[tuple(m)] += sign(p)
    return {k: v for k, v in pol.items() if v}


if __name__ == "__main__":
    invariant = hankel()
    assert len(invariant) == 16
    assert {k: 24 * v for k, v in invariant.items()} == contraction()
    print("The degree-four contraction equals 24 times the Hankel determinant.")
    weights = tuple(5**i for i in range(7))
    vals = compute(weights)
    assert vals == compute((0, -1, 3, 8, 20, 46, 109))
    for name, value in sorted(vals.items()):
        assert value.denominator == 1
        print(name, value)
    i0, i1, i2, i3 = counts(vals)
    assert (i0, i1, i2, i3) == (-162162, -5374125, -68905701, -276441210)
    term = 2 * i0 - 2 * i1 + i2 - i3
    assert term == 217959435
    print("Incidence counts:", i0, i1, i2, i3)
    print("B_3 =", term)
    assert counts(compute(weights, external=False)) == (0, 0, 0, 0)
    print("All four incidences vanish after removing the four external conditions.")
