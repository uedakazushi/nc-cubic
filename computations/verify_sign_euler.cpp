// Finite part of the sign Euler criterion in nc-cubic.tex.
// Build using a standard C++17 compiler. No graph library or input files.
// We keep a covering list, not one representative per isomorphism class.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>

namespace {
using Integer = std::int64_t;
constexpr int limit = 11;
constexpr int subsets = 1 << limit;
using MaskTable = std::array<int, subsets>;
using VertexTable = std::array<int, limit>;

void require(bool test, const char *message) {
    if (!test) throw std::logic_error(message);
}

struct Census {
    int n;
    VertexTable degree{}, unused{}, row{};
    MaskTable size{}, first{}, image{};
    std::array<int, limit+1> power3{};
    Integer graphs = 0, hits = 0, checked = 0;

    explicit Census(int vertices) : n(vertices) {
        power3[0] = 1;
        for (int i = 0; i < n; ++i) {
            power3[i+1] = 3*power3[i];
            for (int s = 0; s < (1 << i); ++s) {
                int t = s | (1 << i);
                size[t] = size[s]+1;
                first[t] = s ? first[s] : i;
            }
        }
    }

    int principal_rank(int s) const {
        VertexTable pivot{};
        int rank = 0;
        for (int t = s; t; t &= t-1) {
            int v = row[first[t]] & s;
            while (v) {
                int i = first[v];
                if (!pivot[i]) {
                    pivot[i] = v;
                    ++rank;
                    break;
                }
                v ^= pivot[i];
            }
        }
        return rank;
    }

    // 4^n times the normalized alternating trace. For an even graph this
    // expression is nonnegative and requires only a subset and its image.
    Integer subset_sum() {
        Integer total = 1;
        for (int s = 1; s < (1 << n); ++s) {
            int h = image[s] = image[s & (s-1)] ^ row[first[s]];
            if (!(s & h)) total += Integer(power3[size[s]]) << size[h];
        }
        return total;
    }

    // Independent signed formula from the ranks of principal submatrices:
    // (-2)^n * sum_S (-3)^|S| * 2^(-rank(A_S)).
    Integer rank_sum() const {
        Integer total = 0;
        for (int s = 0; s < (1 << n); ++s) {
            Integer term = Integer(power3[size[s]]) << (n-principal_rank(s));
            total += ((n+size[s]) % 2 ? -term : term);
        }
        return total;
    }

    bool triangles() const {
        for (int i = 0; i < n; ++i) {
            if (size[row[i]] != 2) return false;
            for (int j = 0; j < n; ++j) {
                if ((row[i] & (1 << j)) &&
                    (row[i] | (1 << i)) != (row[j] | (1 << j))) return false;
            }
        }
        return true;
    }

    void finish() {
        ++graphs;
        Integer value = subset_sum();
        bool hit = value == (Integer(1) << (2*n));
        if (hit) ++hits;
        require(hit == triangles(), "triangle criterion failed");
        if (n <= 9 || graphs % 4093 == 0 || hit) {
            require(rank_sum() == value, "principal ranks disagree");
            ++checked;
        }
    }

    void visit(int i) {
        if (i == n) {
            finish();
            return;
        }
        choose(i, i+1, unused[i]);
    }

    void choose(int i, int j, int need) {
        if (need < 0 || need > n-j) return;
        if (j == n) {
            // For equal consecutive degrees, enforce decreasing lexicographic
            // rows after deleting the two entries for the vertices themselves.
            if (i && degree[i-1] == degree[i]) {
                int u = row[i-1] & ~(1 << i);
                int v = row[i] & ~(1 << (i-1));
                if (u != v && !(u & (1 << first[u ^ v]))) return;
            }
            visit(i+1);
            return;
        }
        // At this step row[j] contains only bits < i. Equality with row[j-1]
        // means in particular that the preceding column was not selected.
        bool tie = j > i+1 && degree[j] == degree[j-1] && row[j-1] == row[j];
        if (unused[j] && need && !tie) {
            row[j] |= 1 << i;
            row[i] |= 1 << j;
            --unused[j];
            choose(i, j+1, need-1);
            ++unused[j];
            row[i] ^= 1 << j;
            row[j] ^= 1 << i;
        }
        // At most n-i-2 vertices can still be joined to j if ij is absent.
        if (unused[j] <= n-i-2) choose(i, j+1, need);
    }

    void degrees(int i, int low) {
        if (i == n) {
            visit(0);
            return;
        }
        for (int k = low; k < n; k += 2) {
            degree[i] = unused[i] = k;
            degrees(i+1, k);
        }
    }
};
}  // namespace

int main() {
    const Integer counts[] = {0, 0, 0, 1, 1, 4, 10, 45, 292, 3511, 77567, 3167655};
    Integer total = 0, checked = 0;
    for (int m = 3; m <= limit; ++m) {
        Census c(m);
        c.degrees(0, 2);
        require(c.graphs == counts[m], "covering list size mismatch");
        require(c.hits == (m % 3 == 0), "unexpected number of equalities");
        std::cout << m << " vertices: " << c.graphs << " graphs, " << c.hits
                  << " equalities, " << c.checked << " rank checks" << std::endl;
        total += c.graphs;
        checked += c.checked;
    }
    std::cout << "Total graphs: " << total << ", rank checks: " << checked << '\n';
}
