"""Check the finite calculations in sections 10-11 of diagonal-cubics.tex.

The input to the discriminant calculation is an index-three sublattice of
the overlattice of A2^8 specified by the two generator rows below.
Only the standard library is needed.
"""
from collections import Counter
from itertools import combinations, permutations, product
from math import factorial

F = (0, 1, 2)
row1 = (1, 1, 0, 0, 1, 1, 1, 1)
row2 = (0, 0, 1, 1, 1, 1, 2, 2)


def dot(x, y):
    return sum(a*b for a, b in zip(x, y)) % 3


def code(x, y):
    return tuple((a*x+b*y) % 3 for a, b in zip(row1, row2))


def constant_weight():
    # Choose the two pivot columns in the unique reduced row echelon basis.
    count = 0
    for i, j in combinations(range(8), 2):
        for u in product(F, repeat=6-i):
            x = (0,)*i+(1,)+u[:j-i-1]+(0,)+u[j-i-1:]
            if x.count(0) != 2:
                continue
            for v in product(F, repeat=7-j):
                y = (0,)*j+(1,)+v
                if y.count(0) != 2:
                    continue
                if all(sum((a+c*b) % 3 == 0 for a, b in zip(x, y)) == 2
                       for c in (1, 2)):
                    count += 1
    assert count == 13440
    print("constant weight codes", count)
    return count


def monomial(count):
    # Test arbitrary permutations and assign signs from the images of both rows.
    C = {code(x, y) for x, y in product(F, repeat=2)}-{(0,)*8}
    pairs = [(x, y) for x, y in permutations(C, 2) if any(
        a == 0 and b for a, b in zip(x, y))]
    assert len(pairs) == 48
    target = {}
    for x, y in pairs:
        key = tuple((1 if not a else 0 if not b else 2 if a == b else 3)
                    for a, b in zip(x, y))
        target.setdefault(key, []).append((x, y))
    W = [tuple((int(j == 2*i)-int(j == 2*i+1)) % 3 for j in range(8))
         for i in range(4)]
    actions = Counter()
    for p in permutations(range(8)):
        for x, y in target.get(tuple(i//2 for i in p), ()):
            signs = [x[j] if row1[k] else y[j] for j, k in enumerate(p)]
            def apply(v):
                return tuple(signs[j]*v[k] % 3 for j, k in enumerate(p))
            assert apply(row1) == x and apply(row2) == y
            cols = [apply(v) for v in W]
            assert all(v[2*i+1] == -v[2*i] % 3 for v in cols for i in range(4))
            actions[tuple(v[::2] for v in cols)] += 1
    assert count*sum(actions.values()) == factorial(8)*2**8
    assert len(actions) == 384 and set(actions.values()) == {2}
    print("monomial group", sum(actions.values()), "on W", len(actions))
    return set(actions)


def rotations():
    C = {code(x, y) for x, y in product(F, repeat=2)}
    cp = [x for x in product(F, repeat=8) if dot(x, row1) == dot(x, row2) == 0]
    assert len(cp) == 729 and C.issubset(cp)
    # Projection of -a on the difference vector in each pair.
    proj = lambda a: tuple((a[i]-a[i+1]) % 3 for i in range(0, 8, 2))
    assert {x for x in cp if not any(proj(x))} == C
    assert len({proj(x) for x in cp}) == 81
    assert not any(x.count(0) == 7 for x in cp)
    print("rotations", len(cp), "trivial translations", len(C))


def discriminant():
    # Work with nine times the bilinear form in the basis (g, z1,...,z4).
    A = list(product(range(9), *([F]*4)))
    def b(x, y):
        return (16*x[0]*y[0]+12*dot(x[1:], y[1:])) % 9
    candidates = [a for a in A if b(a, a) == 16 % 9]
    assert len(candidates) == 162 and all(a[0] % 3 for a in candidates)
    Z = [a for a in A if a[0] % 3 == 0 and b(a, a) == 12 % 9]
    for a in candidates:
        lift = [z[1:] for z in Z if not b(a, z)]
        assert len(lift) == len(set(lift)) == 24
    assert {b(x, x) % 3 for x in A if x[0] % 3} == {1}
    print("images of g", len(candidates))


def count_cosets(mon):
    # Store isometries by columns, quotient on the left by signed permutations.
    V = list(product(F, repeat=4))
    unit = [x for x in V if dot(x, x) == 1]
    def bases(cols):
        if len(cols) == 4:
            yield cols
        else:
            for x in unit:
                if all(not dot(y, x) for y in cols):
                    yield from bases(cols+(x,))
    orth = set(bases(()))
    assert len(orth) == 1152 and mon.issubset(orth)
    def coset(cols):
        return tuple(sorted(min(row, tuple(-x % 3 for x in row))
                            for row in zip(*cols)))
    assert sorted(Counter(map(coset, orth)).values()) == [384]*3
    # Check both signs of the reflection in every vector of length two.
    norm2 = [x for x in V if dot(x, x) == 2]
    for x in norm2:
        assert x.count(0) == 2
        for sign in (1, -1):
            reflection = tuple(tuple((sign*(int(i == j)-a*b)) % 3
                                     for i, a in enumerate(x)) for j, b in enumerate(x))
            assert reflection in mon
    print("orthogonal group", len(orth), "cosets", 3, "norm-two vectors", len(norm2))

    # Keep z=e1-e2 fixed and use u=e3. Enumerate all rotations above h.
    counts = {}
    for cols in orth:
        if tuple((a-b) % 3 for a, b in zip(cols[0], cols[1])) != (1, 2, 0, 0):
            continue
        u = cols[2]
        exponent = tuple(t for a in u for t in (-a, a))
        weights = Counter(sum((t+c) % 3 != 0 for t, c in zip(exponent, code(x, y)))
                          for x, y in product(F, repeat=2))
        assert weights in (Counter({2: 1, 5: 6, 8: 2}), Counter({5: 8, 8: 1}))
        assert counts.setdefault(coset(cols), weights) == weights
    triples = sorted(d[8] for d in counts.values())
    assert triples == [1, 1, 2]
    print("deck groups per partner", triples)


if __name__ == "__main__":
    generators = monomial(constant_weight())
    rotations()
    discriminant()
    count_cosets(generators)
