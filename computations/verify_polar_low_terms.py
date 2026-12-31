"""Independent binary/ternary checks of the complete-flag sum.

The input from the rank-three conic calculation is B3, W3, Z3.
All other numbers use ordinary flags or two marked points. No trace-free
matrix or nilpotent blow-up formulas from verify_fivefold_degree are used.
"""
from fractions import Fraction as R
from itertools import combinations, combinations_with_replacement, permutations
from math import prod
from collections import Counter


def minus(S, *I):
    r = list(S)
    for x in I:
        r.remove(x)
    return tuple(r)


def delta(I, J):
    return tuple(j-i for i in I for j in J)


def sym(I, d):
    return tuple(sum(t) for t in combinations_with_replacement(I, d))


def series(n, num, den):
    """[z^n] product(1+az)/product(1-bz) by polynomial division."""
    if n < 0:
        return 0
    def multiply(roots):
        p = [1]
        for a in roots:
            p = [u+a*v for u,v in zip(p+[0], [0]+p)]
        return p
    p = multiply(num)+[0]*n
    q = multiply([-b for b in den])
    for j in range(1, n+1):
        p[j] -= sum(p[j-i]*q[i] for i in range(1,min(j+1,len(q))))
    return p[n]


def linear(T, E=(), N=(), mult=1, extra=()):
    n = len(T)-len(E)
    return mult * R(prod(-i for i in E), prod(T)) * series(n, T+extra, E+N)


def binary(S):
    a = Counter()
    for K in combinations(S, 2):
        base = delta(K, minus(S,*K))
        a["zero"] += linear(base, sym(K,3))
        for p,r in permutations(K):
            flag = base+(r-p,)
            a["repeat"] += linear(flag,(3*p,2*p+r))
            a["pure"] += linear(flag,(3*p,2*p+r,p+2*r))
    squarefree = 21-a["repeat"]+a["zero"]
    pure = a["pure"]-2*a["zero"]
    inside = -squarefree/2-pure/12
    # Integral on P^6 x P^6 with two independent marks.
    for p in S:
        for r in S:
            T = delta((p,),minus(S,p)) + delta((r,),minus(S,r))
            E = tuple(p+r+j for j in S)
            a["both"] += linear(T,E,(3*p,3*r))
            a["one"] += linear(T,E+(3*r,),(3*p,))
    outside = -a["both"]/4-a["one"]/6
    return (inside-outside, squarefree,pure,a['both'],a['one'])


def ternary_inside(S):
    a = Counter()
    for K in combinations(S,3):
        base = delta(K,minus(S,*K))
        T3 = sym(K,3)
        a["zero"] += linear(base,T3)
        for p in K:
            J = minus(K,p)
            H = delta((p,),J)
            E = tuple(p+x for x in sym(K,2))
            a["cone"] += linear(base+H,E)
            a["pure"] += linear(base+delta(J,(p,)),minus(T3,3*p),(3*p,))
            for q,j in permutations(J):
                flag = base+H+(j-q,)
                a["singrank"] += linear(flag,minus(E,p+2*j),(p+2*j,))
                a["cusp"] += linear(flag,minus(E,p+2*j),(p+2*j,3*q))
                a["repeated"] += linear(flag,E+(3*q,2*q+j))
            # The two z integrals have base only on the diagonal of all marks.
            h = 3*p
            g = tuple(2*p+i for i in K)
            square = tuple(p+2*j for j in J)
            for x in K:
                a["zsing"] += linear(base+H+delta((x,),minus(K,x)),g,(3*x,))
            a["zsing"] -= linear(base+H,g,(h,)+square,extra=square)
            # Simultaneous double direction and cube, first blow-up.
            a["zpair"] -= linear(base+H,g,(h,)+2*square,extra=2*square)
            for j in J:
                tang = delta((j,),minus(J,j))
                gp = p+2*j
                solved = tuple(p+j+v for v in J)
                a["zpair"] += 2*linear(base+H+tang,g+solved,(gp,3*j))
            for r in K:
                F = tuple(p+r+i for i in K)
                for x in K:
                    a["zpair"] += linear(base+H+delta((r,),minus(K,r))
                                          +delta((x,),minus(K,x)),F,(3*x,))
    # At the zero cubic the vertex plane has Euler number three and
    # the flag of a vertex and a repeated root has Euler number six.
    a["ordinary"] = a["cone"]-a["repeated"]+3*a["zero"]
    w = 2*a["singrank"] + 4*(a["ordinary"]+a["pure"])
    z = a["zpair"]/2 + 2*a["zsing"]
    b = 2*a["cusp"]-4*a["ordinary"]+4*a["pure"]
    return w/3 + z/2 - b, (w,z,b), a


def fibre(p,r,j,m):
    """Two distinct axes, q=p*r. Coefficient in degree m before integrating."""
    assert p != r and (p-r)%2 == 0
    u = (3*p,3*r,2*j+p,2*j+r)
    z = (3*p,3*r,3*j)
    v = R((m==0) + 8*series(m,u+tuple(i//2 for i in z),u+z),6)
    for a,c in ((p,r),(r,p)):
        t = (c-a)//2
        h, f = 3*a,3*c
        linear = (h,2*a+j)
        squares = (f, 2*j+c, 2*j+a)
        common = prod(linear)
        # v^3 and the three squares u^2,H^2,Y^2, then u^2=v^3.
        v -= 2*common*series(m-2,squares+(f//2,),linear+(h,f)+squares)
        solved = (f,2*c+j)
        last = h+2*(j-a)
        v += R(common*prod(solved),t)*series(m-3,(last,),
                                                       linear+(f,)+solved+(last,))
    return v


def interpolate(grid):
    """Lagrange basis polynomials, increasing powers."""
    for a in grid:
        b = [R(1)]
        for x in grid:
            if a != x:
                b = [(v-x*u)/(a-x) for u,v in zip(b+[0],[0]+b)]
        yield b


def ternary_outside():
    # Over F(p*r*T)=0 the tautological lines are disjoint.
    # Roots p,r,j are for subbundles; j is a line in T/(p+r).
    # The relative tangent factor is (1-j)^7/((1+p-j)(1+r-j)).
    # Instead of interpolating that factor we use it directly in
    # the integral of each monomial.
    import sympy as s
    P,Rr,J = s.symbols("P R J")
    from math import comb
    def trunc(poly):
        return s.Poly.from_dict({k:v for k,v in poly.terms() if sum(k)<=9},(P,Rr,J))
    def lp(x):
        return s.Poly(x, P,Rr,J)
    tt = lp(1)
    for x in (P,Rr,J):
        tt = trunc(tt*lp((1-x)**7))
    for x in (J-P,J-Rr):
        tt = trunc(tt*lp(sum(x**i for i in range(10))))
    tt = trunc(tt*lp(sum(comb(6+i,6)*(P+Rr)**i for i in range(10))))
    G = (tt*lp((-P-Rr)**7)).as_dict()
    def push(a,b,c):
        # j^4 ->1, j^5 -> -p-r, j^6 -> p*r.
        total = 0
        for x,y,z,k in ((0,0,4,1),(1,0,5,-1),(0,1,5,-1),(1,1,6,1)):
            total += k*int(G.get((6-a-x,6-b-y,z-c),0))
        return total
    X,Y = tuple(2*i for i in range(1,11)),tuple(-2*i for i in range(1,11))
    Lx,Ly = list(interpolate(X)),list(interpolate(Y))
    total = R(0)
    for m in range(10):
        f = Counter()
        for p,l in zip(X,Lx):
            for r,g in zip(Y,Ly):
                v = fibre(p,r,2,m)
                for a,va in enumerate(l):
                    for b,vb in enumerate(g):
                        f[a,b] += v*va*vb
        for (a,b),v in f.items():
            if not v:
                continue
            c = m-a-b
            assert c>=0
            assert v==f[b,a]
            total += v*push(a,b,c)/2**c
    return total/2


if __name__ == "__main__":
    for S in (tuple(2*5**i for i in range(7)), (4, 26, -68, 108, -654, 4922, 8328)):
        values = binary(S)
        print("binary", *values)
        assert values == (R(-40581, 4), 903, 1161, -77658, 58905)
        t, u, a = ternary_inside(S)
        print("ternary, rank at most two", t, *u)
        assert t == -417804 and u == (127584, -1023660, -51498)
        names = ("singrank", "cusp", "ordinary", "pure", "zero", "zpair", "zsing")
        assert tuple(a[x] for x in names) == (
            -10980, 252027, 88137, -50751, 13041, -2065896, 4644)
    other = ternary_outside()
    print("ternary, excluded pairs", other)
    assert other == -102309494
    old = 2*(R(2523753, 3)+R(118917, 2)-217959435)
    assert old == -434117451
    print("M3", old+t-other)
    assert old+t-other == -332225761
