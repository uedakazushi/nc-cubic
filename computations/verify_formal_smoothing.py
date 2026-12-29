"""Finite identities for the formal normal form and its two algebraization tests.

These checks use exact rational coefficients. They are not a descent or an
algebraization proof. The infinite-order arguments are in sections 10 and 11.
"""
from fractions import Fraction
from math import comb, factorial, gcd

import sympy as sp


def product(a, b, n):
    c = {}
    for i, u in a.items():
        for j, v in b.items():
            if i+j <= n:
                c[i+j] = c.get(i+j, 0) + u*v
    return {i: x for i, x in c.items() if x}


def power(a, k, n):
    out = {0: 1}
    while k:
        if k % 2:
            out = product(out, a, n)
        k //= 2
        if k:
            a = product(a, a, n)
    return out


def add(*ps):
    out = {}
    for p in ps:
        for i, a in p.items():
            out[i] = out.get(i, 0) + a
    return {i: x for i, x in out.items() if x}


def root(unit, m, n):
    assert unit[0] == 1
    delta = add(unit, {0: -1})
    term = {0: Fraction(1)}
    out = term
    j = 0
    while term:
        term = product(term, delta, n)
        factor = (Fraction(1, m) - j) / (j+1)
        term = {k: x*factor for k, x in term.items() if x*factor}
        out = add(out, term)
        j += 1
    return out


def normal_form():
    for m in range(1, 301):
        if gcd(m, 300) != 1:
            continue
        assert {2*j % (2*m) for j in range(m)} == {2*j % (2*m) for j in range(0, 2*m, 2)}
        # Every sign class of a 2m-th root has a unique m-th root in it.
        assert all(sum((j+k) % 2 == 0 for k in (0, m)) == 1 for j in range(2*m))
    for m in (1, 7, 11, 43, 301):
        n = 26
        for u in [{0: 1, 2: 3, 4: -5, 12: 7}, {0: 1, 6: 1, 22: -2}]:
            r = root(u, m, n)
            assert power(r, m, n) == u and all(k % 2 == 0 for k in r)
            # The factor needed when the base point moves from b to b'.
            d = {0: 1, 2: -2, 14: 1}
            r = root(product(d, root(u, -1, n), n), m, n)
            assert product(u, power(r, m, n), n) == d
    print("Signs and roots mod 300; even units and the change of projection through order 26.")


def algebraic_branches():
    S, Y, Z = sp.symbols("S Y Z")
    for d in (3, 4, 7, 11):
        form = Y*Z**(d-1) + Y**d - S**d
        # Check the entire projective curve, including the line at infinity.
        gradient = [form.diff(v) for v in (S, Y, Z)]
        for v in (S, Y, Z):
            ideal = sp.groebner([*gradient, v-1], S, Y, Z, domain=sp.QQ)
            assert ideal.contains(sp.S.One)
        assert form.diff(Y).subs({Y: 0, S: 0, Z: 1}) == 1
        # Revert Y+Y^d=S^d by Lagrange inversion.
        size = 18
        branch = {d*((d-1)*j+1): Fraction((-1)**j*comb(d*j, j), (d-1)*j+1)
                  for j in range(size)}
        n = d*((d-1)*size+1) - 1
        assert add(branch, power(branch, d, n)) == {d: 1}
        for m in (1, 7):
            series = {2*m*i: c for i, c in branch.items()}
            assert add(series, power(series, d, 2*m*n)) == {2*m*d: 1}
    print("Smooth plane curves d=3,4,7,11 and 18 terms of each algebraic branch.")


def gap_comparison():
    for m in (1, 7, 43):
        for dx in (5, 50, 500):
            for dy in (1, 2, 5, 12):
                l = max(dy + 2, 8)
                assert dx + 2*m*(1+factorial(l))*dy < 2*m*(1+factorial(l+1))
    print("The gap estimate in the finite sample is strict.")


if __name__ == "__main__":
    normal_form()
    algebraic_branches()
    gap_comparison()
