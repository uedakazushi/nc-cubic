"""Twisted K3 counts for cubic-partners §§11--12 (Python + SymPy).

The local products are tested against direct orbits of pairs of isotropic
classes. The direct calculation uses no local decomposition.
"""
from collections import Counter, defaultdict
from math import gcd, lcm, prod

from sympy import factorint


def phi(p, i):
    return p**(i-1)*(p-1) if i else 1


def local(p, l, j):
    """C_p, R_p for l=v_p(s), j=v_p(b)."""
    t = l-j
    if j < 0 or t < 0:
        return 0, 0
    if p % 3 == 1 or p == 3 and l == 1:
        if j == 0:
            return 2*phi(p, l), 0
        if not t:
            return (2*phi(p, l),)*2
        full = (p**(2*j)-p**(2*j-2) if j <= t else 2*phi(p, j)*p**t)
        unit = (0 if j < t else phi(p, j)**2 if j == t
                else 2*phi(p, j)*phi(p, t))
        return (2*full-unit)*phi(p, t), unit
    if p % 3 == 2:
        if j != t:
            return 0, 0
        unit = p**(2*j)-p**(2*j-2)
        return unit*phi(p, t), unit
    assert p == 3 and l >= 2
    if l == 2*j:
        return 8*3**(j-1)*phi(3, j)**2, 0
    if l == 2*j+1:
        return 2*3**j*phi(3, j)*phi(3, t), 0
    if l == 2*j-1:
        return 2*3**t*phi(3, j)*phi(3, t), 0
    return 0, 0


def counts(s, b, g=6):
    if b <= 0 or s % b:
        return 0, 0, 0
    bfac = factorint(b)
    pairs = [local(p, l, bfac.get(p, 0)) for p, l in factorint(s).items()]
    C = prod(c for c, r in pairs)
    R = prod(r for c, r in pairs)
    if not C:
        return 0, 0, 0
    number, rem = divmod(C+R+{4: 6, 9: 16}.get(s, 0), 2*g)
    assert not rem
    return C, R, number


class Flags:
    """Coordinates in -A_P + A_{P(k)} (or the part prime to 3)."""
    def __init__(self, k, first=False):
        if first:
            assert k % 3 == 1
        self.k = k
        self.m = 3*k  # denominator of q/2
        self.s = k if first else 3*k
        self.V = [(x, i, j) for x in range(1 if first else 3)
                  for i in range(k) for j in range(0, 3*k, 3 if first else 1)]
        assert len(self.V) == self.s**2
        self.zero = (0, 0, 0)

    def add(self, v, w):
        return ((v[0]+w[0]) % 3, (v[1]+w[1]) % self.k, (v[2]+w[2]) % self.m)

    def times(self, a, v):
        return (a*v[0] % 3, a*v[1] % self.k, a*v[2] % self.m)

    def rot(self, v):
        x, i, j = v
        # R sends (3i+j,-j) to (j,3i+2j).
        return x, (i+j) % self.k, (-3*i-2*j) % self.m

    def orbit(self, v):
        u = self.rot(v)
        w = self.rot(u)
        assert self.rot(w) == v
        return [v, u, w, self.times(-1, v), self.times(-1, u), self.times(-1, w)]

    def q(self, v):
        x, i, j = v
        return (3*i*(i+j)+j*j-self.k*x*x) % self.m

    def dot(self, v, w):
        x, i, j = v
        y, a, b = w
        return (6*i*a+3*i*b+3*j*a+2*j*b-2*self.k*x*y) % self.m

    def order(self, v):
        return lcm(*(a//gcd(a, b) for a, b in zip((3, self.k, self.m), v)))

    def check(self):
        pending = {v for v in self.V if self.q(v) == 0}
        result = defaultdict(Counter)
        while pending:
            x = min(pending)
            orbit = self.orbit(x)
            H = [i for i, v in enumerate(orbit) if v == x]
            size = len(set(orbit))
            assert size*len(H) == 6 and set(orbit) <= pending
            pending -= set(orbit)
            b = self.order(x)
            m = self.s//b
            subgroup = [self.times(i, x) for i in range(b)]
            # Actual quotient x^perp/<x>.
            rep, classes = {}, []
            for v in self.V:
                if v not in rep and self.dot(v, x) == 0:
                    classes.append(v)
                    for t in subgroup:
                        rep[self.add(v, t)] = v
            assert len(classes) == m*m
            flags = {}
            primes = list(factorint(m))
            for y in classes:
                if self.q(y) or rep[self.times(m, y)] != self.zero:
                    continue
                if any(rep[self.times(m//p, y)] == self.zero for p in primes):
                    continue
                z = next(z for z in classes if (self.dot(y, z)*m+self.m) % (m*self.m) == 0)
                q, r = divmod(m*m*self.q(z), self.m)
                assert not r
                c = q % m
                z = rep[self.add(z, self.times(q//m, y))]
                assert (self.q(z)*m*m-c*self.m) % (m*m*self.m) == 0
                d = gcd(c, m)
                swap = rep[self.add(self.times(c//d, y), self.times(m//d, z))]
                flags[y] = swap
            assert all(flags[flags[v]] == v for v in flags)
            result[b]["C"] += len(flags)*size
            result[b]["R"] += sum(y == v for y, v in flags.items())*size

            # Enumerate orbits under the stabilizer of x and the ray swap.
            todo = set(flags)
            while todo:
                y = min(todo)
                sub = {rep[self.orbit(w)[i]] for w in (y, flags[y]) for i in H}
                assert sub <= todo
                todo -= sub
                result[b]["pairs"] += 1
        for b in range(1, self.s+1):
            if self.s % b == 0:
                val = tuple(result[b][key] for key in ("C", "R", "pairs"))
                assert val == counts(self.s, b), (self.k, self.s, b, val, counts(self.s, b))
        return {b: v["pairs"] for b, v in sorted(result.items()) if v["pairs"]}


def main():
    tests = [(k, first) for k in range(2, 55) for first in (False, True)
             if not first or k % 3 == 1]
    tests += [(k, k % 3 == 1) for k in (63, 64, 75, 81, 91, 100, 121, 133, 147)]
    results = {}
    divisors = 0
    for k, first in tests:
        F = Flags(k, first)
        divisors += prod(j+1 for j in factorint(F.s).values())
        results[k, first] = F.check()
    print(len(results), "lattices;", divisors, "orders including the empty cases")
    for k, first in [(3, False), (4, True), (7, False), (9, False),
                     (49, False), (81, False), (121, True), (147, False)]:
        print("I" if first else "II", k, results[k, first])

    # Large integers, using only the closed formulas.
    for k in range(2, 1001):
        for s in ([k, 3*k] if k % 3 == 1 else [3*k]):
            primes = factorint(s)
            divisors_s = [1]
            for p, i in primes.items():
                divisors_s = [u*p**j for u in divisors_s for j in range(i+1)]
            for b in divisors_s:
                C, R, n = counts(s, b)
                assert 0 <= R <= C
                assert (C == 0) == (n == 0)
    print("Integrality for both types up to k=1000 at g=6: OK")


if __name__ == "__main__":
    main()
