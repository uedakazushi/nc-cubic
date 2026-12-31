"""Independent counts for Sections 6 and 8 of cubic-partners (Python + SymPy)."""
from fractions import Fraction as F
from itertools import product
from math import factorial, gcd, isqrt, prod

from sympy import bernoulli, factorint

from cubic_marked_mass import P, bernoulli_number, marked_mass


def chi(p):
    return (0, 1, -1)[p % 3]


def b(p, a):
    if p == 3:
        return prod(1-F(1, 3**(2*i)) for i in range(1, a//2+1))
    return prod(1-F(chi(p)**i, p**i) for i in range(1, a+1))


def unitary_mass(m, D, lengths):
    """U_m for admissible signature, using lengths over the Eisenstein ring."""
    if any(n > m for n in lengths.values()):
        return F(0)
    assert set(lengths) == set(factorint(D))
    assert (m-lengths.get(3, 0)) % 2 == 0
    s = D // 3**(m % 2)
    assert isqrt(s)**2 * 3**(m % 2) == D
    ans = F(isqrt(s)**m, 2**(m-1))
    for j in range(1, m+1):
        B = bernoulli_number(j, -3) if j % 2 else F(bernoulli(j))
        ans *= abs(B/j)
    for p in set(lengths) | {3}:
        ans *= F(b(p, m), b(p, m-lengths.get(p, 0)))
    return ans


def check_fibers(p):
    # R = F_p[zeta]. Use multiplication tables also at the ramified prime.
    R = range(p*p)
    x = [a % p for a in R]
    y = [a // p for a in R]

    def z(a, c):
        return a % p + p*(c % p)

    bar = [z(x[a]-y[a], -y[a]) for a in R]
    add = [[z(x[a]+x[c], y[a]+y[c]) for c in R] for a in R]
    mul = [[z(x[a]*x[c]-y[a]*y[c], x[a]*y[c]+y[a]*x[c]-y[a]*y[c])
            for c in R] for a in R]

    def mm(A, B):
        return tuple(add[mul[A[i]][B[j]]][mul[A[i+1]][B[j+2]]]
                     for i in (0, 2) for j in (0, 1))

    def count(S):
        n = 0
        for Y in product(R, repeat=4):
            adj = tuple(bar[Y[i]] for i in (0, 2, 1, 3))
            T = mm(adj, mm(S, Y))
            n += all(Y[i] == add[adj[i]][T[i]] for i in range(4))
        return n

    th = z(1, 2)
    tests = [((0, 0, 0, 0), 0), ((0, 1, p-1, 0), 2),
             ((th, 0, 0, 0), int(p != 3)), ((th, 0, 0, th), 2*int(p != 3))]
    for S, a in tests:
        assert count(S) == p**4 * b(p, a)


def dot(v, w):
    return sum(x*y for x, y in zip(v, w))


def check_roots():
    # A2^m: signs and permutations of the m summands, two rotations each.
    for m in range(1, 5):
        # Count ordered orthonormal bases of F_3^m.
        unit = [v for v in product(range(3), repeat=m) if dot(v, v) % 3 == 1]

        def frames(V, n):
            if not n:
                return 1
            return sum(frames([w for w in V if dot(v, w) % 3 == 0], n-1)
                       for v in V)

        assert unitary_mass(m, 3**m, {3: m}) == F(frames(unit, m), 6**m*factorial(m))

    # D4: enumerate every image of the ordered simple roots.
    roots = [v for v in product((-1, 0, 1), repeat=4) if dot(v, v) == 2]
    basis = [(0, 1, -1, 0), (1, -1, 0, 0), (0, 0, 1, -1), (0, 0, 1, 1)]
    total = pure = 0
    for v in roots:
        adjacent = [w for w in roots if dot(v, w) == -1]
        for a, c, e in product(adjacent, repeat=3):
            if dot(a, c) or dot(c, e) or dot(a, e):
                continue
            total += 1
            Y = [v, a, c, e]
            # f+f^{-1}=-1, tested by pairing with a basis.
            pure += all(dot(Y[i], basis[j])+dot(basis[i], Y[j]) == -dot(basis[i], basis[j])
                        for i in range(4) for j in range(i+1))
    # O(q)=S_3. A pure action cycles all three nonzero classes.
    assert (total, pure) == (1152, 16)
    assert unitary_mass(2, 4, {2: 1}) == F(3*pure, total)
    # E6 and E8 normalizations (special values, no enumeration).
    assert unitary_mass(3, 3, {3: 1}) == F(1, 648)
    assert unitary_mass(4, 1, {}) == F(1, 155520)


def matrices(V, k):
    # k=0 means integral isometries, k>1 means isometries modulo k.
    def zero(t):
        return not (t % k if k else t)

    unit = [(i, j) for i, j in product(V, repeat=2) if zero(i*i-i*j+j*j-1)]
    for (a, c), (b_, e) in product(unit, repeat=2):
        if zero(2*a*b_-a*e-c*b_+2*c*e+1) and gcd(a*e-b_*c, k) == 1:
            yield (a, b_, c, e)


def check_orbits(k):
    # q_{kP} = F_3 plus the rank-two quadratic module modulo k.
    def compose(u, v):
        x, (a, b_, c, e) = u
        y, (f, g, h, i) = v
        return x*y, ((a*f+b_*h) % k, (a*g+b_*i) % k,
                     (c*f+e*h) % k, (c*g+e*i) % k)

    O = set(product((-1, 1), matrices(range(k), k)))
    L = {((1 if (M[0]-M[1]) % 3 == 1 else -1), tuple(x % k for x in M))
         for M in matrices(range(-1, 2), 0)}
    R = (1, (0, k-1, 1, k-1))
    H = [(1, (1, 0, 0, 1)), R, compose(R, R)]
    assert len(L) == 12 and L <= O and set(H) <= L
    assert marked_mass(k*P, 2) == F(len(O), len(L))
    marked = sum(compose(u, y) == compose(y, R) for y in O for u in L)
    assert F(marked, len(L)) == unitary_mass(1, 3*k*k, {p: 1 for p in factorint(3*k)})

    # Actual double orbits, with stabilizers, for one nonzero graph.
    rem = O.copy()
    ordinary = cyclic = 0
    while rem:
        y = next(iter(rem))
        orbit = {compose(compose(u, y), h) for u in L for h in H}
        assert orbit <= rem and len(orbit) in (12, 36)
        rem -= orbit
        ordinary += 1
        cyclic += len(orbit) == 12

    graphs = sum((k*x*x-y*y+1) % 3 == 0 for x, y in product(range(3), repeat=2))
    factors = factorint(k)
    t = prod(p**(e-1)*(p-chi(p)) for p, e in factors.items())
    assert graphs == (2 if k % 3 == 1 else 4)
    # Opposite graphs are identified by -1 on T.
    N, N3 = ordinary*graphs//2, cyclic*graphs//2
    assert 36*N == graphs*(2**len(factors)+4)*t and 6*N3 == graphs*t
    return N, N3


if __name__ == "__main__":
    for prime in (2, 3):
        check_fibers(prime)
    check_roots()
    counts = {k: check_orbits(k) for k in range(2, 81) if k % 3}
    assert counts[10] == (8, 6)
    print("8 finite fibers, A2^m (1..4), D4 automorphisms, E6 and E8 constants: OK")
    print(len(counts), "double orbit counts: OK;", {k: counts[k] for k in (2, 10, 35, 70)})
