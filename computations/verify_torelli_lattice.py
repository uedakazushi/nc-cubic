"""Independent integral checks of the ambient Euler lattice of a hypersurface.

Use y=O(-1), q=1-y.  Vectors at the start are pushforwards to projective
space, written as polynomials in y.  Compute the dual by power series at
q=0 before applying the Euler characteristic.  The alternative expression
uses only cyclic shifts.  Does not require any third-party library.
"""
from fractions import Fraction
from math import comb, gcd


def det(a):
    m = [list(row) for row in a]
    n, last, sign = len(m), 1, 1
    for i in range(n-1):
        if not m[i][i]:
            for t in range(i+1, n):
                if m[t][i]:
                    m[i], m[t] = m[t], m[i]
                    sign *= -1
                    break
            else:
                return 0
        for t in range(i+1, n):
            for j in range(i+1, n):
                b = m[i][i]*m[t][j]-m[i][j]*m[t][i]
                assert b % last == 0
                m[t][j] = b//last
        last = m[i][i]
    return sign*m[-1][-1]


def standard(i, d):
    """Representative of y^i in Z[y]/(1+y+...+y^(d-1))."""
    j = i % d
    return [int(t == j)-int(j == d-1) for t in range(d-1)]


def shift(f, r):
    d = len(f)+1
    p = list(f)+[0]
    return [p[(j+r) % d]-p[(d-1+r) % d] for j in range(d-1)]


def difference(f):
    return [b-a for a, b in zip(shift(f, -1), f)]


def push(f, k):
    for _ in range(k):
        f = difference(f)
    return [0]+[b-a for a, b in zip([0]+f, f+[0])]


def euler_p(n, a):
    """Euler characteristic of y^a on projective (n-1)-space."""
    if a < n:
        return comb(n-1-a, n-1)
    return (-1)**(n-1)*comb(a-1, n-1)


def to_q(p):
    return [(-1)**i*sum(comb(j, i)*p[j] for j in range(i, len(p)))
            for i in range(len(p))]


def inverse_series(p, h, steps):
    """First terms of p/h in q, with h[0] nonzero."""
    a = []
    for j in range(steps):
        top = p[j] if j < len(p) else 0
        for r in range(1, min(j+1, len(h))):
            top -= h[r]*a[j-r]
        a.append(Fraction(top, h[0]))
    return a


def euler_data(p, n):
    """chi(v,w) = chi_P( (y^d F(y^-1)/(y^d-1)) G(y) )."""
    d = len(p)-1
    denom = to_q([-1]+[0]*(d-1)+[1])
    a = inverse_series(to_q(p[::-1])[1:], denom[1:], n-1)
    b = to_q(p)
    assert b[0] == 0
    return a[::-1], [sum(b[:j+1]) for j in range(1, n)]


def cyclic(n, d, i, j):
    k = n//2
    exp = 2*k+2-n
    return (-1)**(k+1)*sum((-1)**t*comb(exp, t) for t in range(exp+1)
                           if (t-k-1+j-i) % d == 0)


def dot(x, y):
    return sum(i*j for i, j in zip(x, y))


def check_infinite(n, d):
    """Check a nonidentity unipotent over the integral basis of R."""
    h = gcd(n, d)
    assert h > 1 and (n//h) % 2
    vecs = [standard(i, d) for i in range(d-1)]
    gram = [[cyclic(n, d, i, j) for j in range(d-1)] for i in range(d-1)]
    if n % 2:
        # An alternating transvection on the y^N-fixed part
        u = [int(i % h == 0) for i in range(d-1)]
        assert shift(u, n) == u
        def delta(v):
            scale = dot(u, [dot(row, v) for row in gram])
            return [scale*t for t in u]
    else:
        k = n//2
        def delta(v):
            # Embed R into A_{d-1} via q
            a = [i-j for i, j in zip(v+[0], [0]+v)]
            if h < d:
                p = [a[i] if i % h == 0 else 0 for i in range(d)]
                b = [p[(i+k) % d]-p[(i-k) % d] for i in range(d)]
            else:
                u = [1, -1]+[0]*(d-2)
                t = [1, 1]+[0]*(d//2-2)
                w = t+[-i for i in t]
                def skew(z):
                    tz = z[d//2:]+z[:d//2]
                    l, m = dot(u, tz), dot(w, tz)
                    return [l*wi-m*ui for wi, ui in zip(w, u)]
                c = skew(a)
                b = [2*(i+j) for i, j in zip(c, skew(c))]
            assert sum(b) == 0
            return [sum(b[:i+1]) for i in range(d-1)]
    images = []
    for v in vecs:
        w = delta(v)
        assert not any(delta(delta(w)))
        images.append([i+j for i, j in zip(v, w)])
    assert images != vecs
    for i, u in enumerate(images):
        row = [dot(col, u) for col in zip(*gram)]
        assert [dot(row, v) for v in images] == gram[i]


def verify_resolution(n, d):
    """Compute the Euler form on all d translates of the residue field.

    This is a separate test from projective pushforward.  It also applies
    to degrees larger than the number of variables and to binary forms.
    """
    r = n-1-n//2
    expected = [0]*d
    for p in range(n+1):
        expected[p % d] += (-1)**p*comb(n, p)
    x = [cyclic(n, d, 0, j) for j in range(d)]
    for _ in range(r):
        x = [2*x[j]-x[j-1]-x[(j+1) % d] for j in range(d)]
    assert expected == x
    gram = [[expected[(j-i) % d] for j in range(d-1)] for i in range(d-1)]
    assert abs(det(gram)) == d**(n-1)
    # q^r u(v)=delta, from the successive differences of the Hilbert polynomial
    if r:
        x = [1]+[0]*(d-2)
        y = [0]*(d-1)
        for j in range(r):
            v = shift(x, -j)
            for _ in range(r-j-1):
                v = difference(v)
            y = [a+comb(r-1, j)*b for a, b in zip(y, v)]
        assert y == x


def check(n, d):
    k = n//2
    basis = [standard(i, d) for i in range(d-1)]
    paths = [push(f, k) for f in basis]
    # Index of the pushforwards in the space of all integral solutions
    # of the linear orthogonality conditions with rank zero.
    assert abs(det([p[1:d] for p in paths])) == d**k
    for p, f in zip(paths, basis):
        assert sum(p) == 0
        for j in range(n-d):
            assert sum(c*euler_p(n, i+j) for i, c in enumerate(p)) == 0
        # Coefficients of the class on X up to and including the middle.
        denom = to_q([1]+[0]*(d-1)+[-1])
        assert all(a.denominator == 1 for a in
                   inverse_series(to_q(p)[1:], denom[1:], k))
        # Direct left mutation through O, before reduction to the basis.
        c = sum(b*euler_p(n, i-1) for i, b in enumerate(p))
        a = p[1:]+[0]
        a[0] -= c
        a[-1] += c
        assert a == push(shift(f, 1), k)
    pairs = [euler_data(p, n) for p in paths]
    gram = []
    for i, (lhs, _) in enumerate(pairs):
        row = []
        for j, (_, rhs) in enumerate(pairs):
            x = sum(a*b for a, b in zip(lhs, rhs))
            assert x == cyclic(n, d, i, j)
            assert x == (-1)**n*cyclic(n, d, j, i+n)
            row.append(int(x))
        gram.append(row)
    assert abs(det(gram)) == (d if n % 2 == 0 else 1)
    if n % 2 == 0:
        # The class sum_{j=0}^{d-2} (d-1-j)y^j/d has image e_0-(1/d)1.
        vec = list(range(d-1, 0, -1))
        for row in gram:
            assert sum(a*b for a, b in zip(vec, row)) % d == 0
        assert all((u-v) % d == 0 for u, v in zip(vec, shift(vec, 1)))
    return gram


if __name__ == "__main__":
    cases = [(n, d) for n in range(3, 25) for d in range(3, n+1)]
    cases += [(30, 3), (30, 6), (31, 15), (37, 12), (40, 8), (60, 5)]
    for n, d in cases:
        matrix = check(n, d)
        if (n, d) in {(5, 3), (6, 3), (8, 4), (9, 3), (10, 5), (12, 3)}:
            print(f"(d,N)={(d,n)}: {matrix}")
    print(f"verified {len(cases)} pairs by series, mutation and cyclic formula")
    count = 0
    for n in range(2, 45):
        for d in range(3, 25):
            verify_resolution(n, d)
            count += 1
    print(f"verified {count} pairs by the resolution and the determinant")
    kinds = [0, 0, 0]
    for n in range(4, 45):
        for d in range(3, 25):
            h = gcd(n, d)
            if h > 1 and (n//h) % 2:
                check_infinite(n, d)
                kinds[0 if n % 2 else 1 if h < d else 2] += 1
    print("nontrivial unipotent isometries: odd, even proper, even divisible", kinds)
