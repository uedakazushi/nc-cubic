"""Independent finite checks for cubic-partners §§14--15 (standard Python).

We enumerate the full discriminant form. In particular the enumeration of
stabilizers does not use local decomposition or the description at 3.
"""
from collections import Counter
from itertools import product
from math import gcd, lcm


def factors(n):
    res = {}
    p = 2
    while p*p <= n:
        while n % p == 0:
            res[p] = res.get(p, 0)+1
            n //= p
        p += 1
    if n > 1:
        res[n] = 1
    return res


def check(d):
    h = gcd(d, 3)
    q = d//h
    A = list(product(range(h), range(q)))
    e1, e2 = (1 % h, 0), (0, 1)

    def add(x, y):
        return (x[0]+y[0]) % h, (x[1]+y[1]) % q

    def mul(t, x):
        return (t*x[0]) % h, (t*x[1]) % q

    def order(x):
        return lcm(h//gcd(h, x[0]), q//gcd(q, x[1]))

    def Q(x):
        # Values of d times the discriminant form in Z/(2d).
        return (-2*(d//3)*x[0]**2+3*x[1]**2) % (2*d)

    def orth(x, y):
        return (3*x[1]*y[1] - 2*(d//3)*x[0]*y[0]) % d == 0

    def act(g, v):
        return add(mul(v[0], g[0]), mul(v[1], g[1]))

    def compose(g, f):
        return act(g, f[0]), act(g, f[1])

    def images(e):
        return [v for v in A if order(v) == order(e) and Q(v) == Q(e)]

    group = {(x, y) for x in images(e1) for y in images(e2) if orth(x, y)}
    identity = (e1, e2)
    neg = (mul(-1, e1), mul(-1, e2))

    def proj(g):
        return min(g, compose(neg, g))

    G = {proj(g) for g in group}
    J = {proj(identity), proj((neg[0], e2))}
    assert len(group) == 2*len(G)
    assert all(compose(g, f) in group for g in group for f in group)
    # Normal core via membership in every conjugate of J.
    core = {g for g in J if all(proj(compose(g, f))
            in {proj(compose(f, u)) for u in J} for f in G)}
    # Count orders in the monodromy group G/core.
    orders = Counter()
    for g in G:
        power = g
        for i in range(1, len(G)+1):
            if proj(power) in core:
                orders[i] += 1
                break
            power = compose(g, power)
        else:
            raise AssertionError(d)
    assert orders[1] == len(core)
    a = factors(d).get(3, 0)
    m = d//(2*3**a)
    w = len(factors(m))
    if a <= 1 or (a == 2 and m % 3 == 1):
        assert len(G) == 2**(w-1+a)
        assert core == J and set(orders) <= {1, 2}
    elif a == 2:
        assert len(G) == 8*2**(w-1)
        assert len(core) == 1 and orders[4] == 2**w
    else:
        assert len(G) == 6*2**w
        assert len(core) == 1 and orders[3] == 2
    # Direct enumeration of gluing lines for the rank-one complement.
    if h == 3:
        lines = {min(x, mul(-1, x)) for x in images(e1)}
        assert lines == {min(act(g, e1), mul(-1, act(g, e1))) for g in G}
        if a >= 3:
            assert len(lines) == 3
            perms = {tuple(min(act(g, x), mul(-1, act(g, x)))
                           for x in sorted(lines)) for g in G}
            assert len(perms) == 6

    K = None
    checks = 0
    data = {}
    for b in range(1, d+1):
        if d % (2*b*b):
            continue
        D = d//(b*b)
        # Here no congruences are imposed on D.
        flags = set()
        for x in A:
            if order(x) != b or Q(x):
                continue
            for y in A:
                if orth(x, y) and Q(y) == 2*d-b*b:
                    coset = frozenset(add(y, mul(i, x)) for i in range(b))
                    flags.add((x, coset))
        possible = D % 4 == 2 and D % 9 and all(
            p == 3 or p % 3 == 1 for p in factors(D//2))
        assert bool(flags) == bool(possible), (d, D, b)
        checks += 1
        if not flags:
            continue

        def transform(g, pair):
            v, coset = pair
            return act(g, v), frozenset(act(g, u) for u in coset)

        # Compare every stabilizer, not just its size.
        unmarked = set()
        surfaces = set()
        components = set()
        for pair in flags:
            stab = {proj(g) for g in group if transform(g, pair) == pair}
            if K is None:
                K = stab
            assert stab == K
            orbit = frozenset(transform(g, pair) for g in group)
            assert orbit <= flags
            components.add(orbit)
            unmarked.add(frozenset((pair, transform(neg, pair))))
            x, coset = pair
            subgroup = frozenset(mul(i, x) for i in range(b))
            surfaces.add((subgroup, frozenset((coset, transform(neg, pair)[1]))))
        kappa = 2 if a and a % 2 == 0 else 1
        phi = sum(gcd(i, b) == 1 for i in range(b))
        hd = 2**len(factors(D//2))
        cover = (2 if d % 16 == 8 and d != 8 else 1)*(3 if a >= 3 and a % 2 else 1)
        assert 2*len(unmarked) == (1+(d == 8))*kappa*phi*hd
        assert len(surfaces) == kappa*max(1, hd//2)
        assert len(K) == cover
        assert len(components)*len(G) == cover*len(unmarked)
        assert (J <= K) == (d % 3 != 0 or d == 24)
        assert (K <= J) == (cover == 1 or d == 24)
        data[b] = (len(unmarked), len(surfaces), cover, len(components))
    return len(G)//len(J), checks, data


def main():
    tests = [d for d in range(8, 2001) if d % 6 in (0, 2)]
    tests.extend([2058, 2646, 4050, 4374, 5832, 7938, 10584, 17496])
    cases = positive = components = 0
    degrees = Counter()
    for d in tests:
        N, count, data = check(d)
        if d in (8, 18, 24, 36, 54, 98, 216, 486, 686, 882, 5832):
            print("d =", d, "N =", N, "b: (F,Z,degree,components)", data)
        cases += count
        positive += len(data)
        components += sum(c[3] for c in data.values())
        degrees.update(c[2] for c in data.values())
    print(len(tests), "discriminants;", cases, "factorizations;", positive,
          "nonempty;", components, "components")
    print("Cover degrees:", sorted(degrees.items()))


if __name__ == "__main__":
    main()
