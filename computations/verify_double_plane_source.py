"""Compare the lattice used in the paper and in C++ with the elliptic model.

Basis and components follow Garbagnati--Sarti, arXiv:0801.3992v2,
Propositions 4.1 and 4.3(2). Uses only the Python standard library.
"""
from ast import literal_eval
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def product(v, w, gram):
    return sum(x*y*g for x, row in zip(v, gram) for y, g in zip(w, row))


def gram_from_sections():
    # F,s,t_1,u_1, followed by the three simple components in each I4 fiber.
    # These 22 classes have relations. Their pairings still give the
    # integral Gram matrix on the twelve specified linear combinations.
    pairing = [[0]*22 for _ in range(22)]
    for i in (1, 2, 3):
        pairing[i][i] = -2
        pairing[i][0] = pairing[0][i] = 1
    for j, (t, u) in enumerate(zip([1, 1, 1, 1, 2, 0], [2, 0, 3, 1, 1, 1])):
        start = 3+3*j
        for i in (1, 2, 3):
            a = start+i
            pairing[a][a] = -2
            if i != 1:
                pairing[a][a-1] = pairing[a-1][a] = 1
            for b, index in ((2, t), (3, u)):
                if i == index:
                    pairing[b][a] = pairing[a][b] = 1

    # Each triple lists the coefficients on C_1,C_2,C_3 of that fiber.
    z, x, y = (0, 0, 0), (1, 0, 0), (-1, 0, 0)
    a, b, c = (1, 1, 0), (-1, -1, 0), (1, 0, -1)
    p, q = (1, 2, 1), (1, 1, 1)
    w = [
        [0, 0, -2, 2, *y, *y, -1, 0, 1, *z, *x, *x],
        [1, 0, 0, 0, -1, -2, -1, *z, *z, *z, *z, *z],
        [0, 0, 0, 0, *z, *c, *z, *z, *z, *z],
        [0, 0, 0, 0, *b, *a, *z, *z, *z, *z],
        [-3, -2, 0, 2, *p, *z, *q, *q, *x, *x],
        [1, 0, 0, 0, *b, *z, *b, *z, *z, *z],
        [0, 0, 0, 0, *z, *z, *z, *c, *z, *z],
        [0, 0, 0, 0, *b, *z, *z, 0, 1, 1, *z, *z],
        [0, 0, 0, 0, *z, *z, *z, *z, *c, *z],
        [0, 0, 0, 0, *b, *z, *z, *z, *a, *z],
        [0, 0, 0, 0, *z, *z, *z, *z, *z, *c],
        [0, 0, 0, 0, *b, *z, *z, *z, *z, *a],
    ]
    assert all(len(v) == 22 for v in w)
    return [[-product(v, u, pairing) for v in w] for u in w]


def check_sources(gram):
    cpp = (ROOT / 'computations/verify_double_plane_lattice.cpp').read_text()
    data = cpp.split('constexpr Matrix Q = {{', 1)[1].split('}};', 1)[0]
    assert literal_eval('['+data.replace('{', '[').replace('}', ']')+']') == gram

    paper = (ROOT / 'papers/sections/double_plane_cubic.tex').read_text()
    table = paper.split(r'\begin{array}{c|rrrrrrrrrrr}', 1)[1].split(r'\end{array}', 1)[0]
    rows = table.split(r'\hline', 1)[1].strip().splitlines()
    assert len(rows) == 11
    for i, row in enumerate(rows, 1):
        cells = row.strip().rstrip('\\').split('&')
        assert int(cells[0]) == i and len(cells) == 12
        assert not any(entry.strip() for entry in cells[1:i])
        assert [int(entry) for entry in cells[i:]] == gram[i-1][i:]


def check_intersections(gram):
    # An example where merely checking v^2=-18 would fail.
    v = [1, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0]
    w = [1, 0, 0, 0, -1, 0, 0, 0, 0, 0, 0, 0]
    assert (product(v, v, gram), product(v, w, gram), product(w, w, gram)) == (18, 11, 8)
    # For v perpendicular to the square-two class h, H=4h+v.
    # Hodge index gives the following degrees k=h.D for the three tests.
    for square, degrees, expected in [
            (-2, [0], [1, 2]), (0, range(1, 6), [1, 2, 3, 4, 5]), (4, [8], [4, 5])]:
        # 7k^2 - 8jk + j^2 + 18 D^2 is increasing for k >= 10.
        ks = [k for k in range(1, 11) if any(
            (4*k-j)**2 <= 9*(k*k-2*square) for j in degrees)]
        assert ks == expected
    # Values forced by the two kinds of roots of the cubic lattice.
    for b, ts in [(1, [0, 1, 2, 3]), (3, [-5, -2, 1, 4])]:
        assert [t for t in range(-6, 7) if 3*t*t <= 28*b
                and (t >= 0 if b == 1 else t % 3 == 1)] == ts
    for t, degree, square in [(-5, 13, 12), (-2, 8, 4), (1, 3, 0), (4, -2, 0)]:
        assert 14-3*degree == 5*t
        assert 14-6*degree+9*square == 2*t*t-6


if __name__ == '__main__':
    matrix = gram_from_sections()
    check_sources(matrix)
    check_intersections(matrix)
    print('Elliptic sections, paper and C++ agree. Degree and root tests: OK.')
