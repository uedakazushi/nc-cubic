"""Residue checks for sign triangles with arbitrary odd-order characters.

The Gram identity, the two small affine bounds and the exceptional triples
are used in the proof. Direct full-sector counts in the last part are tests
of the formula only. No smoothness or properness test is performed here.
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb

from verify_diagonal_triangles import hh, plane, sign
from verify_diagonal_rotation import criterion


def residue(x):
    return (x+1) % 3-1


def dot(a, b):
    return sum(i*j for i, j in zip(a, b))


def local_terms():
    """Tuples (w, g, q) on the three pairs, g still the odd phase."""
    for g in product((-1, 0, 1), repeat=3):
        fixed = [i for i in range(3) if g[i] == 0]
        yield (0, 0, 0), g, 6
        if len(fixed) == 3:
            for w in product((-1, 0, 1), repeat=3):
                yield w, g, 2*sum(a+1 for a in w)
        for i in fixed:
            rest = [j for j in fixed if j != i]
            for a in range(3):
                for choices in product((0, 1), repeat=len(rest)):
                    w = [0]*3
                    w[i] = a-1
                    for j, b in zip(rest, choices):
                        w[j] = 1-2*b
                    yield tuple(w), g, 5-len(fixed)+2*(a+sum(choices))


def gram_terms():
    """List the supports of the 0/1 Gram vectors, separated by zero pattern."""
    for x in product((-1, 0, 1), repeat=3):
        nz = tuple(i for i in range(3) if x[i])
        s = sum(x)
        if not nz:
            pairs = [(3, ('a', 'b'))]
        elif len(nz) == 1:
            pairs = [(3+s, ('a',))]
        elif len(nz) == 2:
            pairs = {0: [(3, ('b', 'c'))],
                     -2: [(1, ('a',)), (4, ('b',))],
                     2: [(2, ('b',)), (5, ('a',))]}[s]
        elif abs(s) == 3:
            letter = 'b' if s < 0 else 'c'
            pairs = [(3+s, ('a',)), (3, tuple(letter+str(i) for i in nz))]
        else:
            i = x.index(-s)
            letter = 'b' if s > 0 else 'c'
            a = 'b' if s < 0 else 'c'
            parts = tuple(a+str(j) for j in nz if j != i)+('e'+str(i),)
            pairs = [(3-2*s, (letter+str(i),)), (3+s, parts)]
        for d, entries in pairs:
            assert s % 3 == d % 3
            for entry in entries:
                yield x, d, (nz, entry)


def check_local():
    expected = Counter()
    for w, g, q in local_terms():
        x = tuple(residue(a-b) for a, b in zip(w, g))
        y = tuple(residue(a+b) for a, b in zip(w, g))
        expected[x, y, q] += 1
    got = Counter()
    basis = defaultdict(list)
    for x, d, e in gram_terms():
        basis[e].append((x, d))
    for block in basis.values():
        for (x, d), (y, f) in product(block, repeat=2):
            got[x, y, d+f] += 1
    assert expected == got
    # Exercise a second calculation without the Gram vectors: sum over
    # the four binary twists and the Jacobian character of each fixed pair.
    assert Counter(local_terms()) == raw_sign_expansion()
    for d in range(7):
        assert sum(n for (x, y, q), n in got.items() if x == y and q == 2*d) == comb(6, d)
    for d, want in enumerate(((1, 0, 0), (3, 1, 2), (7, 3, 5), (7, 6, 7))):
        assert tuple(sum(n for (x, y, q), n in got.items()
                         if x == y and q == 2*d and (1+x[0]) % 3 == a)
                     for a in range(3)) == want
    # Transferring a block on which the sum of the three characters is zero.
    for a, b in product((-1, 0, 1), repeat=2):
        g = (a, b, residue(-a-b))
        got_one = Counter()
        for w, phase, q in local_terms():
            if phase == g:
                got_one[residue(w[0]-w[2]), residue(w[1]-w[2]), q] += 1
        plain = Counter()
        for h in product(*[([0] if z else [1, -1]) for z in g for _ in range(2)]):
            w = [h[i]+h[i+1] for i in (0, 2, 4)]
            q = sum(1-u for u in h)
            plain[residue(w[0]-w[2]), residue(w[1]-w[2]), q] += 1
        assert got_one == plain
    print('Gram identity:', sum(got.values()), 'terms,', len(basis), 'basis vectors.')


def raw_sign_expansion():
    # Integer signs are the two-bit characters 1,2,3. A nontrivial
    # twist h fixes just the signed coordinate of character h.
    result = Counter()
    for h, g in product(range(4), product((-1, 0, 1), repeat=3)):
        for degree in range(7):
            fixed = [(i, u) for i, a in enumerate(g) if not a
                     for u in (0, i+1) if not u or h in (0, u)]
            q = 6-len(fixed)+2*degree
            if q > 12:
                break
            chars = Counter({((0, 0, 0), 0, 0): 1})
            for i, u in fixed:
                step = Counter()
                for (w, s, d), n in chars.items():
                    for minus in (0, 1):
                        for j in range(degree+1-d-2*minus):
                            z = list(w)
                            z[i] = residue(z[i]+1+j-minus)
                            b = s ^ (u if (1+j+minus) % 2 else 0)
                            step[tuple(z), b, d+2*minus+j] += (-1)**minus*n
                chars = step
            for (w, s, d), n in chars.items():
                if d == degree and s == h and n:
                    result[w, g, q] += n
    return result


def check_affine():
    # Four singleton slots, all phases zero on the triangles.
    # One prescribed phase fixes the common shift.
    coeff = [(i, j) for i in range(4) for j in range(i)]
    patterns = [x for x in product((-1, 0, 1), repeat=4) if sum(x) == 0]
    assert len(patterns) == 19
    histogram = Counter()
    for entries in product(range(3), repeat=6):
        matrix = [[0]*4 for _ in range(4)]
        for (i, j), c in zip(coeff, entries):
            matrix[i][j], matrix[j][i] = c, -c
        offsets = Counter()
        for x in patterns:
            phases = [[0] if a else [-1, 1] for a in x]
            for phase in product(*phases):
                offsets[tuple((t-dot(row, x)) % 3 for row, t in zip(matrix, phase))] += 1
        histogram.update(offsets.values())
        histogram[0] += 81-len(offsets)
    assert sum(histogram.values()) == 3**10 and max(histogram) == 8
    print('Four singleton slots:', sorted(histogram.items()))


def check_exceptional():
    # One triangle with nonzero odd phase. At most two singleton labels
    # per choice of the moving pair, so six names suffice. All other
    # coordinates have the same constant w and zero phase.
    rows, fixed = [], []
    for w, g, q in local_terms():
        if q == 4 and not any(g):
            fixed.append(w+(1,)*6)
        if q == 4 and any(g):
            rows.append((w+(1,)*6, g+(0,)*6))
        if q == 3:
            for index, a in product(range(6), (-1, 1)):
                v = tuple(int(i != index) for i in range(6))
                b = tuple((1-v[i])*a for i in range(6))
                rows.append((w+v, g+b))
    assert len(fixed) == 15 and len(set(rows)) == len(rows) == 156
    assert all(dot(w, g) % 3 == 0 for w, g in rows)

    def compatible(left, right):
        w, g = left
        z, h = right
        return w != z and (dot(w, h)+dot(z, g)) % 3 == 0

    suffix = [sum(1 << j for j, right in enumerate(rows)
                  if j > i and compatible(left, right)) for i, left in enumerate(rows)]
    available = [sum(1 << j for j, z in enumerate(fixed) if dot(z, g) % 3 == 0)
                 for _, g in rows]
    best = defaultdict(int)
    count = Counter()

    def extend(size, tail, allowed):
        count[size] += 1
        best[size] = max(best[size], allowed.bit_count())
        while tail:
            bit = tail & -tail
            tail -= bit
            j = bit.bit_length()-1
            extend(size+1, tail & suffix[j], allowed & available[j])

    extend(0, (1 << len(rows))-1, (1 << len(fixed))-1)
    assert list(best.values()) == [15]+[7]*5+[3]*4+[0]*3
    print('Exceptional sets:', sum(count.values()), 'maxima:', dict(best))


def check_bounds():
    # Numerical tail of the proof, with the exceptional small lengths.
    for n in range(9, 301, 3):
        for r in range(1, n//6+1):
            rest = n-6*r
            loss = (3*comb(n-6, 2)//min(3, r)
                    + 8*(n-6)//min(2, r)+13)
            gain = 12+max(4*(n-5), 24) if rest else 0
            assert r*(loss-gain)-2*(rest == 6) > (n if rest >= 6 else 0)
    print('Bounds through 300 variables checked.')



def compressed(weights, modulus, r, target):
    """Odd alternating plane, r consecutive pairs of triples, then singletons."""
    assert modulus % 3 == 0
    third = modulus//3
    local = defaultdict(Counter)
    for w, phase, q in local_terms():
        if q <= target:
            local[phase][w, q] += 1
    answer = 0
    for a, b, alpha in product(range(modulus), range(modulus), range(0, modulus, third)):
        phases = [(x*b-y*a-alpha) % modulus for x, y in weights]
        state = Counter({(0, 0, 0): 1})
        for start in list(range(0, 6*r, 6))+list(range(6*r, len(weights))):
            if start < 6*r:
                block = weights[start:start+3]
                assert block == weights[start+3:start+6]
                assert all(t % third == 0 for t in phases[start:start+3])
                g = tuple(residue(t//third) for t in phases[start:start+3])
                data = local[g]
            else:
                block = [weights[start]]
                data = {((0,), 1): 1} if phases[start] else {((1,), 0): 1, ((2,), 2): 1}
            parts = Counter()
            u, v = zip(*block)
            for (w, q), mult in data.items():
                parts[dot(w, u) % modulus, dot(w, v) % modulus, q] += mult
            step = Counter()
            for (x, y, d), mult in state.items():
                for (z, t, e), count in parts.items():
                    if d+e <= target:
                        step[(x+z) % modulus, (y+t) % modulus, d+e] += mult*count
            state = step
            if not state:
                break
        answer += state[a, b, target]
    return answer


def check_count(weights, modulus, r):
    n = len(weights)
    triangles = [list(range(6*i, 6*i+3)) for i in range(r)]
    m = 2*modulus
    c = sign(plane(weights, modulus), m, triangles)
    for t in triangles:
        assert len({sum(row[i] for i in t) % m for row in c}) > 1
    if n % 3 == 0:
        assert hh(c, m, n//3) == 1
    d = 3-n % 3
    value = hh(c, m, (n-2*d)//3)
    assert value == compressed(weights, modulus, r, 2*d) < comb(n, d)
    for marked, scale in product((False, True), (1, 2, 5)):
        ans = criterion([[scale*x for x in row] for row in c], m*scale, marked, [])
        assert not ans['deformation_connected_if_proper']
        assert not ans['realizable_if_proper']
    return value


def check_examples():
    a = [(1, 0), (1, 0), (0, 1)]
    b = [(-x, -y) for x, y in a]
    for n in range(7, 17):
        rest = [(2, 1)]+[(0, 0)]*(n-7)
        count = check_count(a*2+rest, 3, 1)
        print('One triangle, N =', n, ':', count, '<', comb(n, 3-n % 3))
    for n in (12, 13, 14, 15, 18):
        w = a*2+b*2+[(0, 0)]*(n-12)
        print('Two triangles, N =', n, ':', check_count(w, 3, 2))
    w = a*4+[(0, 0), (2, 0), (0, 1)]*2
    print('Three triangles, N = 18:', check_count(w, 3, 3))
    # Two orbits of length three and a residual character balancing the sum.
    w = ([(3*x, 3*y) for x, y in a]*2+[(k, 0) for k in (1, 7, 4)]
         + [(0, k) for k in (1, 7, 4)]+[(3, 0), (0, 0), (0, 0)])
    print('Order 18, N = 15:', check_count(w, 9, 1))


def main():
    check_local()
    check_affine()
    check_exceptional()
    check_bounds()
    check_examples()
    print('OK: local identity, finite bounds and positive residue counts.')


if __name__ == '__main__':
    main()
