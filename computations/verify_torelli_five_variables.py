"""The Fermat quintic threefold: multiplication and the bounds on weight spaces."""
from collections import Counter
from itertools import product
from math import comb


def monomials(degree):
    return sorted((a for a in product(range(4), repeat=5) if sum(a) == degree),
                  reverse=True)


def divides(a, b):
    return all(x <= y for x, y in zip(a, b))


def multiplied_by(degree5, source):
    return {tuple(a+b for a, b in zip(source, x))
            for x in degree5 if all(a+b <= 3 for a, b in zip(source, x))}


def main():
    t, z, k, zz = map(monomials, (4, 5, 9, 10))
    m, p = len(t), len(k)
    assert (m, len(z), p, len(zz)) == (65, 101, 135, 101)
    first = Counter(next(i for i, x in enumerate(z, 1) if divides(x, a))
                    for a in zz)
    f, image = [0], set()
    for i, a in enumerate(z, 1):
        image |= multiplied_by(z, a)
        f.append(len(image))
        assert f[i] - f[i-1] == first[i]
    assert [f[i] for i in (11, 12, 23, 33, 54)] == [52, 61, 71, 81, 91]
    assert f[11]+f[54] > p and f[12]+f[33] > p
    valid = [i for i in range(m+1) if f[i]+f[m-i] <= p]
    assert valid == [*range(11), *range(55, 66)]
    assert m//5 > 10
    assert 2*f[23] > p
    assert 2*55-m > comb(7, 3) and m-5*10 > comb(5, 4)
    assert all(sum(a[i] < 3 for a in t) == 61 for i in range(5))
    assert min(sum(v < 3 for v in a) for a in t) == 4
    assert min(sum(v < 3 for v in a) for a in k) == 2
    divisors = Counter(sum(divides(u, a) for u in t) for a in k)
    assert min(divisors) == 12
    assert 5*(61-55)//3 == 10 < 2*(12-6)
    for a in z:
        for i, v in enumerate(a):
            if not v:
                assert any(b[i] == 0 for b in multiplied_by(z, a))
    # Test extension for every pair of lower weights and every two rows.
    for i in range(5):
        for j in range(i+1, 5):
            allowed = [a for a in t if max(a[i], a[j]) < 3]
            top = [a for a in k if max(a[i], a[j]) < 3]
            extensions = [{w for w in top if divides(a, w)} for a in allowed]
            assert all(u & v for u in extensions for v in extensions)
            for l in range(j+1, 5):
                assert any(a[l] < 3 for a in allowed)
    print("h(4,5,9,10):", m, len(z), p, len(zz))
    print("f(11,12,23,33,54):", [f[i] for i in (11, 12, 23, 33, 54)])
    print("Degree-4 divisor counts and multiplicities:", sorted(divisors.items()))
    print("OK: 101 x 101 products, bounds on ranks, extensions of all pairs.")


if __name__ == "__main__":
    main()
