"""Counts for cubic-partners §§7, 9 and 10. Scalar arithmetic, Python + SymPy."""
from collections import Counter
from itertools import product
from math import gcd, prod

from sympy import factorint

from verify_cubic_unitary import chi, matrices


def automorphisms():
    # Multiplicities in the prime order argument. Exclude scalar matrices.
    euler = (0, 0, 3, 0, 9, -6)
    profiles = []
    for p in (2, 3):
        for V in product(range(6), repeat=p):
            if sum(V) != 6 or any(V[-2*i % p] < V[i] for i in range(p)):
                continue
            value = sum(euler[n] if 3*i % p == 0 else n for i, n in enumerate(V))
            rank, r = divmod((p-1)*(value-5)+22, p)
            assert not r
            symplectic = sum(i*n for i, n in enumerate(V)) % p == 0
            if rank == 0:
                assert p == 3 and sorted(V) == [0, 1, 5]
                continue
            profiles.append((rank, symplectic))
    # Nontrivial eigenvalue of the cubic for order three.
    assert divmod(2*(6-5)+22, 3) == (8, 0)
    types = {}
    for j in range(1, 7):
        for p in factorint(abs((-2)**j-1)):
            if p >= 5 and p not in types:
                types[p] = j
                fixed = euler[6-j] + j
                rank, r = divmod((p-1)*(fixed-5)+22, p)
                assert not r and sum((-2)**i for i in range(j)) % p == 0
                profiles.append((rank, True))
    assert types == {5: 4, 11: 5, 7: 6}
    assert min(rank for rank, symp in profiles if not symp) == 6
    assert min(22-rank for rank, symp in profiles if symp) == 8


class Discriminant:
    # Basis e_1/k and (e_1-e_2)/(3k) in A_{P(k)}. Values of q/2 have
    # common denominator 3k. The method does not split off the 3-part.
    def __init__(self, k):
        self.k, self.m = k, 3*k
        self.A = list(product(range(k), range(3*k)))
        self.I = ((1, 0), (0, 1))
        self.L = {self.induce(M) for M in matrices(range(-1, 2), 0)}
        self.R = self.induce((0, -1, 1, -1))
        first = [a for a in self.A if a[1] % 3 == 0 and self.q(a) == 3]
        second = [a for a in self.A if self.q(a) == 1]
        self.O = {(a, b) for a in first for b in second if self.polar(a, b) == 3}
        assert len(self.L) == 12 and self.L <= self.O and self.R in self.L

    def q(self, z):
        a, b = z
        return (3*a*(a+b) + b*b) % self.m

    def polar(self, v, w):
        a, b = v
        c, d = w
        return (6*a*c + 3*a*d + 3*b*c + 2*b*d) % self.m

    def induce(self, M):
        a, b, c, d = M
        # Convert images from coordinates with common denominator 3k.
        assert (a+c-b-d) % 3 == 0
        return (((a+c) % self.k, -3*c % self.m),
                (((a+c-b-d)//3) % self.k, (d-c) % self.m))

    def act(self, g, v):
        (a, b), (c, d) = g
        x, y = v
        return (a*x+c*y) % self.k, (b*x+d*y) % self.m

    def compose(self, g, f):
        return self.act(g, f[0]), self.act(g, f[1])

    def orbits(self, H):
        # Actual double cosets and stabilizers for the graph in question.
        assert set(H) <= self.O
        todo, counts = self.O.copy(), Counter()
        while todo:
            y = next(iter(todo))
            orbit = {self.compose(self.compose(u, y), h) for u in self.L for h in H}
            assert orbit <= todo
            size, r = divmod(len(self.L)*len(H), len(orbit))
            assert not r and size in (1, 3)
            counts[size] += 1
            todo -= orbit
        return counts

    def type_one(self):
        # -1 on T fixes the 3-primary component and negates the k-part.
        k = self.k
        assert k % 3 == 1
        c = next(i for i in range(k-1, 3*k, k) if i % 3 == 1)
        minus = self.induce((c, 0, 0, c))
        cyc = [self.I, self.R, self.compose(self.R, self.R)]
        group = cyc + [self.compose(minus, h) for h in cyc]
        assert len(set(group)) == 6
        return self.orbits(group)

    def type_two(self):
        # A_T has coordinates (m,v) in -A_P plus A_{P(k)}.
        k = self.k
        graphs = {(i, v) for i in range(3) for v in self.A
                  if not (3*v[0] % k or v[1] % k) and
                  (self.q(v)-k*i*i+k) % (3*k) == 0}

        def rot(z):
            return z[0], self.act(self.R, z[1])

        def neg(z):
            i, (a, b) = z
            return -i % 3, (-a % k, -b % (3*k))

        def reflection(z):
            # Reflect the standard generator (1,0) to +/-z. Use this
            # identification of complements to obtain the induced action.
            i, (a, b) = z
            for sign in (1, -1):
                u = (1+sign*i) % 3
                v = (sign*a % k, sign*b % (3*k))
                value = (self.q(v)-k*u*u) % (3*k)
                if value:
                    break
            inv = pow(value//k, -1, 3)

            def reflect(t):
                j, (c, d) = t
                p = self.polar(v, (c, d))-2*k*u*j
                assert p % k == 0
                h = p//k*inv % 3
                return ((j-h*u) % 3, ((c-h*v[0]) % k, (d-h*v[1]) % (3*k)))

            assert reflect((1, (0, 0))) in (z, neg(z))
            return reflect

        fixed = [z for z in graphs if rot(z) == z]
        todo, counts = graphs.copy(), Counter()
        while todo:
            z = next(iter(todo))
            orbit = {w for t in (z, rot(z), rot(rot(z))) for w in (t, neg(t))}
            assert orbit <= todo
            todo -= orbit
            if z in fixed:
                reflect = reflection(z)
                columns = [reflect(rot(reflect((0, v)))) for v in self.I]
                assert all(i == 0 for i, v in columns)
                h = tuple(v for i, v in columns)
                group = [self.I, h, self.compose(h, h)]
                assert len(orbit) == 2 and len(set(group)) == 3
            else:
                assert len(orbit) == 6
                group = [self.I]
            counts.update(self.orbits(group))
        return counts, len(graphs), len(fixed)


def check(k):
    A = Discriminant(k)
    primes = factorint(k)
    e = primes.get(3, 0)
    t = prod(p**(j-1)*(p-chi(p)) for p, j in primes.items())
    a = 2 if k//3**e % 3 == 1 else 4

    def compare(counts, w, w0):
        N, N3 = sum(counts.values()), counts[3]
        assert 36*N == (2**len(primes)*w+4*w0)*t and 6*N3 == w0*t
        return N, N3

    assert len(A.O) == 2**(1+len(primes))*t
    if k % 3 == 1:
        compare(A.type_one(), 1, 1)
    counts, w, w0 = A.type_two()
    assert w == (a if not e else 3*a if e == 1 else 18)
    assert w0 == (a if not e else 6)
    return compare(counts, w, w0)


def norm(a, b):
    return a*a-a*b+b*b


def bounds_check(k):
    # Exhaust every vector in a box. Type I is an overlattice of index
    # three; x and y denote the numerators there. Work in an actual basis
    # of M to test primitivity and the gcd of all pairings.
    factors = factorint(k)
    allowed = {1}
    for p, j in factors.items():
        if p % 3 == 2 and j % 2:
            allowed = set()
        elif p % 3 == 2:
            allowed = {x*p**(j//2) for x in allowed}
        elif p % 3 == 1:
            allowed = {x*p**i for x in allowed for i in range(j+1)}
    e = factors.get(3, 0)
    expected = {x*3**i for x in allowed for i in range((e+1)//2, e//2+2)}
    width = 2*k + 4
    small = 2*int(k**0.5) + 4
    pairs = {}
    for a, b in product(range(-width, width+1), repeat=2):
        if (a or b) and norm(a, b) % k == 0:
            pairs.setdefault(norm(a, b)//k, []).append((a, b))

    one, two = set(), set()
    for c, d in product(range(-small, small+1), repeat=2):
        for a, b in pairs.get(norm(c, d), ()):
            if gcd(a, b, c, d) == 1:
                two.add(gcd(2*a-b, 2*b-a, k*(2*c-d), k*(2*d-c)))
            if k % 3 != 1 or (a+b) % 3 or (c-a) % 3 or (d+a) % 3:
                continue
            if gcd(a, (a+b)//3, (c-a)//3, (d+a)//3) == 1:
                one.add(gcd((a-b-k*(c-d))//3, (2*b-a)//3,
                            k*(2*c-d)//3, k*(2*d-c)//3))
    assert two == expected, (k, two, expected)
    if k % 3 == 1:
        assert one == allowed, (k, one, allowed)
    return sorted(two)


def k3_count(s):
    # Generic Hodge group of order six in the split case.
    def dot(v, w):
        return (v[0]*w[1]+v[1]*w[0]) % s

    def mm(A, B):
        a, b, c, d = A
        e, f, g, h = B
        return ((a*e+b*g) % s, (a*f+b*h) % s,
                (c*e+d*g) % s, (c*f+d*h) % s)

    iso = [(x, y) for x, y in product(range(s), repeat=2)
           if x*y % s == 0 and gcd(x, y, s) == 1]
    O = {(x, z, y, w) for (x, y) in iso for (z, w) in iso if dot((x, y), (z, w)) == 1}
    L = {(x, 0, 0, x) for x in (1, s-1)} | {(0, x, x, 0) for x in (1, s-1)}
    lam = next(a for a in range(s) if (a*a+a+1) % s == 0)
    G = {(s1*pow(lam, i, s) % s, 0, 0, s1*pow(lam, -i, s) % s)
         for s1 in (-1, 1) for i in range(3)}
    assert len(G) == 6 and G <= O and L <= O
    n = 0
    while O:
        A = next(iter(O))
        orbit = {mm(mm(x, A), y) for x in L for y in G}
        assert len(orbit) == 12 and orbit <= O
        O -= orbit
        n += 1
    assert n*12 == prod(2*(p-1)*p**(e-1) for p, e in factorint(s).items())
    return n


if __name__ == "__main__":
    automorphisms()
    cases = {k: check(k) for k in range(2, 91)}
    print("Type I:", sum(k % 3 == 1 for k in cases), "Type II:", len(cases))
    print({k: cases[k] for k in (2, 3, 6, 9, 10, 27, 35, 70, 81)})
    orders = {k: bounds_check(k) for k in range(2, 91)}
    print("Divisibility sets for type II:", {k: orders[k] for k in (7, 9, 10, 49, 63, 81)})
    surfaces = {s: k3_count(s) for k in (7, 13, 19, 49, 91, 133, 217) for s in (k, 3*k)}
    print("K3 counts:", surfaces)
