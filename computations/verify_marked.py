"""Integral rank and finite-field certificates for marked-complete-intersections.tex.

Run with NumPy, without -O. All linear algebra uses integers modulo 1009.
Variables, slots of a plane, and monomials use the order specified in the paper.
"""

from functools import lru_cache
from itertools import combinations_with_replacement
from math import comb, gcd

import numpy as np

PRIME = 1009


def mon(n, d):
    return list(combinations_with_replacement(range(n), d))


def echelon(rows, reduced=False):
    """Pivot columns and nonzero rows, possibly in reduced form."""
    A = np.array(rows, dtype=np.int64) % PRIME
    pivots = []
    for j in range(A.shape[1]):
        i = len(pivots)
        z = np.flatnonzero(A[i:, j])
        if not len(z):
            continue
        u = i + int(z[0])
        A[[i, u]] = A[[u, i]]
        A[i, j:] = A[i, j:] * pow(int(A[i, j]), -1, PRIME) % PRIME
        ids = np.flatnonzero(A[:, j])
        ids = ids[ids != i] if reduced else ids[ids > i]
        A[ids, j:] = (A[ids, j:] - A[ids, j, None] * A[i, j:]) % PRIME
        pivots.append(j)
    return pivots, A[: len(pivots)]


def kernel(rows):
    pivots, A = echelon(rows, True)
    assert len(pivots) == len(rows)
    free = sorted(set(range(A.shape[1])) - set(pivots))
    Z = np.zeros((len(free), A.shape[1]), dtype=np.int64)
    Z[:, free] = np.identity(len(free), dtype=np.int64)
    Z[:, pivots] = -A[:, free].T % PRIME
    assert not (Z @ np.asarray(rows).T % PRIME).any()
    return Z


def plane_list(n, k, r):
    seed = 17
    out = []
    for i in range(r):
        plane = np.zeros((n, k), dtype=np.int64)
        plane[:k] = np.eye(k, dtype=np.int64)
        for j in range(k, n):
            for h in range(k):
                seed = 48271 * seed % 2147483647
                plane[j, h] = seed % PRIME
        assert all(len(echelon(np.hstack([plane, other]))[0]) == 2 * k for other in out)
        out.append(plane)
    return out


def restrict(plane, d):
    n, k = plane.shape
    pos = {m: i for i, m in enumerate(mon(k, d))}
    source = mon(n, d)
    rows = np.zeros((len(pos), len(source)), dtype=np.int64)
    for j, w in enumerate(source):
        f = {(): 1}
        for i in w:
            g = {}
            for h in range(k):
                if plane[i, h]:
                    for t, b in f.items():
                        m = tuple(sorted(t + (h,)))
                        g[m] = (g.get(m, 0) + b * int(plane[i, h])) % PRIME
            f = g
        for m, b in f.items():
            rows[pos[m], j] = b
    return rows


def multiples(gens, n, d, m):
    source = mon(n, d)
    aux = mon(n, m - d)
    pos = {t: i for i, t in enumerate(mon(n, m))}
    rows = np.zeros((len(gens) * len(aux), len(pos)), dtype=np.int64)
    for j, t in enumerate(aux):
        cols = [pos[tuple(sorted(w + t))] for w in source]
        rows[j * len(gens) : (j + 1) * len(gens), cols] = gens
    return rows


def seed_matrix(n, q, seed):
    a = np.zeros((n, q), dtype=np.int64)
    for i in range(n):
        for j in range(q):
            seed = 48271 * seed % 2147483647
            a[i, j] = seed % PRIME
    return a


TYPES = [
    (2, (5,), 20),
    (2, (2, 4), 6),
    (2, (3, 3), 13),
    (2, (2, 2, 3), 8),
    (2, (2, 2, 2, 2), 10),
    (3, (2, 2, 2), 7),
    (4, (3,), 8),
]


def incidence(k, ds, t, seed=345):
    n = 2 * k + len(ds)
    planes = plane_list(n, k, t)
    system = {d: kernel(np.vstack([restrict(X, d) for X in planes])) for d in set(ds)}
    F = [
        seed_matrix(1, len(system[d]), seed + j) @ system[d] % PRIME
        for j, d in enumerate(ds)
    ]
    R = []
    for V in planes:
        J = []
        for d, f in zip(ds, F):
            # differentiate at V with respect to each of the graph coordinates
            m0 = mon(n, d - 1)
            idx = {a: i for i, a in enumerate(m0)}
            D = np.zeros((n - k, len(m0)), dtype=np.int64)
            for a, coef in zip(mon(n, d), f[0]):
                for i in range(k, n):
                    if i in a:
                        u = list(a)
                        u.remove(i)
                        D[i - k, idx[tuple(u)]] += coef * a.count(i)
            D = D @ restrict(V, d - 1).T % PRIME
            MK = mon(k, d)
            pos = {w: i for i, w in enumerate(MK)}
            A = np.zeros((len(MK), n - k, k), dtype=np.int64)
            for j, w in enumerate(mon(k, d - 1)):
                for l in range(k):
                    A[pos[tuple(sorted(w + (l,)))], :, l] += D[:, j]
            J.append(A.reshape(len(MK), -1))
        R.append(len(echelon(np.vstack(J))[0]))
    print("incidence", k, ds, len(R), "plane derivatives", set(R))
    assert all(a == k * (n - k) for a in R)


def cut_points(k, s, d, r, h, m):
    """Restrict to a section meeting each of the given planes in a point."""
    n = 2 * k + s
    planes = plane_list(n, k, r)
    Z = kernel(np.vstack([restrict(X, d) for X in planes]))
    gens = Z[:, [j for j, t in enumerate(mon(n, d)) if t[0] >= k - 1]]
    point_rows = [restrict(X[k - 1 :, k - 1 :], h)[0] for X in planes]
    assert len(echelon(point_rows)[0]) == r and m >= h + 1
    M = multiples(gens, n - k + 1, d, m)
    rank = len(echelon(M)[0])
    assert M.shape[1] - rank == r
    print("cut", k, s, d, r, "h,m", h, m, "matrix", M.shape, "rank", rank)


def mm(A, B):
    """Exact integer dot products. Inner size <= 1365 and entries are < 1009."""
    assert A.shape[1] == B.shape[0] <= 1365
    return np.einsum("ik,jk->ij", A, np.ascontiguousarray(B.T)) % PRIME


def solve(A, B):
    """Block Gaussian elimination with nonsingular diagonal blocks."""
    n = len(A)
    if n <= 32:
        piv, R = echelon(np.hstack([A, B]), True)
        assert piv == list(range(n)), ("small block", n)
        return R[:, n:]
    s = n // 2
    U = solve(A[:s, :s], np.hstack((A[:s, s:], B[:s])))
    C = U[:, : n - s]
    D = U[:, n - s :]
    S = (np.hstack((A[s:, s:], B[s:])) - mm(A[s:, :s], U)) % PRIME
    Y = solve(S[:, : n - s], S[:, n - s :])
    return np.vstack(((D - mm(C, Y)) % PRIME, Y))


def solve_checked(A, B):
    ans = solve(A, B)
    assert not (
        (np.einsum("ik,jk->ij", A, np.ascontiguousarray(ans.T)) - B) % PRIME
    ).any()
    return ans


def forms(k, s, d, r, seed):
    n = 2 * k + s
    t = r if (k, s, d) not in [(2, 2, 2), (2, 3, 2)] else 0
    U = plane_list(n, k, r)
    Z = kernel(np.vstack([restrict(X, d) for X in U]))
    q = len(Z)
    assert q == k + (s if t else s - 1)
    Y = seed_matrix(n, q + 1, seed)
    assert len(echelon(Y)[0]) == q + 1
    for W in U:
        assert len(echelon(np.hstack((Y, W)))[0]) == n
    return mm(Z, restrict(Y, d).T), t


@lru_cache(None)
def standard(q, d):
    """Basis and multiplication indices for equations on a projective q-plane."""
    basis = []
    blocks = []
    terms = [tuple(i - 1 for i in u if i) for u in mon(q + 1, d)]
    for m in range(q * (d - 1) + 2):
        target = {}
        pairs = []
        for a in mon(q, m):
            for i in range(q):
                if a.count(i) >= d:
                    target[a] = len(target)
                    w = list(a)
                    for _ in range(d):
                        w.remove(i)
                    pairs.append((i, tuple(w)))
                    break
            else:
                basis.append(a)
        if target:
            Aindices = []
            Rindices = []
            for j, (i, t) in enumerate(pairs):
                for h, u in enumerate(terms):
                    v = tuple(sorted(t + u))
                    if v in target:
                        Aindices.append((j, target[v], i, h))
                    else:
                        Rindices.append((j, v, i, h))
            blocks.append((list(target), np.array(Aindices).T.copy(), Rindices))
    assert len(basis) == d**q
    return basis, blocks


def reduction(F, d):
    """Normal forms through degree q(d-1)+1, then multiplication matrices."""
    q = len(F)
    N = d**q
    basis, blocks = standard(q, d)
    nf = dict(zip(basis, np.eye(N, dtype=np.int64)))
    for target, idx, ri in blocks:
        n = len(target)
        A = np.zeros((n, n), dtype=np.int64)
        a, b, i, h = idx
        A[a, b] = F[i, h]
        R = np.zeros((n, N), dtype=np.int64)
        for j, v, i, h in ri:
            R[j] -= F[i, h] * nf[v]
        R %= PRIME
        ans = solve_checked(A, R)
        nf.update(zip(target, ans))
    return [np.stack([nf[tuple(sorted(a + (j,)))] for a in basis]) for j in range(q)]


def characteristic(M):
    """Find the monic relation and check that 1 is a cyclic vector."""
    n = len(M)
    V = np.zeros((n + 1, n), dtype=np.int64)
    V[0, 0] = 1
    for i in range(n):
        V[i + 1] = V[i] @ M % PRIME
    C = solve_checked(V[:-1].T, (-V[-1:, :].T) % PRIME)
    return np.append(C, 1)


def trimmed(v):
    w = np.flatnonzero(v)
    return v[: w[-1] + 1] if len(w) else v[:0]


def rem(f, g):
    f = f.copy()
    u = pow(int(g[-1]), -1, PRIME)
    for j in range(len(f), len(g) - 1, -1):
        a = f[j - 1] * u % PRIME
        f[j - len(g) : j] -= a * g
    return trimmed(f[: len(g) - 1] % PRIME)


def gcd_deg(f, g):
    while len(g):
        f, g = g, rem(f, g)
    return len(f) - 1


def factor_degrees(f):
    """Use the degrees of gcd(f, x^(p^j)-x) to count cycles of each length."""
    n = len(f) - 1
    assert gcd_deg(f, np.arange(1, n + 1) * f[1:] % PRIME) == 0
    power = np.zeros((2 * n - 1, n), dtype=np.int64)
    power[:n] = np.eye(n, dtype=np.int64)
    for j in range(n, len(power)):
        power[j] = (np.roll(power[j - 1], 1) - power[j - 1, -1] * f[:n]) % PRIME
        power[j, 0] = (power[j, 0] - power[j - 1, -1]) % PRIME

    def mult(a, b):
        return (np.convolve(a, b) % PRIME) @ power % PRIME

    x = power[1]
    a = x.copy()
    b = power[0]
    e = PRIME
    while e:
        if e % 2:
            b = mult(a, b)
        a = mult(a, a)
        e //= 2
    F = np.empty((n, n), dtype=np.int64)
    F[0] = power[0]
    for i in range(1, n):
        F[i] = mult(F[i - 1], b)
    degrees = []
    y = x.copy()
    for i in range(1, n + 1):
        y = y @ F % PRIME
        z = gcd_deg(f, trimmed((y - x) % PRIME)) - sum(j for j in degrees if i % j == 0)
        assert z >= 0 and z % i == 0
        degrees.extend([i] * (z // i))
        if sum(degrees) == n:
            return degrees
    raise AssertionError


# Each row contains k, s, minimum degree, number of marked planes,
# and (seed, cycle lengths outside the marked planes) for two cuts.
RESIDUAL = [
    (2, 2, 2, 6, ((102, [1, 1, 2, 4]), (103, [8]))),
    (2, 3, 2, 8, ((107, [3, 13]), (115, [16]))),
    (2, 2, 3, 13, ((102, [1, 1, 66]), (103, [7, 9, 18, 34]))),
    (2, 4, 2, 10, ((103, [1, 3, 12, 38]), (105, [10, 44]))),
    (4, 1, 3, 8, ((104, [3, 3, 229]), (106, [2, 103, 130]))),
]


def certificates(k, s, d, r, cuts):
    common = set(range(1, sum(cuts[0][1])))
    for seed, expected in cuts:
        F, t = forms(k, s, d, r, seed)
        matrices = reduction(F, d)
        M = matrices[0]
        # The cyclic action of the first coordinate determines the algebra.
        # Verify that all other coordinates commute with it.
        for Y in matrices[1:]:
            assert np.array_equal(mm(M, Y), mm(Y, M))
        a = factor_degrees(characteristic(M))
        assert a == [1] * t + expected
        values = {0}
        for h in a[t:]:
            values.update({v + h for v in values})
        common &= values
        print("Frobenius", k, s, d, r, seed, a[t:], flush=True)
    assert not common
    assert gcd(*(h for _, ls in cuts for h in ls)) == 1


def rank_strata():
    low = []
    for ranks in combinations_with_replacement(range(4), 7):
        b = sum(ranks) + 1
        c = sum(comb(4 - r, 2) for r in ranks)
        for a in range(max(1, max(ranks)), min(9, b // 2) + 1):
            z = c + 9 * b - 45 - (a * (b - a) - a * (a + 1) // 2 + 9 * a)
            if z <= 3:
                low.append((ranks, a, z))
                assert (a == 9 and c == z) or (a == 1 and b == 2 and z == 3)
    assert len(low) == 6
    print("triple quadrics, low codimensions", low)


if __name__ == "__main__":
    for args in TYPES:
        incidence(*args)
    for args in [
        (2, 1, 5, 20, 3, 9),
        (2, 2, 3, 6, 2, 3),
        (2, 3, 3, 8, 2, 3),
        (2, 2, 2, 5, 1, 3),
        (2, 2, 3, 12, 2, 5),
        (2, 3, 2, 7, 2, 4),
        (2, 4, 2, 9, 2, 4),
        (3, 3, 2, 6, 1, 4),
        (4, 1, 3, 7, 2, 4),
    ]:
        cut_points(*args)
    for args in RESIDUAL:
        certificates(*args)
    rank_strata()
    print("OK: incidence, point cuts, residual sections and rank strata")
