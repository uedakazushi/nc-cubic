"""Finite checks for the two multiplicities in the effective action argument.

Only the necessary conditions from the alternating form and smoothness are
used.  In particular the test does not assume a classification of odd groups.
"""
from itertools import combinations, combinations_with_replacement, product
from math import comb


def outside(n, size):
    """All possible restrictions (d,tau) to the n coordinates off the support."""
    if size == 4:
        for i in range(n):
            yield tuple(int(j == i) for j in range(n)), (0,)*n
    for q in combinations(range(n), 6-size):
        d = tuple(-int(j in q) for j in range(n))
        for values in product((-1, 1), repeat=len(q)):
            t = [0]*n
            for j, val in zip(q, values):
                t[j] = val
            yield d, tuple(t)


def compatible(u, v):
    d, t = u
    e, w = v
    return d != e and sum((a-b)*(x-y) for a, b, x, y
                          in zip(d, e, t, w)) % 3 == 0


def test_support():
    # Check the two-term argument for all pairs of restrictions, including
    # sign choices, then compute maximal sets independently for small n.
    for size in (4, 5, 6):
        pts = list(outside(11, size))
        for u, v in product(pts, repeat=2):
            if not compatible(u, v):
                continue
            d, t = u
            e, w = v
            if size == 5:
                assert sum(t) == -sum(w)
            if not any(t):
                if sum(w) == 0:
                    assert not any(w[i] for i in range(11) if d[i])
                else:
                    assert any(w[i] for i in range(11) if d[i])
            elif not any(w):
                continue
            elif sum(t) == 0 == sum(w):
                assert all(x*y <= 0 for x, y in zip(t, w))
            elif sum(t) and sum(w):
                assert sum(t) == -sum(w)
            elif sum(t):
                assert sum(x*y for x, y in zip(t, w)) == 1
        for n in range(5, 9):
            rows = list(outside(n, size))
            nbr = [sum(1 << j for j, v in enumerate(rows)
                       if j > i and compatible(u, v))
                   for i, u in enumerate(rows)]
            result = 0

            def visit(nxt, k):
                nonlocal result
                result = max(result, k)
                while k+nxt.bit_count() > result:
                    bit = nxt & -nxt
                    nxt ^= bit
                    visit(nxt & nbr[bit.bit_length()-1], k+1)

            visit((1 << len(rows))-1, 0)
            assert result >= {4: n, 5: 2, 6: 1}[size]
            assert result <= {4: max(n, 6), 5: 2, 6: 1}[size]
            print("outside", n, "support", size, "maximum", result)


def sign_representations(n, r):
    """All multiplicity vectors with nonnegative traces, no faithfulness test."""
    order = 1 << r
    for b in range(1, n+1):
        m = [b]
        traces = [b]*order

        def gen(i, left, t):
            if i == order:
                if left == 0:
                    yield tuple(m)
                return
            for j in range(max(0, left-(order-1-i)*b), min(left, b)+1):
                u = [x-j if (i & h).bit_count() % 2 else x+j
                     for h, x in enumerate(t)]
                if min(u) < -(left-j):
                    continue
                m.append(j)
                yield from gen(i+1, left-j, u)
                m.pop()

        yield from gen(1, n-b, traces)


def test_geometric(n, r):
    order = 1 << r
    count, worst = 0, n**3
    for m in sign_representations(n, r):
        count += 1
        b = m[0]
        assert b >= 2
        # Cubic monomials, then subtract linear multiples of partials.
        c = [0]*order
        for i, j, k in combinations_with_replacement(range(order), 3):
            if i == k:
                term = comb(m[i]+2, 3)
            elif i == j:
                term = comb(m[i]+1, 2)*m[k]
            elif j == k:
                term = m[i]*comb(m[j]+1, 2)
            else:
                term = m[i]*m[j]*m[k]
            c[i ^ j ^ k] += term
        for i, j in product(range(order), repeat=2):
            c[i ^ j] -= m[i]*m[j]
        assert sum(c) == comb(n, 3)
        for v in range(1, order):
            a = m[v]
            if a == 0:
                continue
            bound = b*(b-3)*a//2 + comb(a+2, 3)
            bound += a*sum(comb(m[i]+1, 2) for i in range(1, order) if i != v)
            assert c[v] >= bound >= n-3
            worst = min(worst, c[v])
    print("geometric", n, r, "lists", count, "minimum", worst)


if __name__ == "__main__":
    test_support()
    for dim in (15, 18):
        for rank in (1, 2, 3):
            test_geometric(dim, rank)
    for n in range(15, 301, 3):
        assert (comb(n, 3)-comb(n-2, 3)-(n-2))//2 == comb(n-2, 2)
        assert comb(n-2, 2) > n-4+comb(n-4, 2)
    print("OK")
