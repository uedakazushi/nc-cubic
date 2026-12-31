// Direct check in the primal code. No dual weight enumerator, double
// Fourier identity or inverse-transform routine from the Python check.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>

using namespace std;
using Vec = array<int,256>;
using Mask = array<int,8>;
int bits(int x) { return __builtin_popcount(x); }
constexpr int base = 1 << 20;

struct Test {
    int q, m;
    long long rows[4]{};
    int maxBound=0, lower=0, upper=2*base;
    int parity[256][256]{};

    explicit Test(int q) : q(q), m(q+8) {
        for (int i=0; i<256; ++i)
            for (int j=0; j<256; ++j) parity[i][j]=bits(i&j)%2;
    }

    void check(const Mask& a) {
        int col[16]{};
        for (int j=0; j<8; ++j) {
            col[j]=1<<j;
            for (int k=0;k<q;++k) if ((a[j]>>k)&1) col[8+k] |= 1<<j;
        }
        for (int k=0;k<q;++k) if (!col[k+8]) return;
        Vec code{};
        for (int i=0;i<256;++i) {
            for (int j=0;j<m;++j) code[i] |= parity[i][col[j]] << j;
            if (bits(code[i])>10) return;
        }
        ++rows[0];
        // Pairs extendible to a triple of distinct coordinates of sum zero.
        int adj[16]{};
        for (int i=0;i<m;++i) for (int j=0;j<m;++j)
            if (i!=j && find(col,col+m,col[i]^col[j])!=col+m) adj[i]|=1<<j;
        for (int s=0;s<(1<<m);++s) if (bits(s)==22-m) {
            bool ok=false;
            for (int j=0;j<m;++j) if ((s&(1<<j)) && (s&adj[j])) {ok=true;break;}
            if (!ok) return;
        }
        ++rows[1];
        int sum=0, unit=256<<m;
        for (int x:code) for (int y:code) sum+=1<<(m-bits(x|y));
        if (sum<unit) return;
        ++rows[2];
        assert(m==12);
        if (sum==unit) {
            ++rows[3];
            for (int i=0;i<m;++i) assert(bits(adj[i])==2);
        }
        int F[256][256]{};
        Vec loss{};
        for (int g=0;g<256;++g) {
            Vec w{};
            for (int h=0;h<256;++h) w[h]=1<<(m-bits(code[g]|code[h]));
            for (int u=0;u<256;++u)
                for (int h=0;h<256;++h)
                    F[g][u]+=parity[u][h] ? -w[h] : w[h];
            loss[g]=F[g][0]-*max_element(F[g]+1,F[g]+256);
        }
        sort(loss.begin(),loss.end());
        for (int i=0;i<240;++i) sum-=loss[i];
        assert(sum<unit);
        maxBound=max(maxBound,sum);
        // Sum the single-transform rows for Dg=u(g)v+v(g)u.
        int count=0;
        for (int u=1;u<256;++u) for (int v=1;v<u;++v) if ((v^u)>u) {
            int value=0;
            for (int g=0;g<256;++g)
                value+=F[g][(parity[u][g]*v)^(parity[v][g]*u)];
            ++count;
            assert(value!=unit);
            if (value<unit) lower=max(lower,value);
            else upper=min(upper,value);
        }
        assert(count==10795);
    }

    void run(Mask a={},int k=0,int start=1) {
        if (k<8) {
            for (int v=start;v<(1<<q);++v) if (bits(v)&1) {
                a[k]=v;
                run(a,k+1,v);
            }
            return;
        }
        for (int i=1;i<q;++i)
            if (count(a.begin(),a.end(),1<<i)>count(a.begin(),a.end(),1<<(i-1))) return;
        check(a);
    }
};

int main() {
    for (int q:{4,5}) {
        Test t(q);
        t.run();
        cout<<"m="<<t.m;
        for (auto c:t.rows) cout<<" "<<c;
        cout<<"\n";
        if (q==4) {
            cout<<t.maxBound<<" "<<t.lower<<" "<<t.upper<<"\n";
            assert(t.maxBound==959998 && t.lower==953158 && t.upper==1093774);
        }
    }
}
