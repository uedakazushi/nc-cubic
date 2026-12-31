// Ranks of the first differential at the pure powers.  Each block fixes
// the set of t variables, then the residue of a monomial weight. The
// first r indices are in the set, and e_(r-1) is eliminated using Euler.
// Compile in C++17 with assertions enabled and no external libraries.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {
using Word = std::uint64_t;
struct Bits { Word a,b,c; };
using Column = std::vector<Bits>;

// 64 residues in the three bit planes. A complement represents negation,
// cyclic permutation is multiplication by 2. A zero may temporarily have
// all bits set. Normalize after every end-around carry.
template<int k> inline Bits times(Bits v) {
    if constexpr (k==3 || k==5 || k==6) v={~v.a,~v.b,~v.c};
    if constexpr (k==2 || k==5) return {v.c,v.a,v.b};
    if constexpr (k==4 || k==3) return {v.b,v.c,v.a};
    return v;
}
inline Bits sum(Bits v,Bits w) {
    Word a=v.a^w.a, t=v.a&w.a;
    Word b=v.b^w.b, u=(v.b&w.b)|(t&b); b^=t;
    Word c=v.c^w.c, s=(v.c&w.c)|(u&c); c^=u;
    t=a&s; a^=s; c^=b&t; b^=t;
    Word mask=~(a&b&c);
    return {a&mask,b&mask,c&mask};
}
int get(Bits x,int i) {
    return int(x.a>>i&1)+2*int(x.b>>i&1)+4*int(x.c>>i&1);
}
void set(Bits& v,int i,int c) {
    assert(get(v,i)==0 && c>0 && c<7);
    Word w=Word(1)<<i;
    if(c&1) v.a|=w;
    if(c&2) v.b|=w;
    if(c&4) v.c|=w;
}
struct Matrix {
    int length,rank=0;
    std::vector<Column> pivot;
    explicit Matrix(int n): length((n+63)/64),pivot(n) {}
    template<int c> void update(Column& v,const Column& p,int start) {
        for(int j=start;j<length;++j) v[j]=sum(v[j],times<c>(p[j]));
    }
    void add(Column& v,const Column& p,int start,int k) {
        switch(k) {
            case 1: update<1>(v,p,start); break;
            case 2: update<2>(v,p,start); break;
            case 3: update<3>(v,p,start); break;
            case 4: update<4>(v,p,start); break;
            case 5: update<5>(v,p,start); break;
            case 6: update<6>(v,p,start); break;
            default: assert(false);
        }
    }
    void insert(Column v) {
        for(int j=0;j<length;++j) {
            Word bits=v[j].a|v[j].b|v[j].c;
            if(!bits) continue;
            int k=__builtin_ctzll(bits);
            auto& p=pivot[64*j+k];
            int c=get(v[j],k);
            if(p.empty()) {
                static constexpr int inv[]={0,1,4,5,2,3,6};
                p.resize(length);
                add(p,v,j,inv[c]);
                ++rank;
                return;
            }
            add(v,p,j,7-c);
            --j;
        }
    }
};

struct Monomial {
    Word x,t;
    int wedge;
    bool operator==(const Monomial& b) const {
        return x==b.x && t==b.t && wedge==b.wedge;
    }
};
struct Hash {
    std::size_t operator()(const Monomial& v) const {
        return (v.t*14304872351518923547ull+v.x)*374287414923306379ull+v.wedge;
    }
};
struct Term { Word x,t; int coeff; };
using Basis=std::vector<std::vector<Monomial>>;

int sizeOf(const Basis& b) {
    int n=0;
    for(auto& v:b) n+=v.size();
    return n;
}
int power(Word a,int k) {return (a>>(4*k))&15;}
Word variable(int k) {return Word(1)<<(4*k);}

struct Computation {
    int n,b,r,modulus;
    std::uint32_t seed=1;
    std::array<std::vector<Term>,16> f;
    int number() {
        seed=1664525u*seed+1013904223u;
        return (seed/4096)%7;
    }
    int weight(Word x,Word t) const {
        int w=0;
        for(int j=0;j<n;++j) w+=j*(power(x,j)-(b+1)*power(t,j));
        return (w%modulus+modulus)%modulus;
    }
    int cap(int i,int e) const {return b-(i<r || (e>>i&1));}
    bool survives(Word x,int e) const {
        for(int j=0;j<n;++j) if(power(x,j)>cap(j,e)) return false;
        return true;
    }
    // Four bits per exponent suffice even before truncation.
    std::vector<Word> powers(int d,bool t=false,int e=0) const {
        std::vector<Word> result;
        auto rec=[&](auto&& self,int i,int a,Word x)->void {
            if(!a) {result.push_back(x);return;}
            if(i<0 || a<0) return;
            int m=t?a:std::min(a,cap(i,e));
            for(int z=0;z<=m;++z) self(self,i-1,a-z,x+z*variable(i));
        };
        rec(rec,(t?r:n)-1,d,0);
        return result;
    }
    Computation(int n_,int b_,int r_,int m): n(n_),b(b_),r(r_),modulus(m) {
        // f_i = x_i d_i p_t - (b+1)t_i p_i. The last entry is the
        // independent multiplier. Every term of every f_i has weight 1.
        auto mon=powers(b+1);
        for(int k=0;k<r;++k) {
            for(Word x:mon) if(weight(x,variable(k))==1) {
                int c=number();
                for(int i=0;i<n;++i) if(i!=r-1) {
                    int a=(power(x,i)-(b+1)*(i==k)+7)*c%7;
                    if(a) f[i].push_back({x,variable(k),a});
                }
            }
            for(Word x:mon) if(weight(x,variable(k))==1) {
                int c=number();
                if(c) f[n].push_back({x,variable(k),c});
            }
        }
    }
    Basis basis(int i,int j,int h) const {
        Basis out(modulus);
        if(i<(b+1)*h || j<h+r) return out;
        auto ts=powers(j-h-r,true);
        for(int e=0;e<(1<<n);++e) if(!(e>>(r-1)&1) && __builtin_popcount(e)==h) {
            for(auto x:powers(i-h*(b+1),false,e))
                for(auto t:ts) out[weight(x,t)].push_back({x,t,e});
        }
        return out;
    }
    int rank(const std::vector<Monomial>& rows,const std::vector<Monomial>& cols,
             const std::vector<Monomial>& extra,int& increase) const {
        std::unordered_map<Monomial,int,Hash> ids;
        for(auto& y:rows) ids.emplace(y,ids.size());
        Matrix m(rows.size());
        for(bool mult:{false,true}) {
            int before=m.rank;
            for(auto [x,t,e]:mult?extra:cols) {
                Column v(m.length);
                int sign=1;
                for(int a=0;a<=n;++a) if(mult?a==n:(e>>a&1)) {
                    int rest=mult?0:e^(1<<a);
                    for(auto [y,p,c]:f[a]) if(survives(x+y,rest)) {
                        int h=ids.at({x+y,t+p,rest});
                        set(v[h/64],h%64,sign*c%7);
                    }
                    sign=7-sign;
                }
                m.insert(std::move(v));
            }
            if(mult) increase=m.rank-before;
        }
        return m.rank-increase;
    }
    // Only the left maps are needed on overlaps of ten-variable sets.
    void overlap() const {
        auto h2=basis(10,5,2),h1=basis(10,5,1);
        auto src=basis(6,4,0),rel=basis(6,4,1);
        int r2=0,rels=0;
        for(int w=0;w<modulus;++w) {
            int v=(w+1)%modulus,extra;
            r2+=rank(h1[v],h2[w],{},extra);
            rels+=rank(src[v],rel[w],{},extra);
        }
        std::cout<<n<<" 10 5 "<<r<<" : - "<<r2<<" "<<rels<<" -"<<std::endl;
        assert(r2==sizeOf(h2) && rels==sizeOf(rel));
    }
    void check(int i,int j,bool mult) const {
        int s=b+1;
        assert(i<3*s);
        auto h0=basis(i,j,0),h1=basis(i,j,1),h2=basis(i,j,2);
        auto src=mult?basis(i-s,j-1,0):Basis(modulus);
        auto rel=mult?basis(i-s,j-1,1):Basis(modulus);
        int r1=0,r2=0,added=0,rels=0;
        for(int w=0;w<modulus;++w) {
            int v=(w+1)%modulus,increase;
            r2+=rank(h1[v],h2[w],{},increase);
            rels+=rank(src[v],rel[w],{},increase);
            r1+=rank(h0[v],h1[w],src[w],increase);
            added+=increase;
        }
        std::cout<<n<<" "<<i<<" "<<j<<" "<<r<<" : "
                 <<r1<<" "<<r2<<" "<<rels<<" "<<added<<std::endl;
        assert(r2==sizeOf(h2) && r1+r2==sizeOf(h1));
        assert(rels==sizeOf(rel) && added+rels==sizeOf(src));
    }
};
}

int main() {
    for(int n:{12,13}) {
        for(int r=1;r<=4;++r) Computation(n,2,r,9).check(7,5,true);
        for(int r=1;r<=6;++r) Computation(n,2,r,9).check(5,7,true);
        for(int r=1;r<=2;++r) Computation(n,2,r,9).check(5,3,false);
    }
    for(int r=1;r<=3;++r) Computation(9,3,r,13).overlap();
    for(int r=1;r<=2;++r) Computation(10,3,r,13).check(7,3,false);
    for(int r=1;r<=4;++r) Computation(10,3,r,13).check(10,5,true);
}
