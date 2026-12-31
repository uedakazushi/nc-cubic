"""Exact marked orthogonal masses and first root correction (cubic-partners).

Uses SymPy and Python rational arithmetic. The input matrix can be indefinite.
The signature difference must equal the requested positive rank modulo 8.
Intended for modest conductors and short p-primary lengths, not a polynomial
time algorithm. The upper and lower bounds apply to g_T * W(T), not to N(T).
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import factorial, isqrt, prod

from sympy import Matrix, bernoulli, diag, factorint, kronecker_symbol

P = Matrix([[2, -1], [-1, 2]])


def check_gram(G):
    """Exact inertia by rational congruences; return signature difference."""
    assert G.is_symmetric() and all(x.is_Integer for x in G)
    assert all(int(x) % 2 == 0 for x in G.diagonal())
    s = 0
    while G.rows:
        for i in range(G.rows):
            if G[i, i]:
                break
        else:
            i, j = next((i, j) for i in range(G.rows)
                        for j in range(i) if G[i, j])
            G = G.copy()
            G[i, :] += G[j, :]
            G[:, i] += G[:, j]
        s += 1 if G[i, i] > 0 else -1
        rest = [j for j in range(G.rows) if j != i]
        v = G.extract(rest, [i])
        G = G.extract(rest, rest) - v*v.T / G[i, i]
    return s


def residue(G, p):
    """(bilinear rank, split sign in even dimension, nonzero radical norm)."""
    # Keep the diagonal mod 4 at 2. For odd p, units are split off first.
    A = [[int(x) % (4 if p == 2 else p) for x in row] for row in G.tolist()]
    n = len(A)
    det, sign = 1, 1
    while A:
        m = len(A)
        if p != 2 and any(A[i][i] for i in range(m)):
            i = next(i for i in range(m) if A[i][i])
            idx = [j for j in range(m) if j != i]
            det = det * A[i][i] % p
            inv = pow(A[i][i], -1, p)
            A = [[(A[j][k]-A[i][j]*A[i][k]*inv) % p for k in idx] for j in idx]
            continue
        ij = next(((i, j) for i in range(m) for j in range(i) if A[i][j] % p), None)
        if ij is None:
            break
        i, j = ij
        idx = [u for u in range(m) if u not in ij]
        if p != 2:
            det = -det * A[i][j]**2 % p
            inv = pow(A[i][j], -1, p)
            A = [[(A[u][v] - inv*(A[i][u]*A[j][v]+A[j][u]*A[i][v])) % p
                  for v in idx] for u in idx]
            continue
        if A[i][i] == A[j][j] == 2:
            sign *= -1
        # e_u -> e_u + (e_u,e_j)e_i + (e_u,e_i)e_j.
        for u in idx:
            b, c = A[u][j] % 2, A[u][i] % 2
            for v in range(m):
                A[u][v] = (A[u][v] + b*A[i][v] + c*A[j][v]) % 4
            for v in range(m):
                A[v][u] = (A[v][u] + b*A[v][i] + c*A[v][j]) % 4
        A = [[A[u][v] for v in idx] for u in idx]
    a = n-len(A)
    if p != 2 and a % 2 == 0:
        sign = int(kronecker_symbol((-1)**(a//2)*det, p))
    return a, sign, p == 2 and any(A[i][i] for i in range(len(A)))


def beta(p, a, sign, radical):
    if radical:
        assert p == 2 and a % 2 == 0
        return 2*prod(1-F(1, p**(2*i)) for i in range(1, a//2+1))
    if not a:
        return F(1)
    ans = 2*prod(1-F(1, p**(2*i)) for i in range(1, (a-1)//2+1))
    return ans if a % 2 else ans*(1-F(sign, p**(a//2)))


@lru_cache(None)
def primitive(m, D):
    delta = (-1)**m*prod(p for p, e in factorint(D).items() if e % 2)
    return int(delta if delta % 4 == 1 else 4*delta)


@lru_cache(None)
def bernoulli_number(m, delta):
    f = abs(delta)
    return F(f**(m-1))*sum(
        int(kronecker_symbol(delta, a))*F(bernoulli(m, F(a, f)))
        for a in range(1, f+1))


@lru_cache(None)
def global_mass(k, D):
    """Archimedean and unmodified Euler factors, via the functional equation."""
    m = k//2
    ans = F(1, 2**(k-1))
    for j in range(1, k+1):
        h = (j-1)//2
        ans *= F(factorial(2*h), 4**h * factorial(h)) if j % 2 else factorial(h)
    for i in range(1, (k-1)//2+1):
        ans *= F(2**(2*i-1), factorial(2*i))*abs(F(bernoulli(2*i)))
    if k % 2:
        return ans*D**m
    delta = primitive(m, D)
    assert D % abs(delta) == 0
    t = isqrt(D//abs(delta))
    assert t*t*abs(delta) == D
    ans *= t**(2*m-1)*F(2**(m-1), factorial(m))*abs(bernoulli_number(m, delta))
    return ans


def marked_mass(G, k):
    """Return M_k(q_G) for s_+(G)-s_-(G) congruent to k modulo 8.

    Stabilization by U and E8 does not change the nonsingular finite-field
    sign in even bilinear rank. If a=0 the remaining sign condition is
    Nikulin's determinant condition; at 2 it is absent for odd radical.
    """
    assert k >= 1
    D = abs(int(G.det()))
    assert D
    if k == 1 and D % 2:
        return F(0)
    factors = F(1)
    for p in factorint(2*D):
        p = int(p)
        r, sign, rad = residue(G, p)
        a = r + k - G.rows
        if a < 0 or a == 0 and not rad and sign == -1:
            return F(0)
        if k == 1:
            continue
        factors *= F(2)/beta(p, a, sign, rad)
        factors *= prod(1-F(1, p**(2*i)) for i in range(1, (k-1)//2+1))
        if k % 2 == 0:
            factors *= 1-F(int(kronecker_symbol(primitive(k//2, D), p)), p**(k//2))
    if k == 1:
        # O(q_<D>) consists of the roots of 1 modulo 2D, reduced modulo D.
        return F(2**len(factorint(D//2)), 2)
    return global_mass(k, D)*factors


def nullspace(G, p):
    """All representatives of A_G[p], written as x/p."""
    m = G.rows
    A = [[int(x) % p for x in row] for row in G.tolist()]
    pivots = []
    for c in range(m):
        i = len(pivots)
        j = next((j for j in range(i, m) if A[j][c]), None)
        if j is None:
            continue
        A[j], A[i] = A[i], A[j]
        A[i] = [x * pow(A[i][c], -1, p) % p for x in A[i]]
        for j in range(m):
            if j != i:
                A[j] = [(x-A[j][c]*y) % p for x, y in zip(A[j], A[i])]
        pivots.append(c)
    free = [c for c in range(m) if c not in pivots]
    for vals in product(range(p), repeat=len(free)):
        v = [0]*m
        for c, x in zip(free, vals):
            v[c] = x
        for i, c in enumerate(pivots):
            v[c] = -sum(A[i][j]*v[j] for j in free) % p
        yield v


def extend(G, v, p, index):
    """Adjoin v/p, replacing a basis vector with coefficient 1 in v."""
    assert v[index] == 1
    V = Matrix.eye(G.rows)
    V[:, index] = Matrix(v)/p
    H = V.T * G * V
    assert all(x.is_Integer for x in H) and all(x % 2 == 0 for x in H.diagonal())
    return H


def shells(T):
    """One Q_H per actual graph H, including H=0 first."""
    Q = diag(P, T)
    yield Q
    for v in nullspace(T, 3):
        x = Matrix(v)
        if (x.T*T*x)[0] % 18 == 12:
            yield extend(Q, [1, -1]+v, 3, 0)


def root_contribution(Q, k, long_root=False):
    """For a long root Q=P+T is required; the two signs give equal masses."""
    u = 6 if long_root else 2
    G = diag(Q, -u)
    if long_root:
        G = extend(G, [1, -1] + [0]*(Q.rows-2) + [1], 3, 0)
    ans = marked_mass(G, k-1)
    for v in nullspace(Q, 2):
        x = Matrix(v)
        if (x.T*Q*x)[0] % 8 == u:
            # After the index 3 extension use 3*new+e2-v_last=e1.
            w = v+[1]
            if long_root:
                assert w[:2] == [0, 0]
            ans += marked_mass(extend(G, w, 2, G.rows-1), k-1)
    return ans if long_root else ans/2


def weighted_bounds(T):
    """Return lower bound, upper bound and root contributions (per sign pair)."""
    k = 22-T.rows
    assert k >= 2 and check_gram(T) == 4-T.rows
    main, short, long_ = F(0), F(0), F(0)
    for i, Q in enumerate(shells(T)):
        if not (mass := marked_mass(Q, k)):
            continue
        main += mass
        short += root_contribution(Q, k)
        if i == 0:
            long_ = root_contribution(Q, k, long_root=True)
    return max(F(0), main-short-long_), main, short, long_
