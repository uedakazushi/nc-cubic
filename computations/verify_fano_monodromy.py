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
            (3, (2, 2, 2), 1024), (4, (3,), 321489)]:
        result = coeff(k, ds)
        assert result[0] == expected
        assert result == localization(k, ds, 1) == localization(k, ds, 2)
        assert all(x % 2 == 0 for x in result[2])
        print("k, degrees, number, corrections, pushforward:", k, ds, *result)


if __name__ == "__main__":
    check_incidence()
    examples()
