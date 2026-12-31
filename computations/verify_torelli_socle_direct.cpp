// Second check of the finite rank tables in Sections 7 and 10.
// Scan all bounded exponent vectors in lexicographic order. Work on
// the transpose of each binary matrix, with row pivots from the left.
// Use linear dependencies among rows to contract D_5^* or D_8^* into C_2^* or C_7^*.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <utility>
#include <vector>

using Word = std::uint64_t;
using Mon = std::array<unsigned char,14>;
using Row = std::vector<Word>;
using Space = std::vector<Mon>;

struct Binary {
    int width;
    std::vector<Row> pivots;
    int rank = 0;
    explicit Binary(int w) : width(w), pivots(w) {}
    // Optionally leave data after the last pivot column.
    bool insert(Row& v) {
        for (int k=0; k*64<width; ++k) {
            if (!v[k]) continue;
            int j = 64*k + __builtin_ctzll(v[k]);
            if (j>=width) break;
            if (pivots[j].empty()) {
                pivots[j] = std::move(v);
                ++rank;
                return true;
            }
            for (int l=k; l<(int)v.size(); ++l) v[l] ^= pivots[j][l];
            --k;
        }
        return false;
    }
};

void toggle(Row& v, int i) { v[i/64] ^= Word(1)<<(i%64); }
bool bit(const Row& v, int i) { return (v[i/64]>>(i%64))&1; }

void verify(int b, int n, int m, int mod, int lower, int upper, int dim7=0) {
    const int s=b+1;
    std::map<std::pair<int,int>,Space> mon;
    Mon a{};
    while (true) {
        int t=0, w=0;
        for(int i=0; i<n; ++i) { t+=a[i]; w+=a[i]*i; }
        if (t==s || t==b || t==2*s-1 || t==2*s || (dim7 && t==1)) mon[{t,w%mod}].push_back(a);
        int i=n-1;
        while (i>=0 && a[i]==b-1) a[i--]=0;
        if (i<0) break;
        ++a[i];
    }
    std::vector<Space> forms(m);
    std::uint32_t z=1;
    for (int j=0; j<m; ++j) for (auto x:mon[{s,j%mod}]) {
        z=UINT32_C(1664525)*z+UINT32_C(1013904223);
        if (z>>31) forms[j].push_back(x);
    }
    for (int l=2*s-1; l<=2*s-(b==2); ++l) {
        int u=(b==2 ? 2 : (dim7 && l==8 ? 7 : 0));
        std::vector<Binary> detect;
        std::map<Mon,int> index;
        if(u) for(int i=0;i<mod;++i) {
            auto& src=mon[{u,i}];
            detect.emplace_back(src.size());
            for(int j=0;j<(int)src.size();++j) index[src[j]]=j;
        }
        int rank=0, nc=0, nr=0;
        for (int w=0; w<mod; ++w) {
            auto& out=mon[{l,w}];
            std::map<Mon,int> ind;
            for (int i=0;i<(int)out.size();++i) ind.emplace(out[i],i);
            int cols=0;
            for (int j=0;j<m;++j) cols+=(int)mon[{l-s,(w-j%mod+mod)%mod}].size();
            int width=cols+(u ? (int)out.size():0);
            std::vector<Row> rows(out.size(),Row((width+63)/64));
            int c=0;
            for (int j=0;j<m;++j) for (auto x:mon[{l-s,(w-j%mod+mod)%mod}]) {
                for (auto y:forms[j]) {
                    bool nz=true;
                    for (int i=0;i<n;++i) {
                        y[i]+=x[i];
                        if(y[i]>=b) {nz=false;break;}
                    }
                    if(nz) toggle(rows[ind.at(y)],c);
                }
                ++c;
            }
            assert(c==cols);
            Binary mat(cols);
            for(int i=0;i<(int)out.size();++i) {
                if (u) toggle(rows[i],cols+i);
                if (mat.insert(rows[i]) || !u) continue;
                // Contract each left null vector by all monomials of degree l-u.
                for(int v=0;v<mod;++v) for (auto t:mon[{l-u,v}]) {
                    auto& dest=detect[(w-v+mod)%mod];
                    Row r((dest.width+63)/64);
                    for (int h=0;h<(int)out.size();++h) if(bit(rows[i],cols+h)) {
                        auto x=out[h];
                        bool ok=true;
                        for (int k=0;k<n;++k) {
                            if(x[k]<t[k]) {ok=false;break;}
                            x[k]-=t[k];
                        }
                        if(ok) toggle(r,index.at(x));
                    }
                    dest.insert(r);
                }
            }
            rank+=mat.rank;nc+=cols;nr+=(int)out.size();
        }
        std::cout << "b="<<b<<" L="<<l<<": "<<nr<<" x "<<nc<<", rank "<<rank;
        if(u) {
            int sum=0;
            for(auto& mat:detect) sum+=mat.rank;
            std::cout<<", dual contraction "<<sum;
            assert(sum==(b==2?91:dim7));
        }
        std::cout << std::endl;
        assert(rank==(l==2*s ? upper:lower));
        assert(nc-rank==(l==2*s ? m*(m-1)/2:0));
    }
}
int main() {
    verify(2,14,16,5,1456,0);
    verify(3,11,15,17,4125,13095);
    verify(4,10,15,23,10575,28425);
    verify(5,9,15,21,19170,43725);
    verify(6,8,16,19,27328,53768);
    verify(3,10,9,13,1890,5499,2850);
    verify(3,11,10,13,2750,8755,6292);
    verify(3,12,11,13,3872,13376,12364);
}
