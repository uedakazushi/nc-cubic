"""Independent small checks for quadratic-products. Python 3.10+, no packages.

The checks over F_2 do not certify ranks for all extension fields.
Pivot bits are numbered from zero, and a squarefree monomial is a subset.
"""
from functools import cache
from itertools import combinations, combinations_with_replacement
from math import comb, prod
from random import Random


def bits(a):
    while a:
        b = a & -a
        yield b.bit_length()-1
        a ^= b


def xor_sum(seq):
    a = 0
    for b in seq:
        a ^= b
    return a


def reduce_row(r, pivots):
    out = 0
    while r:
        i = r.bit_length()-1
        if i in pivots:
            r ^= pivots[i]
        else:
            out ^= 1 << i
            r ^= 1 << i
    return out


def echelon(rows):
    pivots = {}
    for r in rows:
        while r:
            i = r.bit_length()-1
            if i in pivots:
                r ^= pivots[i]
            else:
                pivots[i] = r
                break
    return pivots


def kernel(rows):
    pivots = {}
    result = []
    for j, row in enumerate(rows):
        b = 1 << j
        while row:
            i = row.bit_length()-1
            if i not in pivots:
                pivots[i] = row, b
                break
            r, a = pivots[i]
            row ^= r
            b ^= a
        if not row:
            result.append(b)
    return result


def all_subspaces(n, p):
    for pos in combinations(range(n), p):
        free = [(i, b) for i, a in enumerate(pos)
                for b in range(a+1, n) if b not in pos]
        for mask in range(1 << len(free)):
            rows = [1 << a for a in pos]
            for j in bits(mask):
                i, b = free[j]
                rows[i] |= 1 << b
            yield tuple(rows)


def binary_binomial(n, p):
    return prod((1 << n)-(1 << j) for j in range(p)) // prod(
        (1 << p)-(1 << j) for j in range(p))


@cache
def subsets(n, e):
    return tuple(i for i in range(1 << n) if i.bit_count() == e)


@cache
def triangle(t):
    a = 1
    while comb(a+1, 2) <= t:
        a += 1
    return comb(a, 3)+comb(t-comb(a, 2), 2)


def shadows():
    count = 0
    for n in range(1, 7):
        for j in range(n):
            small = subsets(n, j)
            big = subsets(n, j+1)
            one = [sum(1 << i for i, v in enumerate(small) if v & u == v)
                   for u in big]
            lower = [0]*(1 << len(big))
            minimum = [len(small)+1]*(len(big)+1)
            for f in range(len(lower)):
                if f:
                    b = f & -f
                    lower[f] = lower[f ^ b] | one[b.bit_length()-1]
                c = f.bit_count()
                minimum[c] = min(minimum[c], lower[f].bit_count())
            count += len(lower)
            # Initial segments are extremal, and their shadows are initial.
            for c, v in enumerate(minimum):
                assert lower[(1 << c)-1] == (1 << v)-1
            if j == 2:
                for t in range(len(small)+1):
                    assert max(i for i, v in enumerate(minimum) if v <= t) == triangle(t)
            # Complement followed by reversal of the two orders.
            assert [((1 << n)-1) ^ a for a in small] == list(reversed(subsets(n, n-j)))
    for t in range(1, 1001):
        for b in range(1, t+1):
            assert triangle(t-b)+min(comb(b, 2), t-b) <= triangle(t)
    print("families through n=6:", count, "graph inequality: 1..1000")


def graphs():
    # All labelled graphs with seven vertices. A triangle is counted
    # exactly when the edge with the least index is removed.
    edges = subsets(7, 2)
    masks = [sum(1 << j for j, e in enumerate(edges) if e & u == e)
             for u in subsets(7, 3)]
    compete = [[t ^ (1 << i) for t in masks if (t & -t) == 1 << i]
               for i in range(len(edges))]
    ntri = bytearray(1 << len(edges))
    best = [0]*(len(edges)+1)
    for g in range(1, len(ntri)):
        e = g & -g
        ntri[g] = ntri[g ^ e]+sum((g & t) == t for t in compete[e.bit_length()-1])
        k = g.bit_count()
        best[k] = max(best[k], ntri[g])
    assert best == [triangle(t) for t in range(len(best))]
    print("all seven-vertex graphs:", len(ntri), "triangle maxima:", best)

    # Check the coordinate-subspace hypotheses for graphs on six
    # vertices in the first 15 bits, including all induced subgraphs.
    cuts = [(sum(1 << j for j, e in enumerate(edges) if e & u == e),
             u.bit_count()) for u in range(1 << 6)]
    for c in (0, 1):
        good = [g for g in range(1 << 15) if g.bit_count() <= 6+c
                and all((g & mask).bit_count() <= d+c for mask, d in cuts)]
        maximum = max(ntri[g] for g in good)
        assert maximum == 2
        print("sparse graphs on six vertices, c, count, max:", c, len(good), maximum)


def numerical_bounds():
    for e in range(2, 101):
        for nu in (0, 1):
            rho = e+6-nu
            high = rho-5 if nu == 0 else rho-3
            low = 4*e+7-rho-(3 if e == 2 else e+2)
            assert low > high
    candidates = [(s, b) for s in (6, 7) for b in range(2, s)
                  if 4 <= triangle(s-b)+min(comb(b, 2), s-b)]
    assert candidates == [(6, 3), (7, 3), (7, 4)]
    for t, c in [(13, 2), (14, 3)]:
        rows = triangle(t)+1
        limit = rows-c-1
        assert (rows-limit)*(t-limit) <= 6
    print("four generators, degrees 2..100, and small sections:", candidates)


def central():
    # Direct colex segments, using containment, with no binomial recursion.
    shadows = {}
    for h in (3, 4):
        large = subsets(7, h)
        small = subsets(7, h-1)
        sizes = []
        for p in range(len(large)+1):
            covered = [a for a in small if any(a & b == a for b in large[:p])]
            k = len(covered)
            assert covered == list(small[:k])
            sizes.append(k)
            if h == 4:
                last = subsets(7, 3)[35-p:]
                assert k == sum(any(a & b == a for a in last) for b in large)
        shadows[h] = sizes
    k3, k4 = shadows[3], shadows[4]
    assert all(k3[p] == min(t for t in range(22) if triangle(t) >= p)
               for p in range(36))
    assert all((k4[p] <= 35-q) == (k4[q] <= 35-p)
               for p in range(36) for q in range(36))
    assert [p for p in range(6, 16) if k4[p-1] < k4[p]] == [6, 7, 8, 10, 11, 13]
    assert max(36-k4[p] for p in range(16, 36)) == 13
    assert max(36-k4[p] for p in range(23, 36)) == 6
    print("four-to-three colex shadow:", k4)

    support = {1: 3, 2: 4}
    rows = []
    for lo, hi, t, limit in [(3, 4, 6, 4), (5, 5, 8, 5), (6, 7, 9, 5),
                            (8, 10, 10, 5), (11, 11, 12, 6)]:
        assert all(k3[i] == t for i in range(lo, hi+1))
        assert t < 2*(limit+1)-1
        for b in range(2, t):
            for s in range(1, min(lo, comb(b, 2), t-b)+1):
                if b+2 <= limit+1 and s == t-b:
                    continue
                if lo-s > triangle(t-b):
                    continue
                assert k3[lo-s] == t-b
                assert support[lo-s] < limit
                rows.append((lo, b, s))
        support.update({i: limit for i in range(lo, hi+1)})
    assert len(rows) == 10
    print("cubic support (l, b, s):", rows)
    expected = {6: [(0, 10, 2)], 7: [(0, 10, 4), (1, 10, 4)],
                8: [(0, 11, 4), (1, 10, 5)], 10: [(0, 11, 6), (1, 11, 6)],
                11: [(0, 13, 5), (1, 11, 7), (2, 11, 7)],
                13: [(0, 13, 6), (1, 13, 6)]}
    for p, target in expected.items():
        d = k4[p]-1
        candidates = [a for a in range(p+1) if k4[a]+k3[p-a] <= d]
        b = p-max(candidates)
        assert d < b+k3[b]
        got = []
        for a in candidates:
            s = k3[p-a]+int(p-a in support and support[p-a] < 7)
            if k4[a]+s <= d:
                got.append((a, s, d-s))
        assert got == target
        print("p =", p, "initial kernels:", candidates, "then (a, s, d-s) bounds:", got)
    assert 12-1-((7-3)+(6-3)-1) < (4-1)*(3-1)


def triangular(n, squares, rng, exhaustive=False):
    # The relations are x_i^2 = a sum of squarefree products in earlier variables.
    sq = [[subsets(i, 2)[j] for j in bits(c)] for i, c in enumerate(squares)]

    @cache
    def mon(m):
        for j in range(len(m)-1, 0, -1):
            if m[j] == m[j-1]:
                return xor_sum(mon(tuple(sorted(m[:j-1]+m[j+1:]+tuple(bits(q)))))
                               for q in sq[m[j]])
        return 1 << sum(1 << j for j in m)

    @cache
    def times(i, a):
        return mon(tuple(sorted((i,)+tuple(bits(a)))))

    total = tight = four = four_tight = five = high_degree = 0
    for e in range(1, n):
        basis = subsets(n, e)
        d = len(basis)

        @cache
        def mult(u):
            return tuple(xor_sum(times(i, basis[j]) for j in bits(u))
                         for i in range(n))

        for p in range(2, 8):
            if exhaustive and p >= 5:
                continue
            if p > d or (p >= 5 and p > n-e+1) or (p > 5 and n > 7):
                continue
            bound = p*(n-e)-comb(p, 2)
            if exhaustive:
                seq = all_subspaces(d, p)
            else:
                seq = [tuple(1 << j for j in range(p))]
                while len(seq) < 100:
                    space = tuple(rng.randrange(1 << d) for _ in range(p))
                    if len(echelon(space)) == p:
                        seq.append(space)
            cnt = 0
            for space in seq:
                cnt += 1
                values = [mult(u) for u in space]
                rank = len(echelon(v for row in values for v in row))
                assert rank >= bound
                ann = n-len(echelon(sum(row[i] << (j*(1 << n))
                                        for j, row in enumerate(values)) for i in range(n)))
                assert ann <= e-1
                if p == 4:
                    four += 1
                if p == 5:
                    five += 1
                    if e-ann >= 4:
                        high_degree += 1
                        assert rank > bound
                if p <= 5 and rank == bound:
                    tight += int(p <= 3)
                    four_tight += int(p == 4)
                    assert ann == e-1
                # In characteristic two the pure-square ideal is invariant
                # under change of coordinates. For it the quotient in B is automatic.
                if p <= 5 and not any(squares):
                    assert (rank == bound) == (ann == e-1)
            if exhaustive:
                assert cnt == binary_binomial(d, p)
            total += cnt
    return total, tight, four, four_tight, five, high_degree


def max_pencil():
    # A0(v_i)=x_i and A1(v_i)=x_{i+1}. In each block the output
    # is a binary form in s,t, in order of increasing exponent of t.
    counts = []
    for e in range(3, 7):
        width = e+1

        def equations(image):
            for i in range(e+2):
                for j in range(e):
                    yield (image[j] << (i*width)) ^ (image[j+1] << ((i+1)*width))

        full = list(equations([1 << j for j in range(width)]))
        assert len(echelon(full)) == e*(e+2)
        for p in range(4, min(e+1, 5)+1):
            count = high = 0
            for u in all_subspaces(width, p):
                count += 1
                pivots = echelon(u)
                image = [reduce_row(1 << j, pivots) for j in range(width)]
                rk = len(echelon(equations(image)))
                assert rk >= (e+2)*(width-p)
                high = max(high, len(full)-rk)
            assert count == binary_binomial(width, p)
            counts.append((e, p, count, high))
    print("maximal pencils (e, p, count, max relations):", counts)


def cubic_systems():
    # Exact minima for all sizes of basepoint-free monomial cubic
    # systems in five variables are unnecessary. Test lex, colex
    # and random chains of superspaces of the five cubes.
    rng = Random(186)
    mixed = [a for a in combinations_with_replacement(range(5), 3) if a[0] != a[2]]
    low = [100]*(len(mixed)+1)
    for trial in range(202):
        if trial == 1:
            mixed.sort(key=lambda a: a[::-1])
        if trial >= 2:
            rng.shuffle(mixed)
        products = set()
        for j, m in enumerate([(i,)*3 for i in range(5)]+mixed, 1):
            products.update(tuple(sorted(m+(i,))) for i in range(5))
            if j >= 5:
                low[j-5] = min(low[j-5], len(products)-j)
    assert min(low) >= 19
    print("cubic systems:", 202*len(low), "least increase:", min(low))


def five_generator_checks():
    # Projecting a putative counterexample to one and two directions.
    possible = []
    for q in range(14):
        for a in range(9):
            if 21 >= 16+max(a, 8-3):
                continue
            for h in range(5, q-a+1):
                if a > (h-4)*(h-1):
                    continue
                # If the two-direction coefficient space has dimension
                # six and q-a = 6, its fixed-space bound is violated.
                if h == 6 and q-a == 6:
                    assert (h-4)*(h+5-4) < a+2*h
                    continue
                possible.append((q, a, h))
    assert possible == [(13, 6, 6), (13, 6, 7)]
    # Expand the inverse Chern polynomial directly to degree five.
    inv = [1, 0, 0, 0, 0, 0]
    for _ in range(6):
        inv = [sum(inv[:j+1]) for j in range(6)]
    assert inv[5] == 2*inv[4] == 252
    print("five generators (q, a, h):", possible, "inverse Chern polynomial:", inv)

    # Enumerate *all* alternating matrices through size six over F_2.
    # Count by choice of kernel and number of nondegenerate forms.
    for n in range(2, 7):
        pairs = list(combinations(range(n), 2))
        counts = [0]*(n+1)
        for mask in range(1 << len(pairs)):
            rows = [0]*n
            for b in bits(mask):
                i, j = pairs[b]
                rows[i] |= 1 << j
                rows[j] |= 1 << i
            counts[len(echelon(rows))] += 1
        for r, num in enumerate(counts):
            if r % 2:
                assert not num
            else:
                assert num == binary_binomial(n, r)*prod(
                    (1 << (i-2))*((1 << (i-1))-1) for i in range(2, r+1, 2))
    print("alternating six by six, rank distribution:", counts)
    # Dimension by kernel and quotient, before taking projective spaces.
    upper = []
    for s in range(5, 10):
        r = 2*((s-5)//2)
        dimension = (s-r)*r+comb(r, 2)
        upper.append(comb(s, 2)-dimension)
    assert upper == [10, 15, 10, 15, 10]
    print("alternating matrices, dimension bounds:", upper)
    for n in range(4, 16):
        d = comb(n, 3)-triangle(comb(n, 2)-5)
        assert d >= 5*(n-2)-10
        if n >= 6:
            assert d == 5*(n-2)-10
    for n in range(5, 12):
        for e in range(1, n-3):
            fixed = (1 << (e-1))-1
            u = [fixed | (1 << j) for j in range(e-1, e+4)]
            products = {m | (1 << j) for m in u for j in range(n) if not m & (1 << j)}
            assert len(products) == 5*(n-e)-10


def quadratic_equality():
    # L=<x0,...,xp>. The extra d products use only variables outside L.
    # For each polynomial system change the regular sequence by replacing
    # x0^2 by x0*(x0+y), for every y in <x1,...,xp>.
    tested = tight = 0
    rows = []
    for n in range(4, 12):
        deg3 = list(combinations_with_replacement(range(n), 3))
        pos = {m: j for j, m in enumerate(deg3)}

        def prod_row(i, form):
            return xor_sum(1 << pos[tuple(sorted((i,)+q))] for q in form)

        def mult(form):
            return [prod_row(i, form) for i in range(n)]

        for p in range(3, min(n, 6)):
            outside = list(combinations(range(p+1, n), 2))
            us = [mult([(0, j)]) for j in range(1, p+1)]
            for d in range(min(p, len(outside))+1):
                common = [mult([(i, i)]+outside[i-1:i]*int(i <= d)) for i in range(1, n)]
                ci = echelon(v for vs in common for v in vs)
                assert len(ci) == n*(n-1)
                base = mult([(0, 0)])
                complete = echelon([*ci.values(), *base, *(v for vs in us for v in vs)])
                r = n*(n+p)-len(complete)
                assert r == 2*p+comb(p, 2)-d
                if (n, p) == (8, 5):
                    rows.append((d, r, n*p-r))
                for mask in range(1 << p):
                    y = 1+(mask << 1)
                    q = dict(ci)
                    for i, v in enumerate(base):
                        v ^= xor_sum(us[j][i] for j in bits(mask))
                        v = reduce_row(v, q)
                        assert v
                        q[v.bit_length()-1] = v
                    # Compute the common annihilator, including all directions
                    # outside L. Each block is one of the p products.
                    images = [sum(reduce_row(vs[i], q) << (j*len(deg3))
                                  for j, vs in enumerate(us)) for i in range(n)]
                    assert kernel(images) == [y]
                    tested += 1
                    tight += int(d == 0)
    print("common factor, regular sequences, tight:", tested, tight, "eight variables:", rows)


def cubic_equality():
    # Use the original exterior degree u in the high row over P(L^*).
    # Its cohomological degree before base cohomology is m-u-j.
    outcomes = set()
    for n in range(10, 61):
        for rho in (9, 10):
            m = n-rho
            if not m:
                continue
            for j in range(min(n-3, 25-rho)+1):
                for u in range(n+1):
                    power = n-3-j-2*u
                    if power > -m:
                        continue
                    i = u+j-m
                    if 0 <= i <= 4:
                        outcomes.add((rho, i, j, -power-m))
    assert outcomes == {(9, 3, 0, 0), (9, 4, 0, 2), (9, 4, 1, 1),
                        (9, 4, 2, 0), (10, 4, 0, 1), (10, 4, 1, 0)}
    print("cubic case, high-row indices:", sorted(outcomes))
    for delta, a in ((1, 8), (1, 9), (2, 9)):
        count = 16-a
        cs = [1]*count+[0]*a
        cs[0] += 9-delta-count
        assert cs[-1]+cs[0] < 4-delta
        assert cs[0]+cs[1] < 4-delta or 2*a-3 >= 15
        for t in range(delta+1):
            left = min(-2*t, -1-cs[0]-t)
            if left <= delta-6:
                assert delta == t == 2
    for c in range(5, 12):
        bound = 25 if c == 5 else 29 if c == 6 else 32
        assert bound >= c+20
    # A local nonreduced complete intersection (x^a,y^b).
    # Assign weights a,b to the two blowup variables. Compare the
    # kernel after substituting x^a, y^b with multiples of one relation.
    tests = 0
    for a in range(1, 5):
        for b in range(1, 5):
            for degree in range(1, 7):
                for w in range(25):
                    def terms(k, weight):
                        for i in range(k+1):
                            z = weight-a*i-b*(k-i)
                            for l in range(z+1):
                                yield (i, l, z-l)
                    source = {mon: i for i, mon in enumerate(terms(degree, w))}
                    images = [1 << (i*a+l) for i, l, h in source]
                    relations = [(1 << source[i+1, l, h+b]) ^ (1 << source[i, l+a, h])
                                 for i, l, h in terms(degree-1, w-a-b)]
                    assert all(not xor_sum(images[j] for j in bits(v)) for v in relations)
                    assert len(echelon(relations)) == len(kernel(images))
                    tests += 1
    print("local Rees presentation, homogeneous pieces:", tests)


def dense_seven():
    # Full Macaulay matrices, without assuming a squarefree basis.
    rng = Random(185)
    n = 7

    @cache
    def terms(d):
        return tuple(combinations_with_replacement(range(n), d))

    @cache
    def pos(d):
        return {a: i for i, a in enumerate(terms(d))}

    @cache
    def products(d):
        return [tuple(1 << pos(d)[tuple(sorted(a+b))] for b in terms(2))
                for a in terms(d-2)]

    def rows(q, d):
        for f in q:
            js = list(bits(f))
            for row in products(d):
                yield xor_sum(row[j] for j in js)

    count = tried = 0
    while count < 3:
        tried += 1
        q = [rng.getrandbits(len(terms(2))) for _ in range(n)]
        # A common rational zero rules out a regular sequence.
        if any(all((f & mask).bit_count() % 2 == 0 for f in q)
               for mask in rational_evaluations()):
            continue
        if len(echelon(rows(q, 8))) != len(terms(8)):
            continue
        count += 1
        relations = [echelon(rows(q, d)) for d in (2, 3, 4)]
        bases = [[a for j, a in enumerate(terms(d)) if j not in relations[d-2]]
                 for d in (2, 3, 4)]
        assert list(map(len, bases)) == [21, 35, 35]

        def reduce(m):
            return reduce_row(1 << pos(len(m))[tuple(sorted(m))], relations[len(m)-2])

        times = [[reduce((i,)+m) for m in bases[1]] for i in range(n)]
        small = [[reduce((i, j)) for j in range(n)] for i in range(n)]
        least = min(len(echelon(xor_sum(small[i][j] for i in bits(x))
                                for j in range(n))) for x in range(1, 128))
        ranks = []
        for _ in range(128):
            u = [rng.getrandbits(35) for _ in range(6)]
            assert len(echelon(u)) == 6
            values = [[xor_sum(row[j] for j in bits(f)) for row in times] for f in u]
            ranks.append(len(echelon(v for row in values for v in row)))
            assert ranks[-1] >= 13
        print("dense seven:", tried, "min linear rank:", least,
              "range of six-generator ranks:", min(ranks), max(ranks))


@cache
def rational_evaluations():
    return [sum(1 << j for j, (a, b) in enumerate(combinations_with_replacement(range(7), 2))
                if (point >> a) & (point >> b) & 1)
            for point in range(1, 128)]


def scroll():
    # A two-by-four matrix with independent rows of variables a_1,...,b_4.
    # Q contains (a_1)^2, (a_{i+1}-b_i)^2 and (b_4)^2, then three minors.
    n = 8

    @cache
    def basis(d):
        return tuple(combinations_with_replacement(range(n), d))

    @cache
    def index(d):
        return {m: i for i, m in enumerate(basis(d))}

    def term(m):
        return 1 << index(len(m))[tuple(sorted(m))]

    def mul(u, v, d, f):
        return xor_sum(term(basis(d)[i]+basis(f)[j]) for i in bits(u) for j in bits(v))

    def minor(i, j):
        return term((i, j+4)) ^ term((j, i+4))

    minors = [minor(i, j) for i, j in combinations(range(4), 2)]
    cuts = [term((0, 0)), term((7, 7))]
    cuts += [term((i+1, i+1)) ^ term((i+4, i+4)) for i in range(3)]
    q = cuts+[minor(0, 1), minor(1, 2) ^ minor(0, 3), minor(2, 3)]

    def ideal(gens, degree):
        return echelon(mul(g, 1 << j, 2, degree-2) for g in gens
                       for j in range(len(basis(degree-2))))

    ideals = {i: ideal(q, i) for i in (2, 3, 4)}
    for i, s in ideals.items():
        assert len(basis(i))-len(s) == comb(8, i)
    for d in range(2, 7):
        assert len(basis(d))-len(ideal(cuts+minors, d)) == comb(5, d)+3*comb(5, d-1)
    free = [1 << i for i in range(len(basis(2))) if i not in ideals[2]]
    rows = [sum(reduce_row(mul(u, g, 2, 2), ideals[4]) << (i*len(basis(4)))
                for i, g in enumerate(minors)) for u in free]
    net = [xor_sum(free[i] for i in bits(b)) for b in kernel(rows)]
    assert len(net) == 3
    ranks = []
    for p in (1, 2, 3):
        spaces = all_subspaces(3, p)
        rk = set()
        for space in spaces:
            forms = [xor_sum(net[i] for i in bits(u)) for u in space]
            rk.add(len(echelon(reduce_row(mul(f, 1 << i, 2, 1), ideals[3])
                               for f in forms for i in range(n))))
        ranks.append(sorted(rk))
    assert ranks[0] == [8] and min(ranks[1]) == 12 and ranks[2] == [16]
    print("two-by-four scroll: product ranks", ranks)


if __name__ == "__main__":
    cubic_equality()
    quadratic_equality()
    five_generator_checks()
    max_pencil()
    cubic_systems()
    rng = Random(183)
    shadows()
    graphs()
    numerical_bounds()
    central()
    trials = [triangular(4, (0, 0, a, b), rng, True)
              for a in range(2) for b in range(8)]
    print("all 16 four-variable systems, total, p<=3 tight, p=4 total and tight, p=5 total and high degree:", tuple(map(sum, zip(*trials))))
    samples = [triangular(n, [rng.randrange(1 << comb(i, 2)) for i in range(n)], rng)
               for n in range(5, 10) for _ in range(12)]
    print("samples, total, p<=3 tight, p=4 total and tight, p=5 total and high degree:", tuple(map(sum, zip(*samples))))
    scroll()
    dense_seven()
