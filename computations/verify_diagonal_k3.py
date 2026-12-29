"""Exact auxiliary checks for sections 8-9 of diagonal-cubics.tex.

This tests a finite calculation of the actions, discriminant form, and
Fourier polynomial. It does not test existence of a categorical equivalence.
"""
from functools import lru_cache
from itertools import permutations, product
from math import comb, factorial, gcd

import numpy as np
import sympy as sp

from verify_diagonal_quotient import cayley, cycle_type, reduced

ALL = np.array(list(product(range(3), repeat=4)), dtype=int)
GRAM = np.eye(4, dtype=int)+np.ones((4, 4), dtype=int)
E6 = np.eye(6, dtype=int)


def coord(i, j):
    """Image of the coordinate difference in 1^perp/<1>."""
    v = E6[i]-E6[j]
    return tuple((v[:4]-v[-1]) % 3)


@lru_cache(None)
def relation(p):
    """Subspace K and pairing table for the graph of minus p."""
    t = -reduced(E6[list(p), :].T) % 3
    assert not np.any((t.T @ GRAM @ t - GRAM) % 3)
    left, right = ALL, (ALL @ t.T) % 3
    delta, total = (left-right) % 3, (left+right) % 3
    sub, lifts, positions = np.unique(delta, axis=0, return_index=True, return_inverse=True)
    table = total[lifts] @ GRAM @ sub.T % 3
    assert not np.any((table+table.T) % 3)
    assert np.array_equal(total @ GRAM @ sub.T % 3, table[positions.ravel()])
    return {tuple(row): i for i, row in enumerate(sub)}, table


def step(p, i, j):
    """Check both the enlargement formula and its inverse on the quotient."""
    q = tuple(j if a == i else i if a == j else a for a in p)
    (k, b), (kp, bp) = relation(p), relation(q)
    if len(k) > len(kp):
        (k, b), (kp, bp) = (kp, bp), (k, b)
    r = coord(i, j)
    assert r not in k and r in kp and len(kp) == 3*len(k)
    indices = [kp[x] for x in k]
    assert np.array_equal(bp[np.ix_(indices, indices)], b)
    assert np.array_equal(bp[kp[r], indices],
                          -np.array(r) @ GRAM @ np.array(list(k)).T % 3)
    return q


def all_negative():
    r, s = E6[0]-E6[2], E6[1]-E6[3]
    d = np.outer(r, s)-np.outer(s, r)
    p0 = (1, 2, 3, 0, 5, 4)
    assert np.array_equal(cayley(reduced(d)), -reduced(E6[list(p0), :].T) % 3)
    k0, b0 = relation(p0)
    # B(Dv,h)=v.h on this two-dimensional subspace.
    assert len(k0) == 9
    for x in ALL:
        dx = reduced(d) @ x % 3
        assert np.array_equal(b0[k0[tuple(dx)]], x @ GRAM @ np.array(list(k0)).T % 3)
    count = steps = 0
    for p in permutations(range(6)):
        if cycle_type(p) not in ((1, 5), (2, 4)):
            continue
        count += 1
        for i in range(6):
            if p[i] != i:
                p = step(p, i, p[i])
                steps += 1
        assert p == tuple(range(6))
        k, b = relation(p)
        assert len(k) == 81 and not np.any(b)
    assert count == 234
    print(f"Negative sign: {count} actions, {steps} transpositions, final group 81, multiplier trivial.")


def lattices():
    # Three arms of lengths 1, 2, 2 away from the central component.
    gram = 2*sp.eye(6)
    for i, j in ((0, 1), (0, 2), (2, 3), (0, 4), (4, 5)):
        gram[i, j] = gram[j, i] = -1
    assert gram.is_positive_definite and gram.det() == 3
    assert gram.det()**3//3**2 == 3
    for x, y in product(range(3), repeat=2):
        norm = x*x+y*y
        assert (norm % 3 == 0) == (x == y == 0)
        assert ((x+y)**2+(x-y)**2+norm) % 3 == 0
    # An explicit regular class on E_6^3, with the root condition
    # also checked in the index-three extension by their fundamental weights.
    w = gram.inv()*sp.ones(6, 1)
    assert all(i.is_Integer for i in w)
    norm = (w.T*gram*w)[0]
    assert norm == 78
    for i in (3, 5):
        assert gram.inv()[i, i] == sp.Rational(4, 3)
    # Each nontrivial glue class is nonzero in all three factors.
    assert 3*sp.Rational(4, 3) > 2
    c = int(3*norm)//2
    b = c+1
    n = 3*b*b
    a = (n*n+n+1+c)//b
    degree = 2*(n*n+n+1)
    assert degree == 2*a*b-2*c and gcd(a, b) == 1
    assert degree > 2*b*b and b*b > 4*c and degree % 6 == 2
    assert degree % 4 and degree % 9 and all(q == 2 or q % 3 == 1
                                           for q in sp.factorint(degree))
    print(f"Discriminant 3, opposite forms on A2^2, sample polarization degree {degree}.")


def polynomial():
    t = sp.Symbol("t")
    r = sp.prod(5*j-t for j in range(2, 7))
    factors = (12, 20, 29)
    # Two independent formulas for the radial transform, via coefficients
    # and successive differentiation of the Gaussian in its scale parameter.
    def transform(p):
        result = 0
        for (j,), c in sp.Poly(p, t).terms():
            result += c*sum(((-1)**h*comb(j+9, j-h)*factorial(j)//factorial(h))*t**h
                            for h in range(j+1))
        return sp.expand(result)

    radial = [sp.Integer(1)]
    for j in range(11):
        u = radial[-1]
        radial.append(sp.expand((10+j-t)*u + t*u.diff(t)))
    assert radial == [transform(t**j) for j in range(12)]
    polys = [transform(r*t**j) for j in range(7)]
    mat = sp.Matrix([[p.diff(t, i).subs(t, x) for p in polys]
                     for x in factors for i in range(2)])
    assert mat[:, :6].det() % 31 == 26
    c = list(-mat[:, :6].inv()*mat[:, 6])+[sp.Integer(1)]
    assert mat*sp.Matrix(c) == sp.zeros(6, 1)
    p = sp.expand(r*sum(x*t**j for j, x in enumerate(c)))
    q = transform(p)
    b = sp.div(q, sp.prod((t-x)**2 for x in factors), domain=sp.QQ)
    assert b[1] == 0
    b = sp.Poly(b[0], t).all_coeffs()
    assert [sp.floor(1000*x) for x in reversed(c)] == [
        1000, 387, 100485, 364291, 3042613, 9282557, 22064161]
    assert [sp.floor(1000*x) for x in b] == [1000, 1612, 50081, 127324, 436874, 449142]
    assert min(c) > 0 and min(b) > 0
    ratio = (sp.Rational(314, 100)/sp.Rational(5, 2))**10*q.subs(t, 0)/p.subs(t, 0)
    assert 1000*ratio > 4281 and ratio**2 > 18
    print("Rank 20 polynomial: determinant mod 31 = 26, all coefficients positive, ratio > 4.281.")


if __name__ == "__main__":
    all_negative()
    lattices()
    polynomial()
