// Cubic Torelli: support filtration for the small multiplication
// matrices. Compile with -DNV=15 or -DNV=16. All ranks over F_61.
#include "verify_torelli_cubic_matrix.hpp"
#include <unordered_map>
using namespace std;
namespace {
constexpr int N = NV, FULL = (1 << N) - 1, P = 61;
static_assert(N == 15 || N == 16);
using Word = uint64_t;
using Mat = Matrix<P>;
// An x-mask and three bits per t. The highest t exponent is six.
Word var(int i) {
    return Word(1) << (N + 3 * i);
}
int mask(Word z) {
    return int(z & FULL);
}
vector<vector<int>> masks(N + 1);
int binom(int n, int h) {
    if (h < 0 || h > n)
        return 0;
    int c = 1;
    for (int k = 1; k <= h; k++)
        c = c * (n + 1 - k) / k;
    return c;
}
struct Hash {
    size_t operator()(Word x) const {
        x ^= x >> 30;
        x *= 0xbf58476d1ce4e5b9ull;
        x ^= x >> 27;
        x *= 0x94d049bb133111ebull;
        return x ^ (x >> 31);
    }
};

struct Rng {
    uint32_t v = 1;
    int get() {
        v = v * 1664525u + 1013904223u;
        return int((v >> 10) % (P - 1)) + 1;
    }
};
int support(Word w) {
    int z = 0;
    for (int i = 0; i < N; ++i)
        if ((w / var(i)) & 7)
            z |= 1 << i;
    return z;
}
struct B {
    int r;
    bool all; // support in {0,...,r-1}, or equal to it
    vector<Word> val;
    unordered_map<Word, int, Hash> id;
    B(int r_, bool all_, int l, int j) : r(r_), all(all_) {
        auto rec = [&](auto &&self, int i, int b, Word t, int seen) -> void {
            if (!b) {
                if (!all && seen != (1 << r) - 1)
                    return;
                for (int x : masks[l])
                    if (!(x & seen)) {
                        int v = val.size();
                        val.push_back(t + x);
                        id[t + x] = v;
                    }
            } else
                for (int p = i; p < r; ++p)
                    self(self, p, b - 1, t + var(p), seen | (1 << p));
        };
        rec(rec, 0, j, 0, 0);
    }
    int n() const { return val.size(); }
};
struct Base {
    int r;
    bool all;
    int c[N][N][N] = {};
    Rng rng;
    Base(int r_, bool both) : r(r_), all(both) {
        for (int k = 0; k < r; ++k)
            for (int a = 1; a < N; ++a)
                for (int b = 0; b < a; ++b)
                    if (a != k && b != k)
                        c[k][a][b] = rng.get();
    }
    Mat relations(int l, int j, const B &dst) {
        if (l < 2)
            return Mat(0, dst.n());
        B src(r, all, l - 2, j - 1);
        Mat mat(src.n() * (N - l + 2), dst.n());
        int z = 0;
        for (Word w : src.val) {
            int row[N], M = mask(w), ban = M | support(w);
            for (int i = 0; i < N; ++i)
                if (!(M >> i & 1))
                    row[i] = z++;
            for (int k = 0; k < r; k++)
                if (!(M >> k & 1))
                    for (int a = 1; a < N; ++a)
                        if (!(ban >> a & 1))
                            for (int b = 0; b < a; ++b)
                                if (!(ban >> b & 1)) {
                                    int v = c[k][a][b];
                                    if (!v)
                                        continue;
                                    int col = dst.id.at(w + var(k) + (1 << a) + (1 << b));
                                    mat.add(row[a], col, v);
                                    mat.add(row[b], col, v);
                                    mat.add(row[k], col, -2 * v % P);
                                }
        }
        assert(z == mat.m);
        return mat;
    }
    vector<digit> form(const B &bt) {
        vector<digit> v(bt.n());
        for (auto &z : v)
            z = rng.get();
        return v;
    }
};
struct Piece {
    B b;
    Mat q;
    Piece(Base &base, int l, int j) : b(base.r, base.all, l, j), q(base.relations(l, j, b)) {
        q.reduce(128);
    }
    int dim() const { return int(q.free.size()); }
};
bool zero(Word v, Word w) {
    int a = mask(v), b = mask(w);
    return (a & b) || (a & support(w)) || (b & support(v));
}

// Exact-support pieces. Check d1 against its upper bound, using
// injectivity of d2 in degree (4,5). With l=2 or 3 there is no d2.
void check_pieces(int r) {
    Base base(r, false);
    cout << "support " << r;
    for (auto lj : {pair<int, int>{2, 4}, {4, 5}, {3, 6}}) {
        int l = lj.first, j = lj.second;
        if (r > j)
            continue;
        Piece p(base, l, j);
        int in = binom(N - r, l - 2) * binom(j - 2, r - 1) * (N - l + 1);
        int d2 = l == 4 ? binom(N - 1, 2) * binom(j - 3, r - 1) : 0;
        assert(p.b.n() == binom(N - r, l) * binom(j - 1, r - 1));
        assert(p.b.n() - p.dim() == in - d2);
        cout << " (" << l << "," << j << ") rank=" << in - d2 << " rem=" << p.dim();
    }
    cout << endl;
}
// m raw inputs from degree (2,1). They are allowed to be redundant.
// r=2 in the symmetrizer test retains both singleton supports.
void check_products(int r, int m, int ker) {
    bool detect_only = (m == 1);
    bool both = (!detect_only && r == 2);
    Base base(r, both);
    B H(r, true, 2, 1);
    Piece U(base, detect_only ? 1 : 2, detect_only ? 5 : 4),
        W(base, detect_only ? 3 : 4, detect_only ? 6 : 5);
    int u = U.dim(), v = W.dim(), h = H.n();
    auto right = W.q.nullvectors();
    Mat stack(m * v, u);
    Mat cross(m * (m - 1) / 2 * v, m * u);
    // Free columns represent a basis modulo relations. Column vectors
    // of the right kernel are dual coordinates of the quotient.
    for (int i = 0; i < m; ++i) {
        auto y = base.form(H);
        for (int j = 0; j < u; ++j) {
            Word z = U.b.val[U.q.free[j]];
            vector<int> a(v);
            for (int p = 0; p < h; ++p) {
                Word w = H.val[p];
                if (zero(w, z))
                    continue;
                auto row = right[W.b.id.at(w + z)];
                for (int l = 0; l < v; ++l)
                    a[l] += y[p] * row[l];
            }
            for (int l = 0; l < v; ++l)
                stack[i * v + l][j] = a[l] % P;
        }
    }
    int t = 0;
    for (int i = 0; i < m; ++i)
        for (int j = 0; j < i; ++j)
            for (int l = 0; l < v; ++l) {
                for (int z = 0; z < u; ++z) {
                    cross[t][j * u + z] = stack[i * v + l][z];
                    cross[t][i * u + z] = (P - stack[j * v + l][z]) % P;
                }
                ++t;
            }
    assert(t == cross.m);
    int d = stack.reduce();
    assert(d == u);
    cout << "r=" << r << " m=" << m << " H(raw)=" << h << " U=" << u << " W=" << v
         << " stack=" << d;
    if (!detect_only) {
        int c = cross.reduce();
        assert(m * u - c == ker);
        cout << " cross=" << c << " kernel=" << m * u - c;
    }
    cout << endl;
}
} // namespace
int main() {
    for (int i = 0; i <= FULL; ++i) {
        int s = 0;
        for (int j = i; j; j &= j - 1)
            ++s;
        masks[s].push_back(i);
    }
    for (int r = 1; r <= 6; ++r)
        check_pieces(r);
    check_products(2, 5, 4);
    check_products(3, 3, 1);
    check_products(4, 2, 0);
    for (int r = 1; r <= 5; ++r)
        check_products(r, 1, 0);
}
