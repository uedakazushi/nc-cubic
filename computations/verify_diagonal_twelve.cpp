// Positive residue counts for twelve variables. Compile as C++17, assertions on.
// Read the integer records made by verify_diagonal_twelve.py on stdin.
// The fast transform uses Z[w] with w^2+w+1=0, never floating point.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;

constexpr int N = 12, D = 6;
using Row = array<int,N>;
using Matrix = array<Row,N>;
using Vec = array<int,D>;
using I = int64_t;

int rem(int x) { return (x%3+3)%3; }

int power(int r) {
    int x = 1;
    while (r--) x *= 3;
    return x;
}

int code(Vec v, int r) {
    int x = 0;
    for (int i=r-1; i>=0; --i) x = 3*x+rem(v[i]);
    return x;
}

int dot(Vec v, Vec w, int r) {
    return rem(inner_product(v.begin(),v.begin()+r,w.begin(),0));
}

struct Term {
    Row v;
    int fixed, sign;
};

vector<Term> residues() {
    vector<Term> ans;
    for (int mask=0; mask<(1<<N); ++mask) {
        int size = __builtin_popcount((unsigned)mask);
        if (size<6 || size%2) continue;
        Row v{};
        for (int i=0; i<N; ++i) v[i] = (mask>>i)&1;
        auto products = [&](auto self, int k, int begin, int s) -> void {
            if (!k) {
                ans.push_back({v,mask,s});
                return;
            }
            for (int i=begin; i<N; ++i) if (mask>>i&1) {
                ++v[i];
                self(self,k-1,i,s);
                --v[i];
            }
        };
        int e = (size-6)/2;
        products(products,e,0,1);
        if (e>=2) for (int i=0; i<N; ++i) if (mask>>i&1) {
            --v[i];
            products(products,e-2,0,-1);
            ++v[i];
        }
    }
    assert(ans.size()==9682);
    return ans;
}

struct Zeta {
    I a=0, b=0;
    Zeta operator+(Zeta z) const { return {a+z.a,b+z.b}; }
    Zeta times(int j) const {
        if (j==0) return *this;
        if (j==1) return {-b,a-b};
        return {b-a,-a};
    }
};

void transform(vector<Zeta>& f) {
    for (int h=1; h<(int)f.size(); h*=3)
        for (int a=0; a<(int)f.size(); a+=3*h)
            for (int i=a; i<a+h; ++i) {
                auto x=f[i], y=f[i+h], z=f[i+2*h];
                f[i]     = x+y+z;
                f[i+h]   = x+y.times(1)+z.times(2);
                f[i+2*h] = x+y.times(2)+z.times(1);
            }
}

struct Configuration {
    int p=0, active=0, r=0;
    Row tags{};
    Matrix binary{};
    array<Vec,N> basis{};
    vector<Vec> vectors;

    void prepare() {
        // A free label space with last generator zero and one extra relation.
        int last = *max_element(tags.begin(),tags.end());
        Row weights{};
        for (int t: tags) ++weights[t];
        int pivot = -1;
        for (int j=0; j<last; ++j) if (weights[j]%3) pivot=j;
        r = last-(pivot!=-1);
        assert(0<=r && r<=D);
        array<Vec,N> v{};
        for (int j=0,k=0; j<last; ++j) if (j!=pivot) {
            v[j][k] = 1;
            if (pivot!=-1) v[pivot][k] = rem(-weights[j]*weights[pivot]);
            ++k;
        }
        for (int i=0; i<N; ++i) basis[i]=v[tags[i]];
        for (int k=0; k<r; ++k) {
            int s=0;
            for (int i=0; i<N; ++i) s+=basis[i][k];
            assert(s%3==0);
        }
        for (int i=0; i<N; ++i) {
            assert(binary[i][i]==0 && accumulate(binary[i].begin(),binary[i].end(),0)%p==0);
            for (int j=0; j<N; ++j) assert((binary[i][j]+binary[j][i])%p==0);
        }
        for (int j=0; j<power(r); ++j) {
            Vec a{};
            for (int k=0,t=j; k<r; ++k,t/=3) a[k]=t%3;
            assert(code(a,r)==j);
            vectors.push_back(a);
        }
    }

    // Odd contribution is y = M x, for x = sum v_i basis_i.
    vector<int> coefficients(const vector<Term>& terms) const {
        int l = power(r);
        vector<int> f(l*l);
        vector<array<int,3>> masks(l);
        for (int y=0; y<l; ++y) for (int i=0; i<N; ++i)
            masks[y][dot(vectors[y],basis[i],r)] |= 1<<i;
        for (const Term& t: terms) {
            int fixed = (1<<N)-1;
            for (int i=0; i<active; ++i)
                if (inner_product(binary[i].begin(),binary[i].end(),t.v.begin(),0)%p)
                    fixed ^= 1<<i;
            if ((t.fixed&fixed)!=t.fixed) continue;
            Vec v{};
            for (int i=0; i<N; ++i) for (int j=0; j<r; ++j) v[j]+=basis[i][j]*t.v[i];
            int x=code(v,r);
            for (int y=0; y<l; ++y) {
                if (dot(vectors[x],vectors[y],r)) continue;
                for (int m: masks[y]) if ((fixed&m)==t.fixed) f[x*l+y]+=t.sign;
            }
        }
        return f;
    }

    vector<int> values(const vector<int>& f) const {
        int l=power(r), n=power(r*(r-1)/2);
        vector<Zeta> buf(n);
        for (int x=0; x<l; ++x) {
            vector<int> support;
            for(int y=0; y<l; ++y) if(f[x*l+y]) support.push_back(y);
            if(support.empty()) continue;
            for (const Vec& z: vectors) {
                int k=0, pos=1;
                for (int i=0; i<r; ++i) for (int j=i+1; j<r; ++j) {
                    k+=pos*rem(z[i]*vectors[x][j]-z[j]*vectors[x][i]);
                    pos*=3;
                }
                for (int y: support) {
                    Zeta c{f[x*l+y],0};
                    buf[k]=buf[k]+c.times(rem(-dot(z,vectors[y],r)));
                }
            }
        }
        transform(buf);
        vector<int> out(n);
        for (int i=0; i<n; ++i) {
            assert(!buf[i].b && !(buf[i].a%l) && abs(buf[i].a/l)<=9682);
            out[i]=int(buf[i].a/l);
        }
        return out;
    }


    // A second evaluation: split the upper triangle in two, compute its
    // two images separately and add them over F_3. No Fourier coefficients.
    vector<int> split_values(const vector<int>& f) const {
        int l=power(r), k=r*(r-1)/2, half=k/2;
        int lo=power(half), hi=power(k-half);
        vector<int> ans(lo*hi);
        vector<int> sum(l*l);
        for(int a=0; a<l; ++a) for(int b=0; b<l; ++b) {
            Vec v{};
            for(int i=0; i<r; ++i) v[i]=vectors[a][i]+vectors[b][i];
            sum[a*l+b]=code(v,r);
        }
        for(int x=0; x<l; ++x) {
            if(all_of(f.begin()+x*l,f.begin()+(x+1)*l,[](int t){ return !t; })) continue;
            auto image = [&](int id) {
                Vec v{};
                for(int i=0; i<r; ++i) for(int j=i+1; j<r; ++j) {
                    v[i]+=(id%3)*vectors[x][j];
                    v[j]-=(id%3)*vectors[x][i];
                    id/=3;
                }
                return code(v,r);
            };
            vector<int> left(lo), row(l);
            for(int i=0; i<lo; ++i) left[i]=image(i);
            for(int j=0; j<hi; ++j) {
                int a=image(lo*j);
                for(int t=0; t<l; ++t) row[t]=f[x*l+sum[a*l+t]];
                for(int i=0; i<lo; ++i) ans[j*lo+i]+=row[left[i]];
            }
        }
        return ans;
    }

    // Pure signs. Extract [z^3] after expanding the character on each
    // fixed coordinate as (z + eps*(1+z+z^2))/(1+z).
    int sign_formula() const {
        const int limit=1<<N;
        int rows[N]{}, image[limit]{};
        for(int i=0; i<N; ++i) for(int j=0; j<N; ++j)
            rows[i]|=binary[i][j]<<j;
        int ans=0;
        for(int s=0; s<limit; ++s) {
            if(s) image[s]=image[s&(s-1)]^rows[__builtin_ctz((unsigned)s)];
            if(s & image[s]) continue;
            int a=__builtin_popcount((unsigned)image[s]);
            int b=__builtin_popcount((unsigned)s);
            assert(a%2==0);
            int e=3-N+b+a/2;
            if(e<0) continue;
            int coef[4]={1,0,0,0};
            for(int j=0; j<b; ++j) for(int i=e; i>=1; --i)
                coef[i]+=coef[i-1]+(i>1 ? coef[i-2] : 0);
            for(int j=0; j<N-a; ++j) for(int i=1; i<=e; ++i)
                coef[i]-=coef[i-1];
            ans+=coef[e];
        }
        return ans;
    }

    Matrix matrix(int id) const {
        Matrix x{};
        for (int i=0; i<r; ++i) for (int j=i+1; j<r; ++j) {
            x[i][j]=id%3; x[j][i]=-x[i][j]; id/=3;
        }
        Matrix c{};
        for (int i=0; i<N; ++i) for (int j=0; j<N; ++j) {
            int a=0;
            for(int k=0; k<r; ++k) for(int t=0; t<r; ++t)
                a+=basis[i][k]*x[k][t]*basis[j][t];
            c[i][j]=(3*binary[i][j]+p*rem(a))%(3*p);
        }
        return c;
    }

    int direct(int id,const vector<Term>& terms) const {
        auto c=matrix(id);
        int h=0;
        for (const Term& t: terms) {
            int b=__builtin_ctz((unsigned)t.fixed);
            int val=inner_product(c[b].begin(),c[b].end(),t.v.begin(),0)%(3*p);
            if (val%p) continue;
            bool good=true;
            for (int i=0; i<N; ++i) {
                int m=inner_product(c[i].begin(),c[i].end(),t.v.begin(),0)%(3*p);
                if ((m==val)!=bool(t.fixed>>i&1)) {good=false;break;}
            }
            if (good) h+=t.sign;
        }
        return h;
    }
};

struct Count {
    I cases=0, total=0, above=0;
    int least=10000, most=-10000;
};

int main(int argc, char** argv) {
    bool audit=argc==2 && string(argv[1])=="--audit";
    if(argc!=1 && !audit) return 2;
    const auto terms=residues();
    map<pair<int,int>,Count> stats;
    int p,m;
    I total=0, patterns=0, above=0;
    while(cin>>p>>m) {
        ++patterns;
        assert((p==2 || p==4 || p==8) && 4<=m && m<=10);
        Configuration c;
        c.p=p; c.active=m;
        for(int i=0; i<m; ++i) for(int j=0; j<m; ++j) cin>>c.binary[i][j];
        for(int& x:c.tags) {
            cin>>x;
            assert(0<=x && x<N);
        }
        assert(cin);
        c.prepare();
        auto f=c.coefficients(terms);
        auto h=c.values(f);
        if(audit && c.r) assert(c.split_values(f)==h);
        if(p==2) assert(c.sign_formula()==h[0]);
        int max_id=int(max_element(h.begin(),h.end())-h.begin());
        if(audit || c.r) {
            for(int id: {0,max_id,int(h.size()/2),int(h.size())-1})
                assert(c.direct(id,terms)==h[id]);
        }
        auto& s=stats[{p,m}];
        ++s.cases;
        total+=h.size();
        s.total+=h.size();
        s.least=min(s.least,*min_element(h.begin(),h.end()));
        s.most=max(s.most,h[max_id]);
        for(int i=0; i<(int)h.size(); ++i) if(h[i]>=220) {
            assert(h[i]==340 && i==0 && p==2 && m==5);
            for(int a=0; a<5; ++a) for(int b=0; b<5; ++b)
                assert(c.binary[a][b]==int(a!=b));
            ++s.above;
            ++above;
        }
    }
    cout<<"p m   patterns matrices min max at_least_220\n";
    for(const auto& [key,s]:stats)
        cout<<key.first<<" "<<key.second<<"   "<<s.cases<<" "<<s.total<<" "
            <<s.least<<" "<<s.most<<" "<<s.above<<'\n';
    assert(patterns==14188 && total==14800040 && above==1);
    cout<<"OK: "<<total<<" matrices; the only value >= 220 is 340 on K_5.\n";
    if(audit) cout<<"OK: split evaluation agrees everywhere with the transform.\n";
}
