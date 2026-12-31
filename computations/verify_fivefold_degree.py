"""Exact localization for the seven-variable polar degree.

All weights have a common formal factor z. Two auxiliary parameters
separate coincident weights, first on P(2,3), then at the zero matrix.
Only the constant coefficients of the resulting Laurent series are used.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from typing import NamedTuple
from argparse import ArgumentParser


class Weight(NamedTuple):
    """a + b*eps + c*eps*delta. Take delta to zero first."""
    a: int
    b: int = 0
    c: int = 0

    def __neg__(self):
        return Weight(-self.a, -self.b, -self.c)

    def __add__(self, other):
        if isinstance(other, int):
            return Weight(self.a + other, self.b, self.c)
        return Weight(self.a + other.a, self.b + other.b, self.c + other.c)

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, n):
        return Weight(n*self.a, n*self.b, n*self.c)

    __rmul__ = __mul__

    def __floordiv__(self, n):
        assert all(i % n == 0 for i in self)
        return Weight(*(i//n for i in self))


EPS = Weight(0, 72, 0)
DELTA = Weight(0, 0, 72)


class Term(NamedTuple):
    """scale * prod(u*z)/prod(v*z) * prod(1+a*z)/prod(1-b*z)."""
    scale: int = 1
    u: tuple = ()
    v: tuple = ()
    a: tuple = ()
    b: tuple = ()

    def __mul__(self, other):
        if not isinstance(other, Term):
            return Term(self.scale * other, self.u, self.v, self.a, self.b)
        return Term(self.scale * other.scale, self.u + other.u, self.v + other.v,
                    self.a + other.a, self.b + other.b)

    __rmul__ = __mul__

    def __neg__(self):
        return self * (-1)


def raw(u):
    return Term(u=(u,))


def inv(u):
    return Term(v=(u,))


def L(h):
    return Term(b=(h,))


def A(*w):
    return Term(v=w, a=w)


def D(h, *w):
    """Independent linear equations with weights w, initial line h."""
    target = tuple(h + u for u in w)
    return Term((-1)**len(w), u=target, b=target)


def squares(h, *w):
    target = tuple(h + 2*u for u in w)
    return Term((-1)**len(w), a=target, b=target)


def boundary(h, u):
    return -raw(u) * L(h+u)


def minus(seq, *remove):
    t = list(seq)
    for u in remove:
        t.remove(u)
    return tuple(t)


def shift(seq, v):
    return tuple(u-v for u in seq)


def pure_z_zero(h, x, u, Y):
    """Correction for Y^2 (x,u,Y), blowing up the Y variables."""
    yield -L(h) * A(x, u) * squares(h, *Y)
    for i in Y:
        g = h + 2*i
        yield L(g) * L(g+i) * D(g, x, u) * A(*shift(minus(Y, i), i))


def quad(h, B, H, Dv, s=None):
    """Delta for 3 H^2 + B D, with s D added if s is specified.

    s is the weight of a boundary monomial. Normalized by multiplying
    by all boundary normal weights, so s=0 means the monomial 1.
    Blow up only H,D with weights 1,2.
    """
    yield -L(h) * A(*B) * squares(h, *H) * D(h, *Dv)
    if s == 0:
        return
    for j, d in enumerate(Dv):
        v = d//2
        g = h + d
        other = Dv[:j] + Dv[j+1:]
        y = H[:j] + H[j+1:]
        term = -inv(d) * L(g) * A(H[j]-v, *shift(other, d)) * D(g, *B)
        if s is not None:
            term *= boundary(g, s)
        yield term * squares(g, *shift(y, v))


def regular(h, weights, lam, s):
    """Rank two, pivot excluded. First c, then d_0, are eliminated."""
    B = shift(weights, 2*lam)
    Dv = shift(weights, -2*lam)
    linear = D(h, 2*lam, *shift(weights, -lam))
    # sd_0 is one independent variable times the boundary monomial.
    t = D(h+s, 3*lam)
    for term in quad(h, B, weights, Dv, s):
        yield linear * t * term
    if s != 0:
        for term in quad(h, B, weights, Dv):
            for a in (A(3*lam), -t):
                yield linear * a * boundary(h, s) * term


def nilpotent(h, weights, lam, s):
    """Rank one, pivot excluded. Weights are those of H on J'."""
    Av = shift(weights, lam)
    Cv = shift(weights, -lam)
    p, r = 2*lam, 3*lam
    linear = D(h, 4*lam, *shift(weights, -2*lam))
    # Subtract the Q-only system, which transforms by the same weight 4.
    for q in quad(h, Av, weights, Cv):
        yield linear * A(p, r) * q
    # On the exceptional divisor H-axes have Q nonzero. The C-axes
    # have G nonzero. At an A-axis both Q and G vanish.
    for j, w in enumerate(weights):
        other = weights[:j] + weights[j+1:]
        for side in (1, 3):
            v = (w-lam if side == 1 else w+lam)//side
            g, t = h + 4*v, s + 2*v
            cc = shift(Cv if side == 1 else Av, (4-side)*v)
            factors = linear * inv(side*v) * A(*shift(other, w)) * A(w-2*v)
            base = -L(g) * D(g, *cc) * squares(g, *shift(other, 2*v))
            pp, rr = p-2*v, r-3*v
            if side == 3:
                # Delta(Q,t)-Delta(Q)
                yield -factors * base * A(pp, rr)
                yield factors * base * A(pp, rr) * boundary(g, t)
            else:
                # After eliminating C the residual system is Y^2, t r', t P^2.
                prefix = factors * D(g, *cc) * squares(g, *shift(other, 2*v)) * L(g+t)
                yield prefix * A(pp, rr)
                yield -prefix * D(g+t, rr) * squares(g+t, pp)
    # On the weighted projective line first add the difference for (Q,t).
    # The artificial separation affects only the normal weight v and
    # the tangent to the line. Apply this to the common, globally defined
    # system first. The missing correction is supported at a single point.
    for v, mult, tangent in ((lam, 2, 3*DELTA), (lam+DELTA, 3, -2*DELTA)):
        g, t = h + 4*v, s + 2*v
        pref = linear * inv(mult*v) * A(tangent)
        for q in quad(g, shift(Av, v), shift(weights, 2*v), shift(Cv, 3*v)):
            yield -pref * q
            yield pref * q * boundary(g, t)
    # r^2=8p^3. The extra linear equation t r' has r' of weight zero.
    v = lam
    g, t = h + 4*v, s + 2*v
    y = shift(weights, 2*v)
    pref = linear * inv(v) * D(g+t, 0)
    for q in quad(g, y, y, y, t):
        yield pref * q
    for q in quad(g, y, y, y):
        yield -pref * boundary(g, t) * q


def origin(h, weights):
    """Delta at zero for the two polarized invariants of a trace-free matrix."""
    if not weights:
        yield -L(h)
        return
    lam = EPS
    yield -L(h) * squares(h, *(w+i*lam for w in weights for i in range(-2, 3)))
    for i in weights:
        rest = minus(weights, i)
        # The other two families of axes give the same constant term
        # by the substitution eps -> -eps.
        v = i-lam
        w = shift(rest, v)
        free = A(-lam, lam, *shift(w, lam))
        for term in regular(h+2*v, w, lam, v):
            yield 2 * inv(v) * free * term
        v = i-2*lam
        w = shift(rest, v)
        free = A(lam, *shift(w, 2*lam))
        for term in nilpotent(h+2*v, w, lam, v):
            yield 2 * inv(v) * free * term


def fixed_bases(K, a, c, C_axis):
    """(line weight, type, first axis, second axis, sheet factor).

    'zero' means Z itself vanishes, 'origin' means the trace-free matrix
    vanishes. Factors are for the last weighted projectivization only.
    """
    if C_axis:
        if c == a:
            yield 3*a, 'origin', a, a, Fraction(1, 2)
            for i in minus(K, a):
                yield a + 2*i, 'zero', a, i, Fraction(2, 3)
        else:
            yield 3*a, 'rank1', a, c, 1
            yield 3*c, 'rank1', c, a, 1
    else:
        b = (a+c)//2
        yield 3*a, 'rank2', a, b, 1
        yield 3*b, 'rank1', b, a, Fraction(1, 2)
        for i in minus(K, b):
            yield c + 2*i, 'zero', b, i, Fraction(1, 3)


def correction(K, tangent, h, kind, e, i):
    """Add W and evaluate the full determinant ideal, ignoring free coordinates."""
    if kind == 'zero':
        eqs = tuple(sum(t)-h for t in combinations_with_replacement(K, 3)
                    if sum(j in (e, i) for j in t) >= 2)
        assert len(eqs) == 3*len(K)-2
        free = minus(tangent, *eqs, *shift(K, h//3))
        prefix = A(*free) * D(h, *eqs)
        for term in pure_z_zero(h, e-h//3, i-h//3, shift(minus(K, e, i), h//3)):
            yield prefix * term
        return

    assert h == 3*e
    prefix = D(h, *shift(K, e))
    remaining = minus(tangent, *shift(K, e))
    if kind == 'origin':
        w = shift(minus(K, e), e)
        prefix *= A(*minus(remaining, *(w*5)))
        for term in origin(h, w):
            yield prefix * term
    elif kind == 'rank1':
        lam = (i-e)//2
        w = shift(minus(K, e, i), e)
        essential = ((4*lam, 2*lam, 3*lam) + shift(w, -2*lam) +
                     w + shift(w, lam) + shift(w, -lam))
        free = minus(remaining, *essential)
        prefix *= A(*free)
        for term in nilpotent(h, w, lam, 0):
            yield prefix * term
    else:
        assert kind == 'rank2'
        lam = i-e
        w = shift(minus(K, e, i), e)
        essential = ((2*lam, 3*lam) + shift(w, -lam) + shift(w, -2*lam) + w)
        free = minus(remaining, *essential)
        yield -prefix * A(*free) * L(h) * D(h, 2*lam, 3*lam, *shift(w, -lam),
                                             *shift(w, -2*lam)) * squares(h, *w)


def over_plane(S, K):
    """Yield (name, term) over one coordinate k-plane K."""
    outside = minus(S, *K)
    flag = A(*(j-i for i in K for j in outside))
    for a in K:
        for C_axis in (True, False):
            for index in (K if C_axis else minus(K, a)):
                c = index if C_axis else 2*index-a
                mu = a+c
                head = shift(minus(K, a), a) + shift(minus(K, a), mu//2) + shift(K, c)
                head = minus(head, 0)
                uv = minus(tuple(2*j + r for r in (c, a) for j in K), 2*a+c, 2*c+a)
                z = tuple(3*j for j in K)

                # qK=0, qT nonzero. The first product is absorbed in
                # the W coordinates of the correction.
                prefactor = flag * (Fraction(1, 2) if C_axis else 1)
                nonzero = -D(mu, *outside)
                bulk = prefactor * A(*head) * D(mu, *K) * Fraction(1, 6)
                cubic = Term((-2)**len(K), a=tuple(y//2 for y in z), b=z)
                second = -bulk * Term(a=uv,b=uv) * cubic
                for term in (bulk, second):
                    yield 'bulk', term
                    yield 'bulk', term * nonzero
                for h, kind, e, i, scale in fixed_bases(K, a, c, C_axis):
                    tangent = head + minus(tuple((u-h)//2 for u in uv) +
                                           shift(K, h//3), 0) + shift(K, h-mu)
                    assert len(tangent) == 7*len(K)-6
                    for term in correction(K, tangent, h, kind, e, i):
                        piece = prefactor * term * scale
                        yield kind, piece
                        yield kind, piece * nonzero


def split(w):
    return (w, 0, 0) if isinstance(w, int) else w


def coefficient(t, degree=0):
    """[z^degree eps^0 delta^0], using only integer arithmetic and fractions."""
    n = degree + len(t.v) - len(t.u)
    if n < 0 or not t.scale:
        return 0
    # After extracting z, eps, delta from bare weights, evaluate the
    # remaining products by ascending (division) or descending (product)
    # recurrences. The regular factors in the z-series have integer jets.
    mx = my = 0
    factors = []
    num = den = 1
    for data, sign in ((t.v, 1), (t.u, -1)):
        for w in data:
            a,b,c = split(w)
            if not a:
                mx += sign
                if b:
                    a,b,c = b,0,c
                    if c:
                        factors.append((sign, a, ((0,1,c),)))
                        c = 0
                else:
                    my += sign
                    a,c = c,0
            if not a:
                assert sign == -1, ('nongeneric weights', t)
                return 0
            if sign == -1:
                num *= a
            else:
                den *= a
            if b or c:
                factors.append((sign, a, ((1,0,b), (1,1,c))))
    if mx < 0 or my < 0:
        return 0
    if mx == my == 0:
        p = [1] + [0]*n
        for u in t.a:
            a = split(u)[0]
            for j in range(n, 0, -1):
                p[j] += p[j-1]*a
        for u in t.b:
            a = split(u)[0]
            for j in range(1, n+1):
                p[j] += p[j-1]*a
        return Fraction(p[n]*num, den) * t.scale
    # Multiply and divide by 1 + (a+b eps+c eps delta) z. For division
    # by 1 - (...)z the same update is run with increasing indices.
    size = (mx+1)*(my+1)
    stride = my+1
    v = [[0]*(n+1) for _ in range(size)]
    v[0][0] = 1
    for data, div in ((t.a, False), (t.b, True)):
        order = range(size) if div else range(size-1,-1,-1)
        zorder = range(1,n+1) if div else range(n,0,-1)
        for u in data:
            a,b,c = split(u)
            for ij in order:
                p = v[ij]
                if a and not div:
                    for j in zorder:
                        p[j] += a*p[j-1]
                if b and ij >= stride:
                    q = v[ij-stride]
                    for j in zorder:
                        p[j] += b*q[j-1]
                if c and ij >= stride and ij%stride:
                    q = v[ij-stride-1]
                    for j in zorder:
                        p[j] += c*q[j-1]
                if a and div:
                    for j in zorder:
                        p[j] += a*p[j-1]
    p = [row[n] for row in v]
    for sign,a,steps in factors:
        order = range(size) if sign == 1 else range(size-1,-1,-1)
        for ij in order:
            for dx,dy,b in steps:
                if b and ij >= dx*stride and ij%stride>=dy:
                    p[ij] += Fraction(-sign*b,a)*p[ij-dx*stride-dy]
    return p[-1] * Fraction(num, den) * t.scale


# Table in Section 17. All three columns are multiplied by 4.
EXPECTED = {
    1: (-405, 405, 0),
    2: (2978406, -3018987, -40581),
    3: (-1109514796, -219388248, -1328903044),
    4: (-15800505262, 2181533700, -13618971562),
    5: (-4926841943, -1800829797, -6727671740),
    6: (-322379024, 907047, -321471977),
}
WEIGHTS = (tuple(11**i for i in range(7)), (5, 21, -37, 117, -631, 2871, 9257))


def check_cusp():
    """Normalize the affine cusp r^2=8p^3 instead of blowing it up."""
    for lam in (2, EPS):
        for s in (0, 3-2*lam):
            h = 5
            pieces = list(nilpotent(h, (), lam, s))
            direct = [D(h, 4*lam)*t for t in (
                L(h+s+6*lam)*A(2*lam, 3*lam),
                -L(h+s+6*lam)*A(lam),
                -L(h)*A(2*lam, 3*lam))]
            for m in (Term(), A(11, 13-lam), inv(lam), inv(lam)*inv(lam)):
                for d in range(-2, 5):
                    assert sum(coefficient(t*m, d) for t in pieces) == sum(
                        coefficient(t*m, d) for t in direct)


def evaluate(S, ks=range(1, 7), degree=0, verbose=True):
    result = {}
    assert len(set(S)) == len(S) == 7
    S = tuple(144*i for i in S)
    for k in ks:
        sums = Counter()
        terms = 0
        for K in combinations(S, k):
            for name, t in over_plane(S, K):
                sums[name] += coefficient(t, degree)
                terms += 1
        result[k] = sum(sums.values())
        row = (4*sums["bulk"], 4*(result[k]-sums["bulk"]), 4*result[k])
        if verbose:
            print(k, terms, *row, flush=True)
        if degree == 0:
            assert row == EXPECTED[k], (k, row)
        if degree < 0:
            assert row == (0, 0, 0), (k, degree, row)
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--k", nargs="+", type=int, choices=range(1, 7),
                        default=list(range(1, 7)))
    parser.add_argument("--degree", type=int, default=0)
    parser.add_argument("--weights", nargs=7, type=int,
                        help="seven distinct generic integer weights")
    opt = parser.parse_args()
    check_cusp()
    print("cusp normalization passed")
    for weights in ([opt.weights] if opt.weights else WEIGHTS):
        print("weights", *weights)
        print("k terms 4*bulk 4*correction 4*total")
        vals = evaluate(weights, opt.k, opt.degree)
        if len(vals) == 6 and opt.degree == 0:
            degree = sum((-1)**(k+1)*v for k, v in vals.items())/6
            assert degree == 245162889
            print("d7 =", degree)
