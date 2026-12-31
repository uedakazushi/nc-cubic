"""Direct tangent calculation for Veronese presentations, without Koszul reduction.

All equations come from sorting products of two degree-d monomials. A rank
modulo a prime supplies a lower bound in characteristic zero. The coordinate
directions supply the opposite bound in the rigid examples.
"""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations_with_replacement
from math import comb

PRIME = 1009


class Echelon:
    def __init__(self):
        self.pivots = {}

    def insert(self, row):
        while row:
            k = min(row)
            a = row[k] % PRIME
            if not a:
                del row[k]
                continue
            if k not in self.pivots:
                inv = pow(a, -1, PRIME)
                self.pivots[k] = {j: (b * inv) % PRIME for j, b in row.items()
                                  if b % PRIME}
                return
            for j, b in self.pivots[k].items():
                row[j] = (row.get(j, 0) - a * b) % PRIME
            del row[k]


def check(n, d, blocks, expected_tangent, expected_derivations):
    """Use Fermat variables and disjoint ternary blocks x_i^2=2*x_j*x_k."""
    assert blocks == 0 or (d == 3 and 3 * blocks <= n)

    @cache
    def reduce_term(term):
        # Each block has basis the squarefree monomials. A double with
        # another index vanishes by 1-2**3 != 0. A cube is 2*x*y*z.
        c = 1
        result = []
        for j in range(blocks):
            group = range(3 * j, 3 * j + 3)
            part = [x for x in term if x in group]
            if len(part) > 3:
                return 0, ()
            if len(set(part)) == len(part):
                result.extend(part)
            elif len(set(part)) == 1:
                c *= 2
                result.extend(x for x in group if len(part) == 3 or x != part[0])
            else:
                return 0, ()
        rest = [x for x in term if x >= 3 * blocks]
        if any(k > d - 2 for k in Counter(rest).values()):
            return 0, ()
        return c, tuple(result + rest)

    monomials = list(combinations_with_replacement(range(n), d))
    basis = [t for t in monomials if reduce_term(t) == (1, t)]
    h = len(basis)
    assert h == comb(n + d - 1, d) - n**2
    products = {}
    for u in monomials:
        products[u] = []
        for k, v in enumerate(basis):
            c, w = reduce_term(tuple(sorted(u + v)))
            if c:
                products[u].append((k, c, w))

    def compute(derivation):
        # If we vary the projection, all its columns are independent.
        # For a derivation, a column is the image of the reduced input.
        if derivation:
            columns = {t: i * h for i, t in enumerate(basis)}
            source = {m: (c, columns.get(t, 0)) for m in monomials
                      for c, t in [reduce_term(m)]}
        else:
            source = {t: (1, i * h) for i, t in enumerate(monomials)}

        def contributions(x, y):
            factor, base = source[x]
            if factor:
                for index, coefficient, product in products[y]:
                    yield product, base + index, factor * coefficient

        matrix = Echelon()
        first = {}
        for u, v in combinations_with_replacement(monomials, 2):
            key = tuple(sorted(u + v))
            if key not in first:
                first[key] = u, v
                continue
            r, s = first[key]
            rows = defaultdict(dict)
            for i, j, sign in [(u, v, 1), (v, u, 1), (r, s, -1), (s, r, -1)]:
                for product, column, coeff in contributions(i, j):
                    row = rows[product]
                    row[column] = row.get(column, 0) + sign * coeff
            for row in rows.values():
                matrix.insert(row)
        count = h * (h if derivation else len(monomials))
        return count - len(matrix.pivots)

    tangent, derivations = compute(False), compute(True)
    print(f"N={n} d={d} Hesse={blocks} h={h} "
          f"tangent={tangent} Der0={derivations}", flush=True)
    if expected_tangent is not None:
        assert tangent == expected_tangent
    assert derivations == expected_derivations
    return tangent


if __name__ == "__main__":
    print(f"Sparse elimination modulo {PRIME}")
    # The small-socle exception has a nondegenerate symmetric form on B_1.
    # Its conformal orthogonal Lie algebra already has dimension 191.
    assert check(6, 3, 0, None, 191) > 36
    check(7, 3, 0, 49, 7)
    check(7, 3, 2, 49, 3)
    check(9, 3, 0, 81, 9)
    check(9, 3, 3, 81, 3)
    check(5, 4, 0, 25, 5)
    print("OK: tested dimensions only, not uniqueness or categorical lifting.")
