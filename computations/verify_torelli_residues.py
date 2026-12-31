"""Small exact checks for the recovery of residue modules.

A is the quotient by powers x_i^(degree-1).  The first calculation solves
the module equations by equalities among matrix entries.  The second
linearizes simultaneous minors modulo the powers.  Neither computation
is used to infer a theorem for other complete intersections.
"""
from collections import defaultdict
from functools import cache
from itertools import combinations
from math import gcd


@cache
def basis(n, cap, order):
    """Encode exponents as digits, with room to add two basis elements."""
    if not 0 <= order <= n*cap:
        return ()
    if n == 0:
        return (0,)
    return tuple(x+(2*cap+1)*t for x in range(min(cap, order)+1)
                 for t in basis(n-1, cap, order-x))


def hom(n, degree, step, c, a):
    """Compute Hom_B(M_c,M_{c+a})_a from two consecutive levels.

    Variables F[p,q] are entries between the lowest degrees.  For every
    decomposable element u=p*z, with z in B_1, and every target v, the
    entries of F(p)*z at v must agree among all decompositions of u.
    A decomposition giving zero can also force an entry to be zero.
    """
    cap = degree-2
    p0, q0, z0, p1, q1 = [basis(n, cap, i)
                          for i in (c, c+a, step, c+step, c+a+step)]
    p1, q1 = set(p1), set(q1)
    zero = len(p0)*len(q0)
    roots = list(range(zero+1))

    def root(i):
        while roots[i] != i:
            roots[i] = roots[roots[i]]
            i = roots[i]
        return i

    def unite(i, j):
        i, j = root(i), root(j)
        if i != j:
            roots[min(i, j)] = max(i, j)

    # Keep the nonzero entries at each (u,v) and compare their number
    # with the total number of decompositions of u.
    batch = defaultdict(list)
    for i, p in enumerate(p0):
        for z in z0:
            batch[p+z if p+z in p1 else -1].append((i, z))
    for u, items in batch.items():
        entries = {}
        for i, z in items:
            for j, q in enumerate(q0):
                v = q+z
                if v not in q1:
                    continue
                index = i*len(q0)+j
                if u == -1:
                    unite(index, zero)
                elif v in entries:
                    indices = entries[v]
                    unite(index, indices[0])
                    indices[1] += 1
                else:
                    entries[v] = [index, 1]
        for index, count in entries.values():
            if count < len(items):
                unite(index, zero)
    pieces = defaultdict(set)
    for i, p in enumerate(p0):
        for j, q in enumerate(q0):
            k = root(i*len(q0)+j)
            if k != zero:
                pieces[k].add((p, q))
    return frozenset(map(frozenset, pieces.values()))


def check_hom(n, degree, step, c, a):
    e = n*(degree-2)
    assert degree-1 <= step and 0 <= c < step and e >= step+c+a
    p0, q0, aa = (set(basis(n, degree-2, i)) for i in (c, c+a, a))
    expected = frozenset(frozenset((p, p+z) for p in p0 if p+z in q0) for z in aa)
    assert len(expected) == len(aa) and frozenset() not in expected
    result = hom(n, degree, step, c, a)
    assert result == expected
    return len(result)


def closure(d, r, initial):
    known = set(initial)
    stack = list(known)
    while stack:
        i = stack.pop()
        for j in (-i % d, (r-i) % d):
            if j not in known:
                known.add(j)
                stack.append(j)
    return known


def arithmetic():
    exceptions = []
    for n in range(4, 201):
        for d in range(3, 201):
            e = n*(d-2)
            r = e % d
            step = gcd(d, e)
            assert closure(d, r, [0]) == set(range(0, d, step))
            if n % d == 0:
                continue
            t = (-n) % d
            ell = n-2*((n+d-1)//d)
            assert e == 2*t+ell*d
            assert closure(d, r, [0, t]) == set(range(0, d, gcd(d, n)))
            if ell <= 1:
                exceptions.append((d, n, t, ell))
    assert exceptions == [(3, 4, 2, 0), (3, 5, 1, 1), (4, 5, 3, 1), (3, 7, 2, 1)]
    print("At most one arrow:", exceptions)


def rank(rows, prime):
    pivots = {}
    for values in rows:
        a = {}
        for i, x in values:
            a[i] = (a.get(i, 0)+x) % prime
        while a:
            i = min(a)
            if not a[i]:
                del a[i]
            elif i in pivots:
                t = a[i]
                for j, x in pivots[i].items():
                    a[j] = (a.get(j, 0)-t*x) % prime
            else:
                t = pow(a[i], -1, prime)
                pivots[i] = {j: x*t % prime for j, x in a.items() if x}
                break
    return len(pivots)


def half(n, h):
    """Derivative, at the identity, of all simultaneous minor equations."""
    cap = 2*h-2
    factors = basis(n, cap, h)
    columns = list(combinations(basis(n, cap, h-1), 2))
    target = set(basis(n, cap, 2*h))

    def rows():
        for p, q in combinations(basis(n, cap, 1), 2):
            for u, v in columns:
                groups = defaultdict(list)
                for a, b, sign in ((p+u, q+v, 1), (p+v, q+u, -1)):
                    for z in factors:
                        if b+z in target:
                            groups[b+z].append(((a, z), sign))
                        if a+z in target:
                            groups[a+z].append(((b, z), sign))
                yield from groups.values()

    nullities = [len(factors)**2-rank(rows(), prime) for prime in (101, 1009)]
    print("Half degree:", n, h, nullities, flush=True)
    assert nullities == [n*n, n*n]
    if h == 2:
        x, y = basis(n, cap, 1)[:2]
        assert 2*x in factors and x+y in factors and 3*x+y not in target


def main():
    arithmetic()
    for n, d, step in [(7, 3, 3), (8, 3, 3), (13, 3, 3), (14, 3, 3),
                       (5, 4, 4), (6, 4, 4), (7, 3, 2), (5, 4, 3)]:
        pairs = {(c, step-c) for c in range(1, step)}
        pairs.update((c, 1) for c in range(1, step))
        pairs.update((c, 0) for c in range(1, step))
        print("Hom:", n, d, step,
              [(c, a, check_hom(n, d, step, c, a)) for c, a in sorted(pairs)], flush=True)
    # Beyond the bound there can be extra maps.  This target is the
    # top degree of B and the next level vanishes.
    assert len(hom(5, 3, 3, 2, 1)) == 100
    for n, h in [(4, 2), (5, 2), (6, 2), (4, 3), (3, 4)]:
        half(n, h)
    print("OK: residue module equations, arithmetic and tangent spaces.")


if __name__ == "__main__":
    main()
