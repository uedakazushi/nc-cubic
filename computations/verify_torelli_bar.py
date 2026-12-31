"""Check a high internal degree of the restriction map with normalized bar chains.

Use A=C[x_1,...,x_n]/(x_i^2), B=A^(3), and coefficients in A.
The calculations here use neither Koszul duality nor the cone estimate.
A rank modulo 1009 is a lower bound for the characteristic-zero rank.
"""
from collections import Counter
from itertools import combinations, product
from math import factorial, prod

P = 1009


def chains(degree, profile):
    """An ordered tensor (a_0 | b_1 | ... | b_degree) of squarefree monomials."""
    variables = len(profile)
    options = [tuple(combinations(range(degree+1), m)) for m in profile]
    # Assign each repeated variable to distinct tensor factors.
    masks = [0]*(degree+1)

    def assign(i):
        if i == variables:
            if all(mask and mask.bit_count() % 3 == 0 for mask in masks[1:]):
                yield tuple(masks)
            return
        bit = 1 << i
        for places in options[i]:
            for k in places:
                masks[k] |= bit
            yield from assign(i+1)
            for k in places:
                masks[k] ^= bit

    yield from assign(0)


def boundary(tensor):
    n = len(tensor)-1
    for i in range(n):
        x, y = tensor[i:i+2]
        if not x & y:
            yield tensor[:i]+(x | y,)+tensor[i+2:], (-1)**i
    if not tensor[0] & tensor[n]:
        yield (tensor[0] | tensor[n],)+tensor[1:n], (-1)**n


def rank(tensors):
    pivots = {}
    for t in tensors:
        col = Counter()
        for row, value in boundary(t):
            col[row] += value
        while col:
            lead = min(col)
            a = col[lead] % P
            if not a:
                del col[lead]
            elif lead in pivots:
                for row, b in pivots[lead].items():
                    col[row] -= a*b
                del col[lead]
            else:
                s = pow(a, -1, P)
                pivots[lead] = {row: (s*b) % P for row, b in col.items() if b % P}
                break
    return len(pivots)


def check(n):
    # H_2(B,A)_(n+2). All multiplicities are at most three in chain degree 2.
    answer = 0
    profiles = 0
    for c3, c2 in product(range((n+2)//3+1), range((n+2)//2+1)):
        c1 = n+2-3*c3-2*c2
        c0 = n-c1-c2-c3
        if min(c0, c1) < 0:
            continue
        profile = (3,)*c3+(2,)*c2+(1,)*c1
        tensors = list(chains(2, profile))
        r2, r3 = rank(tensors), rank(chains(3, profile))
        h = len(tensors)-r2-r3
        orbit = factorial(n)//prod(factorial(t) for t in (c0,c1,c2,c3))
        assert h >= 0
        if n >= 9:
            assert h == int(c3 == 1 and c2 == 0)
        if h:
            print(f"  3^{c3} 2^{c2} 1^{c1}: "
                  f"{len(tensors)} - {r2} - {r3} = {h}, orbit {orbit}", flush=True)
        answer += orbit*h
        profiles += 1
    print(f"N={n}, weight={n+2}, profiles={profiles}, H2={answer}", flush=True)
    return answer


if __name__ == "__main__":
    print(f"Bar Hochschild homology, coefficients A, rank modulo {P}")
    for size in [7, 8, 9]:
        result = check(size)
        assert result == {7: 14070, 8: 8, 9: 9}[size]
    print("OK: finite bar calculations only.")
