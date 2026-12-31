// Cubic fixed-support check independent of the packed column calculation.
// Generate rows by factoring the output monomial, then eliminate with
// ordinary integer arithmetic modulo 7 on the entire augmented matrix.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <tuple>
#include <vector>

using T = std::array<int,4>;
using Key = std::tuple<T,int,int,int>;
using Row = std::vector<std::uint16_t>;

std::vector<T> polys(int r, int deg) {
    std::vector<T> ans;
    for (int a=0; a<=deg; ++a)
        for (int b=0; b<=deg-a; ++b)
            for (int c=0; c<=deg-a-b; ++c) {
                T alpha={a,b,c,deg-a-b-c};
                bool valid=true;
                for (int h=r; h<4; ++h) if (alpha[h]) valid=false;
                if (valid) ans.push_back(alpha);
            }
    return ans;
}

struct Elimination {
    std::vector<Row> pivots;
    int rank=0,first=0,n;
    Elimination(int base, int width) : pivots(width), n(base) {}
    void reduce(Row a) {
        for (int i=0; i<(int)a.size(); ++i) {
            if (!a[i]) continue;
            if (pivots[i].empty()) {
                int c=1;
                while ((c*a[i])%7!=1) ++c;
                for (int j=i; j<(int)a.size(); ++j) a[j]=(c*a[j])%7;
                pivots[i]=std::move(a);
                ++rank;
                if(i<n) ++first;
                return;
            }
            int k=7-a[i];
            const auto& p=pivots[i];
            for (int j=i; j<(int)a.size(); ++j) a[j]=(a[j]+k*p[j])%7;
        }
    }
};

void check(int r, int expected, int extra) {
    int m=16-r;
    std::uint32_t state=1;
    int q[4][16][16]={};
    for (int k=0; k<r; ++k)
        for (int j=1; j<m; ++j)
            for (int i=0; i<j; ++i) {
                state=1664525u*state+1013904223u;
                q[k][i][j]=(state/4096)%7;
            }
    std::map<Key,int> index;
    int cols=0;
    for (int i=0; i<15; ++i)
        for (int a=0; a<m; ++a) if(a!=i)
            for (int b=a+1; b<m; ++b) if(b!=i)
                for (auto t:polys(r,4-r)) index.emplace(Key(t,a,b,i),cols++);
    const int base=cols;
    for (int a=0; a<m; ++a)
        for (auto t:polys(r,5-r)) index.emplace(Key(t,a,-1,-1),cols++);
    Elimination matrix(base,cols);
    int rows=0;
    for (int a=0; a<m; ++a) for (int b=a+1; b<m; ++b)
        for (int c=b+1; c<m; ++c) for (int d=c+1; d<m; ++d)
            for (auto t:polys(r,5-r)) {
                ++rows;
                Row row(cols);
                int x[4]={a,b,c,d};
                for (auto i:x) row[index.at({t,i,-1,-1})]=1;
                for (int k=0; k<r; ++k) if(t[k]) {
                    auto u=t;
                    --u[k];
                    for (auto i:x) for(auto j:x) if(i<j && q[k][i][j]) {
                        int p=-1,h=-1;
                        for(auto z:x) if(z!=i && z!=j) {
                            if(p<0) p=z;
                            else h=z;
                        }
                        for (auto v:{i,j,m+k}) if(v!=15) {
                            int col=index.at({u,p,h,v});
                            assert(!row[col]);
                            row[col]=q[k][i][j];
                        }
                    }
                }
                matrix.reduce(std::move(row));
            }
    std::cout << "r=" << r << ": " << rows << " x " << base
              << ", rank " << matrix.first << ", augmented " << matrix.rank << std::endl;
    assert(matrix.first==expected && cols-base==extra && matrix.rank==expected+extra);
}

int main() {
    check(1,1260,15);
    check(2,3339,56);
    check(3,2937,78);
    check(4,858,48);
}
