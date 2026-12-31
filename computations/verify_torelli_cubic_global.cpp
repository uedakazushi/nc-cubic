// Cubic Torelli: first-order differential, degrees (3,3) and (6,3).
// Compile with -DNV=15 or -DNV=16.  One run per translation frequency
// representative, or omit the command-line argument for all of them.
// All matrices use images as rows, entries in F_61.
#include "verify_torelli_cubic_matrix.hpp"
#include <cstdlib>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <utility>
using namespace std;
namespace {
constexpr int N = NV, FULL = (1 << N) - 1, P = 61;
static_assert(N == 15 || N == 16);
using Mat = Matrix<P>;
using Word = uint64_t;
// N bits for x, two per t (total degree at most 3), one per wedge letter.
Word var(int i) {
    return Word(1) << (N + 2 * i);
}
Word e(int i) {
    return Word(1) << (3 * N + i);
}
int mask(Word z) {
    return int(z & FULL);
}
int pop(int i) {
    int r = 0;
    while (i) {
        i &= i - 1;
        ++r;
    }
    return r;
}
int val(int x, int r) {
    int y = 1;
    for (int j = 0; j < r; ++j)
        y = y * x % P;
    return y;
}
vector<vector<int>> masks;
void setup() {
    masks.resize(N + 1);
    for (int i = 0; i <= FULL; ++i)
        masks[pop(i)].push_back(i);
    assert(val(2, 60) == 1 && val(2, 30) != 1 && val(2, 20) != 1 && val(2, 12) != 1);
}
struct Sym {
    int order = 0;
    int perm[960][N], pw[960];
    // Binary coefficients, least significant first, modulo z^4+z+1.
    static int mul(int x, int y) {
        int a = 0;
        for (int i = 0; i < 4; ++i) {
            if (y >> i & 1)
                a ^= x;
            x = x * 2 ^ (x & 8 ? 19 : 0);
        }
        return a;
    }
    static int power(int a, int i) {
        int b = 1;
        while (i--)
            b = mul(a, b);
        return b;
    }
    Sym(int k, int a = 0, int h = 0, bool whole = false) {
        // k labels a translation character, a,h label its extensions.
        // "whole" generates the orbit of a coefficient, without a character.
        if constexpr (N == 15) {
            for (int u = 0; u < 4; ++u)
                for (int v = 0; v < 2; ++v) {
                    int m = (1 << u) * (v ? 14 : 1) % 15;
                    if (!whole && k * (m - 1) % 15 != 0)
                        continue;
                    for (int j = 0; j < 15; ++j) {
                        for (int i = 0; i < N; ++i)
                            perm[order][i] = (i * m + j) % N;
                        pw[order++] = val(2, (u * a * 15 + v * h * 30 + j * k * 4) % 60);
                    }
                }
        } else {
            for (int u = 0; u < ((whole || !k) ? 15 : 1); ++u)
                for (int v = 0; v < ((whole || k) ? 4 : 1); ++v) {
                    for (int j = 0; j < N; ++j) {
                        for (int i = 0; i < N; ++i)
                            perm[order][i] = mul(power(i, 1 << v), power(2, u)) ^ j;
                        pw[order++] = val(2, (u * a * 4 + v * h * 15 + (j >> 3) * k * 30) % 60);
                    }
                }
        }
    }
    Word move(Word w, int a) const {
        Word result = 0;
        for (int i = 0; i < N; ++i) {
            int j = perm[a][i];
            if (w >> i & 1)
                result |= 1 << j;
            result += ((w >> (N + 2 * i)) & 3) * var(j);
            if (w >> (3 * N + i) & 1)
                result |= e(j);
        }
        return result;
    }
};
struct Hash {
    size_t operator()(Word x) const {
        x ^= x >> 30;
        x *= 0xbf58476d1ce4e5b9ull;
        x ^= x >> 27;
        x *= 0x94d049bb133111ebull;
        return x ^ (x >> 31);
    }
};
struct Coord {
    int j, c;
};
// Orbit representatives. For nonzero classes [g.w] = chi(g)[w].
// For generating rows, "all" keeps even the orbits killed by the
// stabilizer. All permitted wedge labels are then considered.
struct Basis {
    unordered_map<Word, Coord, Hash> pt;
    vector<Word> list;
    int n() const { return int(list.size()); }
    Basis(const Sym &g, int l, int j, bool wedge = false, bool all = false) {
        if (l == 6 || wedge)
            pt.reserve(2000000);
        auto add = [&](Word w) {
            if (pt.count(w))
                return;
            bool ok = true;
            Word orb[960];
            for (int h = 0; h < g.order; ++h) {
                orb[h] = g.move(w, h);
                if (!all && orb[h] == w && g.pw[h] != 1)
                    ok = false;
            }
            int i = ok ? n() : -1;
            if (ok)
                list.push_back(w);
            for (int h = 0; h < g.order; ++h)
                pt.emplace(orb[h], Coord{i, i < 0 ? 0 : g.pw[h]});
        };
        auto go = [&](auto &&self, int a, int b, Word t, int tmask) -> void {
            if (!a) {
                for (int x : masks[l])
                    if (!(x & tmask)) {
                        if (!wedge)
                            add(x + t);
                        else
                            for (int i = 0; i < N; ++i)
                                if (!(x >> i & 1))
                                    add(x + t + e(i));
                    }
            } else
                for (int i = b; i < N; ++i)
                    self(self, a - 1, i, t + var(i), tmask | (1 << i));
        };
        go(go, j, 0, 0, 0);
    }
};
// The coefficients of p_k are constant on orbits of (k,{a,b}).
// Terms involving x_k or a square have zero image in this differential.
struct Net {
    int p[N][N][N] = {};
    int orbits = 0;
    Net(const Sym &g, int seed) {
        uint32_t z = seed;
        for (int k = 0; k < N; ++k)
            for (int a = 0; a < N; ++a)
                for (int b = 0; b < a; ++b)
                    if (k != a && k != b && !p[k][a][b]) {
                        z = z * 1664525u + 1013904223u;
                        int c = 1 + int((z >> 10) % (P - 1));
                        ++orbits;
                        for (int j = 0; j < g.order; ++j) {
                            int k1 = g.perm[j][k], a1 = g.perm[j][a], b1 = g.perm[j][b];
                            p[k1][a1][b1] = p[k1][b1][a1] = c;
                        }
                    }
    }
    template <class Fun> void terms(Word w, Fun f) const {
        int x = mask(w), ban = x;
        for (int i = 0; i < N; ++i)
            if ((w / var(i)) & 3)
                ban |= 1 << i;
        for (int a = 0; a < N; ++a)
            if (!(ban >> a & 1))
                for (int b = 0; b < a; ++b)
                    if (!(ban >> b & 1))
                        for (int k = 0; k < N; ++k)
                            if (k != a && k != b && !(x >> k & 1)) {
                                Word y = w + var(k) + (1 << a) + (1 << b);
                                f(y, a, b, k, p[k][a][b]);
                            }
    }
};
// Image of a raw e_i, after multiplying the differential by -2.
// Each allowed (k,a,b) contributes to rows a,b,k with signs +1,+1,-2.
Mat d1(const Sym &g, const Net &net, int l, int j, const Basis &out) {
    Basis pre(g, l - 2, j - 1, false, true);
    Mat mat(pre.n() * (N - l + 2), out.n());
    int row = 0;
    for (Word w : pre.list) {
        int r[N];
        for (int i = 0; i < N; ++i)
            if (!(mask(w) >> i & 1))
                r[i] = row++;
        net.terms(w, [&](Word y, int a, int b, int k, int c) {
            auto [idx, z] = out.pt.at(y);
            if (idx < 0)
                return;
            int u = c * z % P;
            mat.add(r[a], idx, u);
            mat.add(r[b], idx, u);
            mat.add(r[k], idx, (P - 2) * u % P);
        });
    }
    assert(row == mat.m);
    return mat;
}

// A rank *lower bound* suffices for the image of d2 plus Euler in raw F1.
// Postcompose with a fixed linear map to expected+8 coordinates. Each
// raw basis vector goes to a combination of three basis vectors.
// Only the achieved rank is used, with no probabilistic inference.
struct Sketch {
    Mat v;
    vector<array<pair<int, int>, 3>> mapto;
    Sketch(int m, int n, int h) : v(m, h + 8), mapto(n) {
        uint32_t a = 1;
        for (auto &x : mapto)
            for (auto &it : x) {
                a = a * 1664525u + 1013904223u;
                it.first = (a >> 8) % v.n;
                a = a * 1664525u + 1013904223u;
                it.second = 1 + (a >> 8) % (P - 1);
            }
    }
    void add(int i, Coord z, int c) {
        if (z.j < 0)
            return;
        for (auto [j, a] : mapto[z.j])
            v.add(i, j, (c * z.c * a) % P);
    }
};
void verify2(const Sym &g, const Net &net, int d1rank) {
    Basis raw(g, 4, 2, true), eu(g, 4, 2, false), h2(g, 2, 1, false, true);
    const int expected = raw.n() - d1rank;
    int m = eu.n() + h2.n() * ((N - 2) * (N - 3) / 2);
    Sketch s(m, raw.n(), expected);
    int row = 0;
    for (Word w : eu.list) {
        for (int i = 0; i < N; ++i)
            if (!(w >> i & 1))
                s.add(row, raw.pt.at(w + e(i)), 1);
        ++row;
    }
    for (Word w : h2.list) {
        int r[N][N];
        for (int i = 0; i < N; ++i)
            if (!(w >> i & 1))
                for (int b = i + 1; b < N; ++b)
                    if (!(w >> b & 1))
                        r[i][b] = r[b][i] = row++;
        net.terms(w, [&](Word y, int a, int b, int k, int c) {
            for (int i = 0; i < N; ++i)
                if (!(mask(y) >> i & 1)) {
                    auto z = raw.pt.at(y + e(i));
                    if (z.j < 0)
                        continue;
                    s.add(r[a][i], z, (a < i ? c : -c));
                    s.add(r[b][i], z, (b < i ? c : -c));
                    if (i != k)
                        s.add(r[k][i], z, (k < i ? -2 * c : 2 * c));
                }
        });
    }
    assert(row == m);
    int rank = s.v.reduce(192);
    assert(rank == expected);
    cout << " raw=" << raw.n() << " euler+d2=" << rank;
}

struct Sector {
    int k, a, h, d, src;
    string id() const { return to_string(k) + "," + to_string(a) + "," + to_string(h); }
};
vector<Sector> sectors() {
    if constexpr (N == 15)
        return {{0, 0, 0, 165, 1240}, {0, 0, 1, 101, 1199}, {0, 1, 0, 112, 1181},
                {0, 1, 1, 114, 1220}, {0, 2, 0, 168, 1241}, {0, 2, 1, 95, 1197},
                {0, 3, 0, 112, 1181}, {0, 3, 1, 114, 1220}, {5, 0, 0, 258, 2436},
                {5, 1, 0, 225, 2400}, {5, 2, 0, 267, 2439}, {5, 3, 0, 225, 2400},
                {3, 0, 0, 560, 4921}, {3, 1, 0, 420, 4758}, {1, 0, 0, 975, 9675}};
    vector<Sector> s;
    for (int a = 0; a < 15; ++a)
        s.push_back({0, a, 0, a % 3 ? 1386 : 1393, a % 3 ? 948 : 953});
    s.push_back({1, 0, 0, 5210, 3595});
    s.push_back({1, 0, 1, 5122, 3528});
    s.push_back({1, 0, 2, 5210, 3594});
    s.push_back({1, 0, 3, 5122, 3528});
    return s;
}
// Check the columns of the dual basis directly against the unreduced
// relations. The identity on free coordinates is checked in nullvectors().
void verify_null(const Sym &g, const Net &net, const Basis &out, const Mat &q) {
    Basis pre(g, 4, 2, false, true);
    vector<unsigned> sum(N * q.n);
    for (Word w : pre.list) {
        fill(sum.begin(), sum.end(), 0);
        net.terms(w, [&](Word y, int a, int b, int k, int c) {
            auto [j, z] = out.pt.at(y);
            if (j < 0)
                return;
            int plus = z * c % P, minus = (P - 2) * plus % P;
            auto v = q[j];
            for (int d = 0; d < q.n; ++d) {
                sum[a * q.n + d] += plus * v[d];
                sum[b * q.n + d] += plus * v[d];
                sum[k * q.n + d] += minus * v[d];
            }
        });
        for (auto z : sum)
            assert(z % P == 0);
    }
}
Mat probes(Sector s, const Sym &g, const Net &net, const Basis &out) {
    cout << N << " (" << s.id() << ")" << flush;
    Basis src(g, 3, 3);
    Mat rel = d1(g, net, 3, 3, src);
    int r = rel.reduce();
    cout << " src=" << src.n() << " d1=" << r;
    assert(src.n() - r == s.src);
    verify2(g, net, out.n() - s.d);
    cout << " dst=" << out.n() << flush;
    Mat target = d1(g, net, 6, 3, out);
    int rank = target.reduce();
    assert(out.n() - rank == s.d);
    Mat q = target.nullvectors();
    verify_null(g, net, out, q);
    cout << " d1=" << rank << " cokernels=" << s.src << "," << s.d << endl;
    return q;
}
struct Dual {
    Sector data;
    Sym g;
    Basis out;
    Mat probe;
    Dual(Sector c, const Net &net)
        : data(c), g(c.k, c.a, c.h), out(g, 6, 3), probe(probes(c, g, net, out)) {}
};
// Multiplication from the a-coinvariants to the b-coinvariants.
// Use the sum of g.x weighted by a(g)/b(g), for one x in each orbit.
using Pair = pair<int, int>;
using Mult = vector<Pair>;
vector<Mult> multipliers(const Sym &a, const Sym &b) {
    vector<Mult> out;
    set<Word> used;
    assert(a.order == b.order);
    for (int x : masks[3])
        if (!used.count(x)) {
            map<int, int> vals;
            for (int i = 0; i < a.order; ++i) {
                int y = a.move(x, i);
                used.insert(y);
                vals[y] = (vals[y] + a.pw[i] * val(b.pw[i], P - 2)) % P;
            }
            Mult mu;
            for (auto [y, c] : vals)
                if (c)
                    mu.emplace_back(y, c);
            if (!mu.empty())
                out.push_back(mu);
        }
    return out;
}
int support(Word w) {
    int r = mask(w);
    for (int i = 0; i < N; ++i)
        if ((w / var(i)) & 3)
            r |= 1 << i;
    return r;
}
void verify(const Sector &data, const vector<Dual> &dest) {
    Sym g(data.k, data.a, data.h);
    Basis src(g, 3, 3);
    int ambient = 0;
    for (auto &d : dest)
        ambient += int(multipliers(g, d.g).size()) * d.data.d;
    // Select a deterministic initial segment; the remaining tests are redundant.
    // In the nontrivial translation component for 16 variables the
    // first single multiplier has a nonzero kernel. Use several orbits.
    int limit = (N == 16 && data.k == 1) ? 18000 : data.src + 1000;
    int keep = min(ambient, limit);
    Mat test(src.n(), keep);
    int offset = 0;
    for (auto &d : dest)
        for (auto &mu : multipliers(g, d.g)) {
            if (offset >= keep)
                break;
            int n = min(keep - offset, d.data.d);
            vector<uint32_t> val(n);
            for (int j = 0; j < src.n(); ++j) {
                Word w = src.list[j];
                int ban = support(w);
                fill(val.begin(), val.end(), 0);
                for (auto [x, c] : mu)
                    if (!(x & ban)) {
                        auto [id, a] = d.out.pt.at(w + x);
                        if (id < 0)
                            continue;
                        const digit *row = d.probe[id];
                        int b = c * a % P;
                        for (int i = 0; i < n; ++i)
                            val[i] += b * row[i];
                    }
                for (int i = 0; i < n; ++i)
                    test[j][offset + i] = val[i] % P;
            }
            offset += n;
        }
    int r = test.reduce(192);
    assert(r == data.src);
    cout << "joint rank (" << data.id() << ") = " << r << endl;
}
void run(int k) {
    Sym group(0, 0, 0, true);
    Net net(group, 1);
    assert(net.orbits == (N == 15 ? 15 : 3));
    vector<Dual> v;
    for (auto x : sectors())
        if (x.k == k)
            v.emplace_back(x, net);
    assert(!v.empty());
    for (auto &u : v)
        verify(u.data, v);
}
} // namespace
int main(int argc, char **argv) {
    setup();
    assert(argc <= 2);
    int src = 0, dst = 0;
    set<int> freq;
    for (auto x : sectors()) {
        int weight = N == 16 ? (x.k ? 15 : 1) : (x.k == 0 ? 1 : x.k == 5 ? 2 : x.k == 3 ? 4 : 8);
        freq.insert(x.k);
        src += weight * x.src;
        dst += weight * x.d;
    }
    assert(src == (N == 15 ? 145145 : 227920));
    assert(dst == (N == 15 ? 14651 : 330785));
    if (argc == 2)
        run(stoi(argv[1]));
    else
        for (int k : freq)
            run(k);
}
