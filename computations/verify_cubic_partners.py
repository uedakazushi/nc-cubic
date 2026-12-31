"""Independent finite checks for cubic-partners.tex; uses SymPy.

The binary check uses Gauss reduction, not a mass formula, for D=p or 3p
(square-free). The check of beta counts matrices in the proof of Theorem 3.1.
"""
from fractions import Fraction as F
from itertools import product
from math import factorial, isqrt

from sympy import Matrix, diag, eye, primerange

from cubic_marked_mass import P, beta, marked_mass, residue, weighted_bounds


def cartan(letter, n):
    A = 2*eye(n)
    m = n if letter == "A" else n-1
    for i in range(1, m):
        A[i, i-1] = A[i-1, i] = -1
    if letter != "A":
        j = n-3 if letter == "D" else 2
        A[j, n-1] = A[n-1, j] = -1
    return A


def check_cartan():
    # The kernel on the discriminant is the Weyl group in these examples.
    for n in range(1, 8):
        assert marked_mass(cartan("A", n), n)*factorial(n+1) == 1
    for n in range(4, 9):
        assert marked_mass(cartan("D", n), n)*2**(n-1)*factorial(n) == 1
    for n, order in enumerate([51840, 2903040, 696729600], 6):
        assert marked_mass(cartan("E", n), n)*order == 1
    # The even unimodular lattices of rank 16.
    w = 696729600
    assert marked_mass(eye(0), 16) == F(1, 2*w*w) + F(1, 2**15*factorial(16))
    # The same discriminant form after adding a hyperbolic plane or +/-E8.
    U = Matrix([[0, 1], [1, 0]])
    E = cartan("E", 8)
    for A in (P, 2*P, 4*P, diag(2, 2), diag(2, 6), 3*cartan("A", 3)):
        for B in (U, E, -E):
            assert marked_mass(diag(A, B), A.rows) == marked_mass(A, A.rows)
    print("Cartan masses: 15 root lattices, rank 16, 18 stabilizations")


def count_mod(G, p):
    """Direct enumeration of columns for E(Y)=0, halving diagonals first."""
    n = G.rows
    V = list(product(range(p), repeat=n))
    A = [[int(x) for x in row] for row in G.tolist()]

    def b(x, y):
        return sum(a*r*s for u, r in zip(A, x) for a, s in zip(u, y))

    norms = {x: b(x, x)//2 for x in V}
    pair = {(x, y): b(x, y) for x in V for y in V}
    columns = [[x for x in V if (x[i]+norms[x]) % p == 0] for i in range(n)]
    return sum(all((Y[i][j]+Y[j][i]+pair[Y[i], Y[j]]) % p == 0
                   for i in range(n) for j in range(i))
               for Y in product(*columns))


def check_local():
    trials = 0
    # Every binary reduction of rank <=4, including every radical type.
    for n in range(1, 5):
        for bits in product((0, 1), repeat=n*(n+1)//2):
            it = iter(bits)
            G = 4*eye(n)
            for i in range(n):
                G[i, i] += 2*next(it)
                for j in range(i):
                    G[i, j] = G[j, i] = next(it)
            assert count_mod(G, 2) == beta(2, *residue(G, 2))*2**(n*(n-1)//2)
            trials += 1
    for n in range(1, 4):
        for entries in product((2, 4, 6), repeat=n):
            G = diag(*entries)
            assert count_mod(G, 3) == beta(3, *residue(G, 3))*3**(n*(n-1)//2)
            trials += 1
    print("local factors:", trials, "reductions at 2 and 3")


def reduced_forms(D):
    """Reduced GL_2-classes for fundamental -D."""
    for a in range(1, isqrt(D//3)+1):
        for b in range(a+1):
            c, rem = divmod(D+b*b, 4*a)
            if rem == 0 and a <= c:
                yield a, b, c


def binary(D, long_possible):
    """Weighted all, short and long counts in a selected genus."""
    mass = short = long_ = F(0)
    for a, b, c in reduced_forms(D):
        if long_possible:
            # The 3-primary form must have value 2/3. The other local
            # sign is forced by the signature, since D=3p is fundamental.
            coeff = a if a % 3 else c
            if (D//3)*coeff % 3 != 1:
                continue
        assert not (a == b == c) and not (a == c and not b)
        order = 4 if b == 0 or b == a or a == c else 2
        # g_T=2 is not used. For D=p the two nonzero graphs each give
        # |O(q)|=2; for 3p the only graph is 0 and |O(q)|=4.
        scale = F(4, order)
        mass += scale
        # At norm <=6, |x|,|y| <= 2 by reduction (Gram eigenvalue >= a).
        for x, y in product(range(-2, 3), repeat=2):
            if x < 0 or (not x and y <= 0):
                continue
            v = a*x*x + b*x*y + c*y*y
            if v == 1:
                short += scale
            if (long_possible and v == 3 and
                    (2*a*x+b*y) % 3 == (2*c*y+b*x) % 3 == 0):
                long_ += scale
    return mass, short, long_


def check_binary():
    E = -cartan("E", 8)
    U = Matrix([[0, 1], [1, 0]])
    cases = 0
    for p in primerange(5, 170):
        if p % 4 == 1:
            G = diag(Matrix([[2, 1], [1, (1-p)//2]]), U, E, E)
            expected = binary(3*p, True)
        elif p % 12 == 7:
            G = diag(Matrix([[2, 1], [1, (1+p)//2]]), -P, E, E)
            expected = binary(p, False)
        else:
            continue
        lower, main, short, long_ = weighted_bounds(G)
        assert (main, short, long_) == expected, (p, (main, short, long_), expected)
        if p in (37, 101, 151):
            print("d =", abs(G.det()), "mass, short, long, lower:",
                  main, short, long_, lower)
        cases += 1
    print("binary genera:", cases)


def check_boundary():
    E = -cartan("E", 7)
    U = Matrix([[0, 1], [1, 0]])
    for a in (1, 2):
        T = 3**(2*a)*diag(U, U, E)
        assert marked_mass(diag(P, T), 11) == 0
    print("rank 11 length obstruction: scales 9 and 81")


if __name__ == "__main__":
    check_cartan()
    check_local()
    check_binary()
    check_boundary()
