"""Two calculations of Fano degrees and branch cycles; integer dimension checks."""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations
from math import comb, prod


def h(k, d):
    return comb(k+d-1, d)


def data(k, degrees):
    rows = [h(k, d) for d in degrees]
    m, r = divmod(sum(rows), k)
    assert not r
    alpha = sum(h(k+1, d-1) for d in degrees) - k - m
    assert alpha * k == sum(d*a for d, a in zip(degrees, rows)) - k*(k+m)
    return m, rows, alpha


def check_incidence():
    count, count_one, boundary = 0, 0, set()
    for k in range(2, 19):
        for s in range(1, 7):
            for ds in combinations_with_replacement(range(2, 13), s):
                if sum(h(k, d) for d in ds) % k:
                    continue
                m, _, _ = data(k, ds)
                if m < k+s-1 or ds == (2, 2) or (k, ds) == (2, (3,)):
                    continue
                assert m >= k+s
                count += 1
                for t in range(1, k):
                    c = t*(m-k+t)-sum(h(t, d) for d in ds)
                    j = k-t
                    assert c == k*m-sum(h(k-j, d) for d in ds)-j*(k+m-j)
                    assert c > 0
                    if c == 1:
                        count_one += 1
                        if t > 1:
                            boundary.add((k, t, m, ds))
    assert boundary == {(3, 2, 6, (2, 2, 2))}
    print("types, defect-one strata, defect-one with t>1:", count, count_one, boundary)


def weights(k, degrees):
    return [[tuple(I.count(i) for i in range(k))
             for I in combinations_with_replacement(range(k), d)] for d in degrees]


def coeff(k, degrees):
    m, rows, alpha = data(k, degrees)
    target = tuple(k+m-1-i for i in range(k))
    unit = {(0,)*k: 1}

    def mul(p, w):
        out = defaultdict(int)
        for a, v in p.items():
            for i, b in enumerate(w):
                if b and a[i] < target[i]:
                    e = a[:i]+(a[i]+1,)+a[i+1:]
                    out[e] += v*b
        return out

    def integral(p):
        value = 0
        for seq in permutations(range(k)):
            deg = tuple(t-k+1+i for t, i in zip(target, seq))
            sign = (-1)**sum(i > j for i, j in combinations(seq, 2))
            value += sign*p.get(deg, 0)
        return value

    p = unit
    partial = [{} for _ in degrees]
    for b, group in enumerate(weights(k, degrees)):
        for w in group:
            partial = [mul(q, w) for q in partial]
            for e, value in p.items():
                partial[b][e] += value
            p = mul(p, w)
    number = integral(p)
    extra = tuple(integral(mul(q, (1,)*k)) for q in partial)
    branch = tuple(number*a+alpha*b for a, b in zip(rows, extra))
    return number, extra, branch


def localization(k, degrees, step):
    m, rows, alpha = data(k, degrees)
    roots = [i**step for i in range(1, k+m+1)]
    number = 0
    extra = [0 for _ in degrees]
    for indices in combinations(roots, k):
        denominator = prod(i-j for i in indices for j in roots if j not in indices)
        value = Fraction(1, denominator)
        logs = []
        for d in degrees:
            factors = [sum(a) for a in combinations_with_replacement(indices, d)]
            value *= prod(factors)
            logs.append(sum(Fraction(1, a) for a in factors))
        number += value
        for i, log in enumerate(logs):
            extra[i] += value*sum(indices)*log
    assert number.denominator == 1 and all(v.denominator == 1 for v in extra)
    branch = tuple(number*a+alpha*b for a, b in zip(rows, extra))
    return int(number), tuple(map(int, extra)), tuple(map(int, branch))


def examples():
    for k, ds, expected in [
            (1, (2,), 2), (2, (5,), 2875), (2, (2, 3, 2), 720),
            (2, (2, 4), 1280), (2, (3, 3), 1053), (2, (2, 2, 2, 2), 512),
            (3, (2, 2, 2), 1024), (4, (3,), 321489)]:
        result = coeff(k, ds)
        assert result[0] == expected
        assert result == localization(k, ds, 1) == localization(k, ds, 2)
        assert all(x % 2 == 0 for x in result[2])
        print("k, degrees, number, corrections, pushforward:", k, ds, *result)


def left_null(matrix, prime):
    """Find a generator of the left kernel if it has dimension exactly one."""
    a = [list(x) for x in zip(*matrix)]
    n = len(a)
    free = set(range(n))
    r = 0
    for i in range(n):
        chosen = next((j for j in range(r, n) if a[j][i] % prime), None)
        if chosen is None:
            continue
        a[chosen], a[r] = a[r], a[chosen]
        c = pow(a[r][i], -1, prime)
        a[r] = [c*x % prime for x in a[r]]
        for j in range(n):
            if j != r:
                b = a[j][i]
                a[j] = [(x-b*y) % prime for x, y in zip(a[j], a[r])]
        free.remove(i)
        r += 1
    if len(free) != 1:
        return None
    i = free.pop()
    v = [0]*n
    v[i] = 1
    for row in a[:r]:
        j = next(j for j, b in enumerate(row) if b)
        v[j] = -row[i] % prime
    assert all(sum(x*y for x, y in zip(v, col)) % prime == 0 for col in zip(*matrix))
    return v


def tangent(k, ds, prime):
    # Fix the first k entries of the kernel vector to x_0,...,x_{k-1},
    # the remaining entries to zero. Use Koszul relations on the variables.
    m, _, _ = data(k, ds)
    assert m == k+len(ds)
    n = k*m
    state = 143
    def choose():
        nonlocal state
        state = (1664525*state+1013904223) % 2**32
        return (state//65536) % prime

    def monomials(d):
        return combinations_with_replacement(range(k), d)

    for attempt in range(1, 501):
        matrix = []
        blocks = []
        for d in ds:
            forms = [defaultdict(int) for _ in range(m)]
            for i, j in combinations(range(k), 2):
                for a in monomials(d-2):
                    c = choose()
                    forms[i][tuple(sorted(a+(j,)))] += c
                    forms[j][tuple(sorted(a+(i,)))] -= c
            for form in forms[k:]:
                for a in monomials(d-1):
                    form[a] = choose()
            blocks.append({a: len(matrix)+t for t, a in enumerate(monomials(d))})
            for a in monomials(d):
                row = []
                for form in forms:
                    for i in range(k):
                        if i in a:
                            pos = a.index(i)
                            row.append(form[a[:pos]+a[pos+1:]])
                        else:
                            row.append(0)
                assert sum(row[i*k+i] for i in range(k)) == 0
                matrix.append(row)
        assert len(matrix) == n
        v = left_null(matrix, prime)
        if v is None:
            continue
        # A singularity along the plane forces the left kernel to be a
        # point evaluation times scalars. All two-row minors would vanish.
        derivatives = [[v[block[tuple(sorted(a+(i,)))]] for i in range(k)]
                       for d, block in zip(ds, blocks) for a in monomials(d-1)]
        if not any((r[i]*s[j]-r[j]*s[i]) % prime for r, s in combinations(derivatives, 2)
                   for i, j in combinations(range(k), 2)):
            continue
        # Any monomial in a nonzero position gives a nonzero obstruction
        # by replacing its first two x-variables by the corresponding z's.
        print("tangent", k, ds, "prime", prime, "trial", attempt, "rank", n-1,
              "second order row", next(j for j, b in enumerate(v) if b))
        return
    raise AssertionError("no witness")


if __name__ == "__main__":
    check_incidence()
    examples()
    for count, degrees in [(2, (5,)), (2, (2, 4)), (2, (3, 3)), (2, (2, 2, 3)),
                           (2, (2,)*4), (3, (2,)*3), (4, (3,))]:
        for characteristic in (2, 101):
            tangent(count, degrees, characteristic)
