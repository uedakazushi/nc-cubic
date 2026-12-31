"""Test the diagonal realization criteria using exact residues.

Input C is numerator / denominator modulo one. Indices are zero-based.
The theorems assume a nonzero central cubic and properness of the full
bounded coherent category. This code does not test those hypotheses.
The unmarked test covers all coefficients for N >= 5 except N = 6.
In six variables a separate test applies outside the unresolved ternary
case. A successful test records the shift s with s[0] = 0 in the input
denominator, so the normalized matrix can be independently checked.
With no input file, perform cross-checks on explicit families.
"""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path


def ternary_lift(c, mod):
    """Lift the Cayley permutation on 1^perp / <1> by comparing row differences.

    This is used for pure ternary matrices in dimensions N=3k >= 9.
    The differences of coordinate rows are distinct modulo the scalar row.
    """
    n = len(c)
    d = [[3*x//mod for x in row] for row in c]
    if len({sum(row) % 3 for row in d}) != 1:
        return None

    def key(i, j, sign):
        row = [int(l == i)-int(l == j)+sign*(d[i][l]-d[j][l]) for l in range(n)]
        return tuple((x-row[-1]) % 3 for x in row[:-1])

    plus = {key(i, j, 1): (i, j) for i in range(n) for j in range(n) if i != j}
    if len(plus) != n*(n-1):
        return None
    p = [None]*n
    for j in range(1, n):
        pair = plus.get(key(0, j, -1))
        if pair is None or p[0] not in (None, pair[0]):
            return None
        p[0], p[j] = pair
    if sorted(p) != list(range(n)):
        return None
    e = [[0]*n for _ in range(n)]
    for i in range(n):
        j, sign = p[i], -1
        while j != i:
            e[i][j] = sign % 3
            j, sign = p[j], -sign
        if sign != -1:
            return None
    s = [(d[i][-1]-e[i][-1]) % 3 for i in range(n)]
    if any((d[i][j]+s[j]-s[i]-e[i][j]) % 3
           for i in range(n) for j in range(n)):
        return None
    return [[x*mod//3 for x in row] for row in e]


def binary_rank(c):
    """Rank of the zero/nonzero pattern over F_2 for sign matrices."""
    pivot = {}
    for row in c:
        a = sum(1 << i for i, x in enumerate(row) if x)
        while a:
            i = a.bit_length()
            if i not in pivot:
                pivot[i] = a
                break
            a ^= pivot[i]
    return len(pivot)


def sign_range(c):
    """Cases covered by the sign Euler theorem or its odd-parity lemma."""
    rank = binary_rank(c)
    even = all(sum(bool(x) for x in row) % 2 == 0 for row in c)
    return (len(c) <= 19 or len(c) == 21 or rank <= 6 or (not even and rank == 8)
            or (even and sum(any(row) for row in c) <= 11))


def odd_orders(c, m):
    """The least common denominator may be smaller than m."""
    power_of_two = m & -m
    return all(x % power_of_two == 0 for row in c for x in row)


def top_matches(c, m):
    """The volume form test in N divisible by three."""
    sums = {sum(row) % m for row in c}
    return len(sums) == 1 and not 3*next(iter(sums)) % m


def sign_triangles(c, m):
    """Return the triangles for a nonzero binary part of the prescribed shape."""
    power_of_two = m & -m
    if any(2*x % power_of_two for row in c for x in row):
        return []
    signs = [[(m//2 if x % power_of_two else 0) for x in row] for row in c]
    shape = blocks(signs, m)
    return shape['sign_triangles'] if shape else []


def mixed_triangles(c, m):
    """Use the matrix test for simultaneous centrality, assuming properness."""
    triangles = sign_triangles(c, m)
    if not triangles:
        return False
    # For these triangles the column sum in the sign matrix is already zero.
    return all(len({sum(row[j] for j in triple) % m for row in c}) == 1
               for triple in triangles)


def normalize(numerator, denominator, marked):
    """Use the row sum correction only when the rotation is not specified."""
    m = denominator
    n = len(numerator)
    if not isinstance(m, int) or m < 1 or n < 5:
        raise ValueError('Give an integer denominator > 0 and N >= 5.')
    if any(len(row) != n or any(not isinstance(x, int) for x in row)
           for row in numerator):
        raise ValueError('Expected a square integer matrix.')
    if not isinstance(marked, bool):
        raise ValueError('Specify marked as true or false.')
    c = [[x % m for x in row] for row in numerator]
    if any(c[i][i] or any((c[i][j]+c[j][i]) % m for j in range(i))
           for i in range(n)):
        raise ValueError('The input must be alternating modulo the denominator.')
    if marked:
        return c
    if n % 3 == 0:
        if all(2*x % m == 0 for row in c for x in row):
            if any(sum(row) % m for row in c):
                return None
            return c
        if not top_matches(c, m):
            return None
        if odd_orders(c, m):
            if any(3*x % m for row in c for x in row):
                return None
            if n >= 9:
                return ternary_lift(c, m)
            raise ValueError('No general unmarked test for the six-variable ternary case.')
        # The unmarked graph theorem excludes all other binary parts.
        if n >= 12 and not mixed_triangles(c, m):
            return None
        if any(6*x % m for row in c for x in row):
            return None
        # A nonzero binary row would have to be in a pure sign triangle.
        # Its ternary column after normalization must be zero.
        i = next(i for i, row in enumerate(c) if any(3*x % m for x in row))
        s = [4*row[i] % m for row in c]  # projection to the three-part
        return [[(c[j][k]+s[k]-s[j]) % m for k in range(n)] for j in range(n)]
    sums = [sum(row) % m for row in c]
    if any(3*a % m for a in sums):
        return None
    s = [(n % 3)*x % m for x in sums]
    return [[(c[i][j]+s[j]-s[i]) % m for j in range(n)] for i in range(n)]


def blocks(c, m):
    """Recover nonzero blocks, including the oriented ternary cycles.

    I-D = T(I+D) is tested by row matching. The equality implies that
    both I+D and I+T are invertible, so each row has a unique match.
    """
    if c is None:
        return None
    todo = set(range(len(c)))
    zeros, signs, cycles = [], [], []
    while todo:
        i = min(todo)
        group = sorted({i} | {j for j, x in enumerate(c[i]) if x})
        if not todo.issuperset(group):
            return None
        todo.difference_update(group)
        if len(group) == 1:
            zeros.append(i)
            continue
        if any({j for j, x in enumerate(c[k]) if x} | {k} != set(group)
               for k in group):
            return None
        if len(group) == 3 and all(2*c[k][l] == m
                                   for k, l in combinations(group, 2)):
            signs.append(group)
            continue
        if len(group) % 2 == 0 or any(3*c[k][l] % m
                                      for k, l in combinations(group, 2)):
            return None

        def rows(sign):
            return {tuple((int(k == l)+sign*(3*c[k][l]//m)) % 3 for l in group): k
                    for k in group}
        plus, minus = rows(1), rows(-1)
        if len(plus) != len(group) or plus.keys() != minus.keys():
            return None
        successor = {plus[r]: minus[r] for r in plus}
        cycle = [i]
        while successor[cycle[-1]] != i:
            cycle.append(successor[cycle[-1]])
        assert len(cycle) == len(group)
        cycles.append(cycle)
    return dict(zero_columns=zeros, sign_triangles=signs, ternary_cycles=cycles)


def criterion(numerator, denominator, marked, triples):
    """Conditional result. triples lists all distinct-index products in f."""
    n = len(numerator)
    if any(len(t) != 3 or len(set(t)) != 3 or not set(t) <= set(range(n))
           for t in triples):
        raise ValueError('Each product is given by three distinct coordinate indices.')
    c = normalize(numerator, denominator, marked)
    raw = [[x % denominator for x in row] for row in numerator]
    extra = {}
    if all(2*x % denominator == 0 for row in raw for x in row):
        connected = blocks(raw, denominator) is not None
        top_excluded = n % 3 == 0 and any(sum(row) % denominator for row in raw)
        if not (connected or sign_range(raw) or top_excluded):
            connected = None
        extra['deformation_connected_if_proper'] = connected
    elif odd_orders(raw, denominator):
        if (any(3*x % denominator for row in raw for x in row)
                or (n == 6 and not top_matches(raw, denominator))):
            extra['deformation_connected_if_proper'] = False
        elif n != 6:
            unmarked = normalize(raw, denominator, False) if marked else c
            extra['deformation_connected_if_proper'] = blocks(unmarked, denominator) is not None
    elif n == 6:
        extra['deformation_connected_if_proper'] = top_matches(raw, denominator)
    elif n % 3 == 0 and not top_matches(raw, denominator):
        extra['deformation_connected_if_proper'] = False
    elif n in (9, 12) or sign_triangles(raw, denominator):
        unmarked = normalize(raw, denominator, False) if marked else c
        extra['deformation_connected_if_proper'] = blocks(unmarked, denominator) is not None
    data = blocks(c, denominator)
    if data is None:
        return dict(matrix_condition=False, realizable_if_proper=False, **extra)
    # Certificate for the fixed numbering, not a test of properness or
    # centrality. A common scalar in the shift does not change C.
    s = [(a-b) % denominator for a, b in zip(c[0], raw[0])]
    assert all(3*x % denominator == 0 for x in s)
    assert all((raw[i][j]+s[j]-s[i]-c[i][j]) % denominator == 0
               for i, j in product(range(n), repeat=2))
    extra['shift_numerator'] = s
    extra['shift_denominator'] = denominator
    products = {tuple(sorted(t)) for t in triples}
    missing = [b for b in data['sign_triangles'] if tuple(b) not in products]
    minimum = len(data['sign_triangles'])+2*len(missing)
    if len(data['zero_columns']) < minimum:
        raise ValueError('This sign pattern cannot occur on the proper locus.')
    # The double plane at a missing product in N=6 has a discriminant-14
    # cubic realization. The original rotation does not extend across it.
    realized = not missing or (not marked and n == 6)
    if not marked and n == 6 and missing:
        extra['special_cubic_discriminant'] = 14
    return dict(matrix_condition=True, missing_products=missing,
                realizable_if_proper=realized, **data, **extra)


def first_degree(c, m):
    """Evaluate the three counts in the graph lemma, independently of blocks."""
    n = len(c)
    a = sum(all(x % m == 0 for x in row) for row in c)
    b = d = 0
    for i, j in combinations(range(n), 2):
        outside = {(c[i][k]+c[j][k]) % m for k in range(n) if k not in (i, j)}
        if len(outside) != 1:
            continue
        x = outside.pop()
        if x == 0 and c[i][j] % m:
            b += 1
        elif x and 3*x % m == 0 and not c[i][j] % m:
            d += 1
    if d:
        assert a+b+d <= 4
    return a, b, d


def nonzero_sign_example(p, q, copies, expected):
    """Two ternary weights +/-A and 'copies' variables of weight B.

    x_i and u_i have the same ternary weight. Only the x_i anticommute.
    The invariant cover is the sum of u_i*x_i^2+u_i^3 and pure y_j^3.
    """
    weights = [1]*p+[-1]*q
    size = 2*(p+q)
    c = [[0]*(size+copies) for _ in range(size+copies)]
    for i, j in combinations(range(p+q), 2):
        c[i][j] = c[j][i] = 3
    for i, value in enumerate(weights*2):
        for j in range(size, size+copies):
            c[i][j], c[j][i] = 2*value, -2*value
    assert all((2*c[i][k]+c[i+p+q][k]) % 6 == 0
               for i in range(p+q) for k in range(len(c)))
    assert all(3*x % 6 == 0 for row in c[p+q:] for x in row)
    assert first_degree(c, 6) == expected
    assert blocks(normalize(c, 6, True), 6) is None
    return c


def check_ternary():
    hist = Counter()
    for indices in product(range(3), repeat=10):
        c = [[0]*5 for _ in range(5)]
        for (i, j), x in zip(combinations(range(5), 2), indices):
            c[i][j], c[j][i] = x, (-x) % 3
        a, b, d = first_degree(c, 3)
        marked = blocks(c, 3) is not None
        unmarked = blocks(normalize(c, 3, False), 3) is not None
        assert marked == (a+b+d == 5)
        hist['marked'] += marked
        hist['unmarked'] += unmarked
        hist['exceptional'] += int(d > 0)
    assert hist['marked'] == 45 and hist['unmarked'] == 45*81
    print('Five variables, 59049 ternary matrices:', dict(hist))


def check_seven():
    from verify_diagonal_low import ZERO, count, fourths, mixed, ninths

    def cases():
        for p, q, r in [(1, 1, 0), (1, 1, 1), (2, 1, 0), (2, 1, 1)]:
            w = [(1, 0)]*p+[(0, 1)]*q+[(1, 1)]*r+[ZERO]*(7-p-q-r)
            for c in mixed(w, 2):
                yield c, 6
        for w in fourths():
            for c in mixed(w, 4):
                yield c, 12
        for c in ninths():
            yield c, 9

    hist = Counter()
    for c, m in cases():
        adjusted = normalize(c, m, False)
        form = blocks(adjusted, m)
        equality = count(c, m) == 21
        assert equality == (form is not None)
        if equality:
            assert form['sign_triangles'] == [[0, 1, 2]]
            assert criterion(c, m, False, [[2, 0, 1]])['realizable_if_proper']
            assert sum(first_degree(adjusted, m)) == 7
            if not form['ternary_cycles']:
                assert not criterion(c, m, False, [])['realizable_if_proper']
            hist[('success', len(form['zero_columns']))] += 1
        else:
            hist['excluded'] += 1
    assert hist == {'excluded': 19035, ('success', 4): 1, ('success', 1): 8}
    print('Seven variables, mixed and higher order tests:', dict(hist))


def check_other():
    # One 4-cycle has no excess of determinant relations, but the repeated
    # nonzero columns give isolated vertices, hence insufficient first degree.
    nonzero_sign_example(2, 2, 3, (0, 4, 0))
    # Balanced example with the right first dimension but too many minors.
    c = nonzero_sign_example(4, 7, 6, (0, 28, 0))
    assert all(sum(row) % 6 == 0 for row in c)
    assert not criterion(c, 6, False, [])['realizable_if_proper']

    # Two sign triples, a ternary 5-cycle, and six neutral columns.
    c = [[0]*17 for _ in range(17)]
    for b in (range(3), range(3, 6)):
        for i, j in combinations(b, 2):
            c[i][j] = c[j][i] = 3
    for i in range(5):
        for j in range(1, 5):
            c[6+i][6+(i+j) % 5] = 2 if j % 2 else 4
    assert first_degree(c, 6) == (6, 11, 0)
    for z in (0, 1, 2):
        outcome = criterion(c, 6, True, [[0, 1, 2], [3, 4, 5]][z:])
        assert outcome['realizable_if_proper'] == (z == 0)
        assert len(outcome['missing_products']) == z
    # Add a change of product arising from an inner character of the five-cycle.
    twisted = [[v+c[i][6]*2-c[j][6]*2 for j, v in enumerate(row)]
               for i, row in enumerate(c)]
    assert normalize(twisted, 6, False) == c
    assert not criterion(twisted, 6, True, [[0, 1, 2], [3, 4, 5]])['realizable_if_proper']
    print('OK: K_2,2, K_4,7, two sign triples, a 5-cycle and a change of product.')


def check_mixed_graphs():
    # A K_2,2 sign on four active vertices and a disjoint ternary cycle.
    # Row sums vanish; the sign shape is the obstruction.
    cases = 0
    for n in (15, 18, 21, 24, 30, 45):
        for denominator in (6, 12, 18, 30):
            a = denominator//2
            b = denominator//3
            raw = [[0]*n for _ in range(n)]
            for i in range(4):
                raw[i][(i+1) % 4] = raw[(i+1) % 4][i] = a
            for i in range(5):
                for j in range(1, 5):
                    raw[4+i][4+(i+j) % 5] = b if j % 2 else 2*b
            assert top_matches(raw, denominator)
            assert not sign_triangles(raw, denominator)
            for marked in (True, False):
                ans = criterion(raw, denominator, marked, [])
                assert not ans['matrix_condition']
                assert not ans['realizable_if_proper']
            # Replace the square by a triangle and apply a change of product.
            for i, j in product(range(4), repeat=2):
                raw[i][j] = a if i != j and i < 3 and j < 3 else 0
            shift = [row[5] for row in raw]
            twisted = [[(x+shift[j]-shift[i]) % denominator
                        for j, x in enumerate(row)] for i, row in enumerate(raw)]
            for products in ([], [[2, 0, 1]]):
                ans = criterion(twisted, denominator, False, products)
                assert ans['matrix_condition'] and ans['deformation_connected_if_proper']
                assert ans['realizable_if_proper'] == bool(products)
                assert ans['shift_numerator'] == [-x % denominator for x in shift]
                assert ans['shift_denominator'] == denominator
                assert not criterion(twisted, denominator, True, products)['realizable_if_proper']
            cases += 1
    print('Mixed graph obstructions and positive certificates:', cases)


def check_signs():
    for n, t in [(6, 1), (12, 2), (15, 3), (18, 4), (21, 3), (24, 6),
                 (27, 6), (30, 7)]:
        c = [[0]*n for _ in range(n)]
        triples = [list(range(3*i, 3*i+3)) for i in range(t)]
        for block in triples:
            for i, j in combinations(block, 2):
                c[i][j] = c[j][i] = 3
        assert binary_rank(c) == 2*t
        assert criterion(c, 6, False, triples)['realizable_if_proper']
        if n >= 4*t+2:
            result = criterion(c, 6, False, triples[1:])
            assert result['deformation_connected_if_proper']
            assert result['realizable_if_proper'] == (n == 6)
            if n == 6:
                assert result['special_cubic_discriminant'] == 14
            assert criterion(c, 6, True, triples[1:])['realizable_if_proper'] is False
        c[0][1] = c[1][0] = 0
        assert not criterion(c, 6, False, [])['deformation_connected_if_proper']
    for n in (12, 15, 18, 21):
        c = [[int(i < 4 and j < 4 and (i-j) % 2) for j in range(n)] for i in range(n)]
        assert not criterion(c, 2, False, [])['realizable_if_proper']
    # At 21 the Euler test with top homology works. Above that, the
    # Torelli argument for realizability alone does not decide connectivity.
    for n in (21, 24, 27, 30):
        cycle = [[int(i < 12 and j < 12 and (i - j) % 12 in (1, 11))
                  for j in range(n)] for i in range(n)]
        assert binary_rank(cycle) == 10 and sign_range(cycle) == (n == 21)
        result = criterion(cycle, 2, False, [])
        assert not result['realizable_if_proper']
        assert result['deformation_connected_if_proper'] is (False if n == 21 else None)
    print('OK: sign matrices, ranks and missing products in 6 to 30 variables.')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='JSON object with numerator, denominator, marked, triples')
    args = parser.parse_args()
    if args.input:
        print(json.dumps(criterion(**json.loads(args.input.read_text())), indent=2))
    else:
        check_signs()
        check_mixed_graphs()
        check_other()
        check_ternary()
        check_seven()


if __name__ == '__main__':
    main()
