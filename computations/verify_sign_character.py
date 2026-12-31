"""Exact checks of the binary character argument in Section 30.

This enumerates labelled graphs without assuming existence of a smooth
cubic with the given action. The universal identities hold before imposing smoothness.
"""
from argparse import ArgumentParser
from itertools import combinations
from math import comb


def even_graphs(n):
    """Choose edges off the last vertex and then force all degree parities."""
    edges = list(combinations(range(n - 1), 2))
    for mask in range(1 << len(edges)):
        rows = [0] * n
        for b, (i, j) in enumerate(edges):
            if mask & (1 << b):
                rows[i] |= 1 << j
                rows[j] |= 1 << i
        for i in range(n - 1):
            if rows[i].bit_count() % 2:
                rows[i] |= 1 << (n - 1)
                rows[-1] |= 1 << i
        yield rows


def pair(x, g):
    return -1 if (x & g).bit_count() % 2 else 1


def check(rows):
    n = len(rows)
    size = 1 << n
    image = [0] * size
    representatives = {}
    for x in range(size):
        if x:
            image[x] = image[x & (x - 1)] ^ rows[(x & -x).bit_length() - 1]
        representatives.setdefault(image[x], x)
    order = len(representatives)

    # First take the h sum at each g=Ax. B(g,h)=x.h, D(g,h)=(x+g).h.
    # Scale by 4^n throughout. Compare with the subset formula before
    # evaluating the Fourier transform.
    pieces = {}
    for g, x in representatives.items():
        pieces[g] = (size // order) * sum(
            pair(x ^ g, h) << (n - (g | h).bit_count()) for h in representatives
        )
    independent = dict.fromkeys(pieces, 0)
    for t, g in enumerate(image):
        if not t & g:
            independent[g] += 3 ** t.bit_count() << g.bit_count()
    assert independent == pieces
    values = {a: sum(pair(x, g) * p for g, p in pieces.items())
              for a, x in representatives.items()}
    assert sum(values.values()) == sum(1 << (2 * n - h.bit_count())
                                       for h in representatives)
    for a, q in values.items():
        assert q > 0 and (a == 0 or q < values[0])
        # u(A_i) is precisely the i-th bit of a=Ax.
        assert (q - size ** 2 * (1 + 3 * a.bit_count())) % 9 == 0
    for a in rows:
        assert 5 * values[a] >= values[0]

    # Indicator test for a disjoint union of triangles and isolated vertices.
    triangles = all(not row or (
        row.bit_count() == 2 and all(rows[j] ^ row == (1 << i | 1 << j)
                                      for j in range(n) if row & (1 << j)))
                    for i, row in enumerate(rows))
    if triangles:
        assert all(q == 1 << (2 * n - a.bit_count()) for a, q in values.items())
    return values[0] == size ** 2, triangles, len(values)


def check_parity(n):
    """Inverse Fourier coefficients for all alternating matrices, no row condition."""
    count = bad = 0
    edges = list(combinations(range(n), 2))
    for mask in range(1 << len(edges)):
        rows = [0] * n
        for b, (i, j) in enumerate(edges):
            if mask & (1 << b):
                rows[i] |= 1 << j
                rows[j] |= 1 << i
        even = all(row.bit_count() % 2 == 0 for row in rows)
        image = [0] * (1 << n)
        representatives = {0: 0}
        for x in range(1, 1 << n):
            image[x] = image[x & (x - 1)] ^ rows[(x & -x).bit_length() - 1]
            representatives.setdefault(image[x], x)
        negative = False
        for g, x in representatives.items():
            if not g.bit_count() % 2:
                continue
            if any(h and h != g and h & g == h for h in representatives):
                continue
            term = sum(pair(x, h) * (-1) ** (g | h).bit_count()
                       * (1 << (n - (g | h).bit_count())) for h in representatives)
            assert term < 0
            negative = True
        assert negative == (not even)
        count += 1
        bad += int(negative)
    print(f"n={n} all graphs={count} odd row with negative coefficient={bad}",
          flush=True)


def check_cycles():
    for n in range(3, 13):
        rows = [(1 << ((i + 1) % n)) | (1 << ((i - 1) % n)) for i in range(n)]
        radical = [x for x in range(1 << n)
                   if all(pair(x, row ^ (1 << i)) == 1 for i, row in enumerate(rows))]
        assert len(radical) == (4 if n % 3 == 0 else 1)
        if n % 3 == 0:
            m = n // 3
            direct = sum(1 << (n - (g | h).bit_count())
                         for g in radical for h in radical)
            assert direct == (1 << n) + 9 * (1 << m) + 6
            assert (direct == (4 << n)) == (n == 3)


def check_cubic():
    # Hilbert traces selected at degrees divisible by three.
    for k in range(3, 31):
        n = 3 * k
        for d in range(n // 2 + 1):
            value = sum(comb(n - 2 * d, a) * comb(d, b)
                        for a in range(n - 2 * d + 1) for b in range(d + 1)
                        if (a + 2 * b) % 3 == 0)
            assert 3 * value == (1 << (n - d)) + 2 * (-1) ** (k + d)
            trace = 2 + (-1) ** k * value
            assert 3 * trace - 8 == (-1) ** n * (1 << (n - d)) + 2 * ((-1) ** d - 1)
    for s in range(2, 101):
        p = sum(comb(s, j) << (s - j) for j in range(0, s + 1, 2))
        tree = sum(comb(s - 1, j) << (s - j - j % 2) for j in range(s))
        assert p == tree == (3 ** s + 1) // 2
        assert (2 * 3 ** (s - 1) - p) >= 1 << (s - 2)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--max-n", type=int, choices=range(3, 8), default=7)
    opt = parser.parse_args()
    check_cycles()
    check_cubic()
    for n in range(3, min(opt.max_n, 6) + 1):
        check_parity(n)
    for n in range(3, opt.max_n + 1):
        graphs = hits = chars = 0
        for rows in even_graphs(n):
            hit, triangles, count = check(rows)
            assert hit == triangles
            graphs += 1
            hits += hit
            chars += count
        print(f"n={n} even graphs={graphs} characters={chars} Q0=1 cases={hits}",
              flush=True)
    print("Two formulas, character bounds, congruences, cycles and cubic traces agree.")
