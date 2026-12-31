"""Check the cubic support tables by exact character calculations.

This does not check the ranks of the differential or multiplication.
It checks the counts underlying the large matrices without building them.
Optional arguments are the combined stdout files of the global C++ tests.
"""

import re
import sys
from collections import Counter
from functools import lru_cache
from itertools import product
from math import comb
from pathlib import Path


def cycles(perm):
    seen = set()
    lengths = []
    for x in perm:
        if x not in seen:
            n = 0
            while x not in seen:
                seen.add(x)
                n += 1
                x = perm[x]
            lengths.append(n)
    assert sum(lengths) == len(perm)
    return tuple(sorted(lengths))


@lru_cache(None)
def trace(lengths, l, h, raw=False):
    """Fixed x-set size l-2h, t-degree 3-h, wedge trace on its complement."""
    x, t = l - 2*h, 3 - h
    w = Counter({(0, 0, 0): 1})
    for r in lengths:
        f = Counter()
        for (a, b, c), mult in w.items():
            if a+r <= x:
                f[a+r, b, c] += mult
            for d in range(b, t+1, r):
                f[a, d, c] += mult
                # det(1+z sigma) = 1-(-z)^r on this cycle
                if c+r <= h:
                    f[a, d, c+r] -= (-1)**r * mult
        w = f
    if raw:
        return w[x, t, h]
    # Divide by 1+z for the Euler relation.
    return sum((-1)**i*w[x, t, h-i] for i in range(h+1))


def f16_times_z(x):
    return ((x << 1) & 15) ^ (3 if x & 8 else 0)


exp = [1]
for _ in range(14):
    exp.append(f16_times_z(exp[-1]))
assert len(set(exp)) == 15 and f16_times_z(exp[-1]) == 1


def group(n, k, a, h):
    if n == 15:
        for u, v in product(range(4), range(2)):
            m = (-1)**v * 2**u % 15
            if (m-1)*k % 15:
                continue
            for b in range(n):
                yield [(m*i+b) % n for i in range(n)], 4*k*b+15*u*a+30*v*h
    else:
        for p in range(4 if k else 15):
            for b in range(n):
                if k:
                    # Compute Tr without using its coordinate expression.
                    tr = 0
                    if b:
                        for j in range(4):
                            tr ^= exp[(2**j * exp.index(b)) % 15]
                    assert tr in (0, 1) and tr == b >> 3
                    phase = 30*tr + 15*h*p
                else:
                    phase = 4*a*p
                powers = [0] * n
                for i, x in enumerate(exp):
                    powers[x] = exp[(2**p * i if k else i+p) % 15]
                yield [x ^ b for x in powers], phase


def sectors(n):
    sizes = {15: {0: (1, 4, 2), 5: (2, 4, 1), 3: (4, 2, 1), 1: (8, 1, 1)},
             16: {0: (1, 15, 1), 1: (15, 1, 4)}}
    for k, (weight, r, s) in sizes[n].items():
        for a, h in product(range(r), range(s)):
            yield weight, k, a, h


def multiplicity(counts, l, h, raw=False):
    # Accumulate powers of a primitive 60th root over Z, then reduce
    # modulo Phi_60 = z^16+z^14-z^10-z^8-z^6+z^2+1.
    coeff = [0]*60
    for (lengths, phase), mult in counts.items():
        coeff[-phase % 60] += trace(lengths, l, h, raw) * mult
    for i in range(59, 15, -1):
        for j, sign in [(0, 1), (2, 1), (6, -1), (8, -1), (10, -1), (14, 1)]:
            coeff[i-16+j] -= sign*coeff[i]
        coeff[i] = 0
    size = sum(counts.values())
    assert not any(coeff[1:]) and coeff[0] % size == 0
    return coeff[0]//size


def check(n):
    expected = {}
    total = Counter()
    for weight, k, a, h in sectors(n):
        c = Counter((cycles(perm), phase % 60) for perm, phase in group(n, k, a, h))
        src, d1 = (multiplicity(c, 3, i) for i in range(2))
        dst, one, two, three = (multiplicity(c, 6, i) for i in range(4))
        raw = multiplicity(c, 6, 1, raw=True)
        rem = dst-one+two-three
        expected[n, k, a, h] = (src, d1, raw, raw-dst+rem, dst, dst-rem, src-d1, rem)
        for name, val in zip(("src", "d1", "dst", "one", "two", "three"),
                             (src, d1, dst, one, two, three)):
            total[name] += weight*val
        print(n, k, a, h, "Euler characteristics:", src-d1, rem)
    for l, keys in [(3, ("src", "d1")), (6, ("dst", "one", "two", "three"))]:
        for h, key in enumerate(keys):
            m = n-l+2*h
            assert total[key] == comb(n, l-2*h)*comb(m-1, h)*comb(m+2-h, 3-h)
    print(n, dict(total))
    return expected


def compare(expected, files):
    observed = {}
    ranks = {}
    for file in files:
        n = None
        for line in Path(file).read_text().splitlines():
            nums = tuple(map(int, re.findall(r"[0-9]+", line.replace("d1=", "").replace("d2=", ""))))
            if line.startswith("joint rank"):
                k, a, h, r = nums
                ranks[n, k, a, h] = r
            else:
                n, k, a, h = nums[:4]
                observed[n, k, a, h] = nums[4:]
    assert observed == expected
    assert ranks == {key: row[-2] for key, row in expected.items()}
    print("All dimensions and reported joint ranks agree with the counts.")


if __name__ == "__main__":
    table = {**check(15), **check(16)}
    if len(sys.argv) > 1:
        compare(table, sys.argv[1:])
