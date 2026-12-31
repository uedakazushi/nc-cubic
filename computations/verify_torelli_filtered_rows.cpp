// Independent check of the fixed-support matrices for the quartic and quintic cases.
// Build rows by taking divisors of each output monomial. Ordinary arithmetic
// on integers mod 7, no bit planes or packed monomial keys.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <tuple>
#include <utility>
#include <vector>

namespace {
using Powers = std::array<int, 13>;
struct Monomial {
    Powers x, t;
    std::vector<int> wedge;
    bool operator<(const Monomial& b) const {
        return std::tie(x,t,wedge) < std::tie(b.x,b.t,b.wedge);
    }
};

class Rows {
    // Entries are ordinary residues 0,...,6.
    using Row = std::vector<unsigned char>;
    std::vector<Row> pivots;
    int split;
public:
    int first=0, total=0;
    Rows(int n, int original): pivots(n), split(original) {}
    void add(const Row& input) {
        // Store normalized pivots. Accumulate before reduction, at most
        // 6+36*width per entry, then multiply by a residue at most 6.
        assert(input.size()<1000000);
        std::vector<std::uint32_t> row(input.begin(),input.end());
        int n=static_cast<int>(row.size());
        for (int i=0; i<n; ++i) {
            int x=row[i]%7;
            if (!x) continue;
            auto& p=pivots[i];
            if (p.empty()) {
                int inv=1;
                while (x*inv%7!=1) ++inv;
                p.resize(n);
                for (int j=i; j<n; ++j) p[j]=inv*row[j]%7;
                ++total;
                if (i<split) ++first;
                return;
            }
            const unsigned char* v=p.data();
            for (int j=i; j<n; ++j) row[j]+=(7-x)*v[j];
        }
    }
};

// Choose indices with repetition in increasing order, then sort for the
// coefficient sequence, reading exponents of high indices first.
void choose(int n,int k,int start,Powers& a,const Powers& cap,std::vector<Powers>& out) {
    if(k==0) {out.push_back(a); return;}
    if(k<0) return;
    for(int j=start;j<n;++j) if(a[j]<cap[j]) {
        a[j]++;
        choose(n,k-1,j,a,cap,out);
        a[j]--;
    }
}

std::vector<Powers> terms(int n,int d,const Powers& cap) {
    Powers a{};
    std::vector<Powers> out;
    choose(n,d,0,a,cap,out);
    std::sort(out.begin(),out.end(),[](const Powers& a,const Powers& b) {
        return std::lexicographical_compare(a.rbegin(),a.rend(),b.rbegin(),b.rend());
    });
    return out;
}

template<int s, int modulus>
struct Computation {
    int n,r;
    Powers caps{};
    using Term = std::pair<Powers,int>;
    std::vector<Term> form[13], aux[13];

    int weight(const Powers& x,const Powers& t={}) const {
        int w=0;
        for(int i=0;i<n;++i) w+=i*(x[i]-s*t[i]);
        return (w%modulus+modulus)%modulus;
    }

    Computation(int variables,int support): n(variables), r(support) {
        for(int i=0;i<n;++i) caps[i]=i<r?s-2:s-1;
        std::uint32_t seed=1;
        auto mon=terms(n,s,caps);
        for(int k=0;k<r;++k)
            for(auto* p:{&form[k],&aux[k]}) for(auto alpha:mon) {
                if(weight(alpha)!=(1+s*k)%modulus) continue;
                seed=seed*1664525u+1013904223u;
                int a=(seed/4096)%7;
                if(a) p->emplace_back(alpha,a);
            }
    }

    using Basis=std::array<std::vector<Monomial>,modulus>;
    Basis basis(int i,int j,int h) const {
        Basis ans;
        if(i<s*h || j<r+h) return ans;
        Powers unlimited;
        unlimited.fill(j);
        auto ts=terms(r,j-r-h,unlimited);
        auto exc=caps;
        exc.fill(1);
        exc[r-1]=0;
        for(auto wedge:terms(n,h,exc)) {
            std::vector<int> e;
            auto cap=caps;
            for(int a=0;a<n;++a) if(wedge[a]) {
                e.push_back(a);
                cap[a]=s-2;
            }
            for(auto x:terms(n,i-s*h,cap))
                for(auto t:ts) ans[weight(x,t)].push_back({x,t,e});
        }
        return ans;
    }

    Rows reduce(const std::vector<Monomial>& output,const std::vector<Monomial>& input,
                const std::vector<Monomial>& additions={}) const {
        std::map<Monomial,int> col;
        int count=0;
        for(auto& v:input) col.emplace(v,count++);
        int initial=count;
        // Multiplication columns have wedge degree zero.
        for(auto& v:additions) col.emplace(v,count++);
        assert(int(col.size())==count);
        Rows a(count,initial);
        for(auto& y:output) {
            std::vector<unsigned char> row(count);
            for(int k=0;k<r;++k) if(y.t[k]) {
                auto t=y.t;
                --t[k];
                for(int mul:{0,1}) {
                    if(mul && additions.empty()) continue;
                    for(auto& [p,c]:(mul?aux[k]:form[k])) {
                        Powers x=y.x;
                        bool valid=true;
                        for(int l=0;l<n;++l) if((x[l]-=p[l])<0) {valid=false;break;}
                        if(!valid) continue;
                        if(mul) {
                            int j=col.at({x,t,{}});
                            row[j]=(row[j]+c)%7;
                            continue;
                        }
                        for(int l=0;l<n;++l) {
                            if(l==r-1 || x[l]>=s-1) continue;
                            int coeff=p[l]-s*(l==k);
                            if(!coeff) continue;
                            auto e=y.wedge;
                            auto it=std::lower_bound(e.begin(),e.end(),l);
                            if(it!=e.end() && *it==l) continue;
                            if((it-e.begin())%2) coeff=-coeff;
                            e.insert(it,l);
                            int j=col.at({x,t,e});
                            row[j]=(row[j]+(7+coeff)*c)%7;
                        }
                    }
                }
            }
            a.add(row);
        }
        return a;
    }

    void overlap() const {
        auto h2=basis(10,5,2), h1=basis(10,5,1);
        auto c0=basis(6,4,0), c1=basis(6,4,1);
        int rank2=0, rank1=0, expected2=0, expected1=0;
        for(int i=0;i<modulus;++i) {
            int target=(i+1)%modulus;
            rank2+=reduce(h1[target],h2[i]).total;
            rank1+=reduce(c0[target],c1[i]).total;
            expected2+=h2[i].size();
            expected1+=c1[i].size();
        }
        std::cout<<n<<" 10 5 "<<r<<" : - "<<rank2<<" "<<rank1<<" -"<<std::endl;
        assert(rank2==expected2 && rank1==expected1);
    }
    void check(int i,int j,bool mul) const {
        auto b0=basis(i,j,0), b1=basis(i,j,1), b2=basis(i,j,2);
        auto c0=mul?basis(i-s,j-1,0):Basis{};
        auto c1=mul?basis(i-s,j-1,1):Basis{};
        int a=0,b=0,c=0,added=0;
        for(int m=0;m<modulus;++m) {
            int target=(m+1)%modulus;
            auto d2=reduce(b1[target],b2[m]);
            auto d1=reduce(b0[target],b1[m],c0[m]);
            auto rel=reduce(c0[target],c1[m]);
            a+=d1.first;
            b+=d2.total;
            c+=rel.total;
            added+=d1.total-d1.first;
        }
        auto size=[](const Basis& basis) {
            int k=0;
            for(auto& v:basis) k+=v.size();
            return k;
        };
        assert(b==size(b2) && a+b==size(b1));
        assert(c==size(c1) && added+c==size(c0));
        std::cout<<n<<" "<<i<<" "<<j<<" "<<r<<" : "<<a<<" "<<b<<" "<<c<<" "<<added<<std::endl;
    }
};
}

int main() {
    for(int n:{12,13}) {
        for(int r=1;r<=4;++r) Computation<3,9>(n,r).check(7,5,true);
        for(int r=1;r<=6;++r) Computation<3,9>(n,r).check(5,7,true);
        for(int r=1;r<=2;++r) Computation<3,9>(n,r).check(5,3,false);
    }
    for(int r=1;r<=3;++r) Computation<4,13>(9,r).overlap();
    for(int r=1;r<=2;++r) Computation<4,13>(10,r).check(7,3,false);
    for(int r=1;r<=4;++r) Computation<4,13>(10,r).check(10,5,true);
}
