// K3 double planes: exact finite lattice checks in double_plane_cubic.tex.
// Standard C++17. The positive Gram matrix Q uses the order b_1,...,b_12
// of Garbagnati--Sarti, arXiv:0801.3992v2, Proposition 4.3(2), with sign reversed.
// This test does not use numerical diagonalization or floating point cutoffs.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <stdexcept>
#include <vector>

namespace {
constexpr int n = 12;
using Vector = std::array<int, n>;
using Matrix = std::array<Vector, n>;
using Mask = std::uint64_t;
using Triple = std::array<Mask, 3>;
using Number = std::int64_t;
using LongMatrix = std::array<std::array<Number, n>, n>;

void require(bool b, const char *s) {
    if (!b) throw std::logic_error(s);
}

// R = 4 Q^{-1}. The product is checked below.
constexpr Matrix Q = {{
    {4, 2, 0, 2, 0, 1, 0, 1, 0, 2, 0, 0},
    {2, 4, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2},
    {0, 0, 4, 2, 0, 0, 0, 0, 0, 0, 0, 0},
    {2, 2, 2, 4, 0, 2, 0, 2, 0, 2, 0, 2},
    {0, 0, 0, 0, 4, -1, -2, 1, 0, -1, 0, -1},
    {1, 2, 0, 2, -1, 4, 0, 2, 0, 2, 0, 2},
    {0, 0, 0, 0, -2, 0, 4, -2, 0, 0, 0, 0},
    {1, 2, 0, 2, 1, 2, -2, 4, 0, 2, 0, 2},
    {0, 0, 0, 0, 0, 0, 0, 0, 4, 2, 0, 0},
    {2, 2, 0, 2, -1, 2, 0, 2, 2, 4, 0, 2},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 2},
    {0, 2, 0, 2, -1, 2, 0, 2, 0, 2, 2, 4},
}};
constexpr Matrix R = {{
    {72, -34, 34, -68, 20, 12, 12, 4, 24, -48, -48, 96},
    {-34, 18, -16, 32, -10, -6, -6, -2, -11, 22, 23, -46},
    {34, -16, 18, -34, 10, 6, 6, 2, 11, -22, -23, 46},
    {-68, 32, -34, 68, -20, -12, -12, -4, -22, 44, 46, -92},
    {20, -10, 10, -20, 8, 4, 4, 0, 6, -12, -14, 28},
    {12, -6, 6, -12, 4, 4, 2, 0, 4, -8, -8, 16},
    {12, -6, 6, -12, 4, 2, 4, 2, 4, -8, -8, 16},
    {4, -2, 2, -4, 0, 0, 2, 4, 2, -4, -2, 4},
    {24, -11, 11, -22, 6, 4, 4, 2, 10, -18, -16, 32},
    {-48, 22, -22, 44, -12, -8, -8, -4, -18, 36, 32, -64},
    {-48, 23, -23, 46, -14, -8, -8, -2, -16, 32, 34, -66},
    {96, -46, 46, -92, 28, 16, 16, 4, 32, -64, -66, 132},
}};
int dot(const Vector& a, const Vector& b) {
    int s = 0;
    for (int i = 0; i < n; ++i) s += a[i]*b[i];
    return s;
}

Vector apply_matrix(const Matrix& a, const Vector& x) {
    Vector y;
    for (int i = 0; i < n; ++i) y[i] = dot(a[i], x);
    return y;
}

int mod4(int x) { return (x % 4 + 4) % 4; }

Vector residue(Vector x) {
    for (int& a : x) a = mod4(a);
    return x;
}

Vector add(Vector x, const Vector& y, int sign) {
    for (int i = 0; i < n; ++i) x[i] = mod4(x[i]+sign*y[i]);
    return x;
}

// Leading-principal-minor elimination. The minimum over the coordinates
// before i, with the tail fixed, is the quadratic form H[i]/den[i].
struct Ellipsoid {
    std::array<LongMatrix, n> H{};
    std::array<Number, n> den{};
    std::array<int, n> bound{};
    Vector x{};
    int limit;
    std::vector<std::vector<Vector>> vectors;
    explicit Ellipsoid(const Matrix& g, const Matrix& dual4, int m)
        : limit(m), vectors(m+1) {
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < n; ++j) {
                require(g[i][j] == g[j][i], "not symmetric");
                require(dot(g[i], dual4[j]) == 4*int(i == j), "inverse mismatch");
                H[0][i][j] = g[i][j];
            }
            // Cauchy: 4*x_i^2 <= m * (4*g^{-1})_ii.
            while (4*(bound[i]+1)*(bound[i]+1) <= m*dual4[i][i]) ++bound[i];
        }
        den[0] = 1;
        for (int i = 0; i < n; ++i) {
            const auto& a = H[i];
            require(a[i][i] > 0, "not positive definite");
            require(den[i] <= 1000000, "large denominator");
            for (const auto& row : a) {
                for (auto y : row) require(std::abs(y) < 10000000, "large entry");
            }
            if (i == n-1) break;
            Number s = den[i]*a[i][i];
            auto& b = H[i+1];
            Number common = s;
            for (int j = i+1; j < n; ++j) for (int k = i+1; k < n; ++k) {
                b[j][k] = a[j][k]*a[i][i]-a[j][i]*a[i][k];
                common = std::gcd(common, b[j][k]);
            }
            for (auto& row : b) for (auto& y : row) y /= common;
            den[i+1] = s/common;
        }
        visit(n-1);
    }

    void visit(int i) {
        const auto& a = H[i];
        Number b = 0, c = 0;
        for (int j = i+1; j < n; ++j) {
            b += 2*a[i][j]*x[j];
            for (int k = i+1; k < n; ++k) c += a[j][k]*x[j]*x[k];
        }
        for (x[i] = -bound[i]; x[i] <= bound[i]; ++x[i]) {
            Number t = (a[i][i]*x[i]+b)*x[i]+c;
            if (t > limit*den[i]) continue;
            if (i) visit(i-1);
            else vectors.at(t).push_back(x);
        }
    }
};

int weight(int x) {
    return int((x & 3) != 0)+int((x & 12) != 0)+int((x & 48) != 0);
}

int position(const Vector& y) {
    // The three pairs of bits are the three letters. Bit j of a mask
    // means that y_{j+1} is a summand, with the one-based paper convention.
    constexpr int sums[6] = {0x00c, 0x008, 0xb00, 0x406, 0x5e0, 0x0a6};
    int x = 0;
    for (int i = 0; i < 6; ++i) {
        int s = 0;
        for (int j = 0; j < n; ++j) if (sums[i] & (1 << j)) s += y[j];
        if (s % 2) x |= 1 << i;
    }
    return x;
}

int color(const Vector& r) {
    int a = 2*(r[1] % 2)+(r[8] % 2);
    require(a != 0, "unexpected class of order four");
    return a-1;
}

int parity(const Vector& x) {
    int t = 0;
    for (int i = 0; i < n; ++i) if (x[i] % 2) t |= 1 << i;
    return t;
}

struct Term {
    Vector y;
    int c;
    Mask bit;
};

void add_bad(Triple& result, const std::vector<Term>& terms, const Vector& v, int pairing) {
    for (const auto& t : terms) {
        if (std::abs(dot(t.y, v)) == pairing) result[t.c] |= t.bit;
    }
}

void check() {
    Ellipsoid dual(R, Q, 14);
    const auto& V = dual.vectors;
    // det Q = 1024 also follows from the product of the successive pivots.
    Ellipsoid lattice(Q, R, 18);
    Number num = 1, den = 1;
    for (int i = 0; i < n; ++i) {
        num *= lattice.H[i][i][i];
        den *= lattice.den[i];
        Number g = std::gcd(num, den);
        num /= g;
        den /= g;
    }
    require(num == 1024 && den == 1, "determinant");
    for (auto y : Q) require(!position(y), "label must factor through the discriminant group");
    std::map<Vector, int> minimum, multiplicity;
    std::map<std::array<int, 3>, int> histogram;
    for (int s = 0; s <= 14; ++s) for (const Vector& y : V[s]) {
        Vector r = residue(apply_matrix(R, y));
        minimum.emplace(r, s);
        if (minimum.at(r) == s) ++multiplicity[r];
    }
    for (auto [r, s] : minimum) {
        int order = 1;
        for (int i : r) order = std::max(order, 4/std::gcd(4, i));
        ++histogram[{order, s, multiplicity.at(r)}];
    }
    const std::map<std::array<int, 3>, int> expected = {
        {{1,0,1},1}, {{2,4,2},36}, {{2,8,16},108}, {{2,8,24},3},
        {{2,12,128},108}, {{4,6,4},384}, {{4,10,48},384}
    };
    require(minimum.size() == 1024 && histogram == expected, "dual table");
    std::cout << "order, four times minimum, multiplicity, classes\n";
    for (const auto& [k, count] : histogram) {
        std::cout << k[0] << " " << k[1] << " " << k[2] << " " << count << '\n';
    }

    std::array<std::map<int, Vector>, 3> labels;
    std::vector<Term> short_terms, long_terms;
    for (int s : {6, 14}) for (const Vector& y : V[s]) {
        Vector r = residue(apply_matrix(R, y));
        Vector z = add(Vector{}, r, -1);
        require(minimum.at(r) == 6, "wrong class");
        int i = position(y), c = color(r);
        if (z < r) continue; // test both signs by absolute values
        labels[c].emplace(i, r);
        require(labels[c].at(i) == r, "label collision");
        (s == 6 ? short_terms : long_terms).push_back({y, c, Mask(1) << i});
    }
    require(short_terms.size() == 768 && long_terms.size() == 50688, "dual shells");
    std::map<Mask, int> centers;
    for (int i = 0; i < 64; ++i) {
        Mask neighbors = 0;
        for (int j = 0; j < 64; ++j) if (weight(i^j) == 1) {
            neighbors |= Mask(1) << j;
            for (const auto& table : labels) for (int sign : {1, -1}) {
                require(minimum.at(add(table.at(i), table.at(j), sign)) == 4,
                        "neighbors do not give norm one");
            }
        }
        centers.emplace(neighbors, i);
    }
    require(centers.size() == 64, "neighborhoods");
    std::cout << "Signed pairs: 3 x 64, all neighbor conditions verified\n";

    std::array<std::vector<Vector>, 4096> by_parity;
    for (const auto& z : lattice.vectors[6]) by_parity[parity(z)].push_back(apply_matrix(Q, z));
    require(lattice.vectors[6].size() == 3072 && lattice.vectors[18].size() == 712704,
            "primal shells");
    std::set<Triple> visited;
    std::set<int> covered;
    int tried = 0;
    for (const auto& v : lattice.vectors[18]) {
        if (covered.size() == 4096) break;
        // A vector w of norm 8 with (v,w)=11 gives z=v-2w of norm 6
        // and (v,z)=-4. Conversely w=(v-z)/2 for such a z of the same parity.
        const auto& same = by_parity[parity(v)];
        if (std::any_of(same.begin(), same.end(),
                        [&](const auto& qz) { return dot(v, qz) == -4; })) continue;
        Triple a{};
        add_bad(a, short_terms, v, 4);
        // This is only a search for witnesses. Success for all 4096 ordered
        // pairs is checked independently of the pruning of the search.
        if (!visited.insert(a).second) continue;
        ++tried;
        add_bad(a, long_terms, v, 7);
        if (!centers.count(a[0]) || !centers.count(a[1]) || !centers.count(a[2])) continue;
        int x = centers.at(a[0]), y = centers.at(a[1]);
        if (centers.at(a[2]) == (x^y)) covered.insert(64*x+y);
    }
    std::cout << "Center pairs: " << covered.size() << ", full tests: " << tried << '\n';
    require(covered.size() == 4096, "missing witness");
}
}  // namespace

int main() { check(); }
