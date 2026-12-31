// Exact row reduction over a small prime field. Options -DTOR_PORTABLE
// (no intrinsics), -march=native (VNNI when supported). No floating point.
#pragma once
#ifdef NDEBUG
#error These computations require assertions
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <type_traits>
#include <vector>
#if defined(__AVX512VNNI__) && !defined(TOR_PORTABLE)
#include <immintrin.h>
#endif
using digit = unsigned char;
constexpr int rnd64(int v) {
    return (v + 63) & ~63;
}
template <int p>
void plus_product(const std::vector<digit *> &dest, const digit *left, int stride,
                  const std::vector<digit *> &right, int ld, int offset = 0) {
    // dest[:,offset:offset+ld] += left * right[:,offset:offset+ld].
    // The left matrix is zero-padded to a multiple of 4 columns.
    int m = dest.size(), k = right.size();
    if (!k || !m || !ld)
        return;
    assert(ld % 64 == 0 && k <= 512 && p <= 127 && stride % 4 == 0 && stride >= k);
#if defined(__AVX512VNNI__) && !defined(TOR_PORTABLE)
    alignas(64) digit buf[512 * 64];
    constexpr int BS = 7;
    constexpr unsigned vmax = 512 * (p - 1) * (p - 1) + p;
    static_assert(vmax < (1u << 24));
    for (int j = offset; j < offset + ld; j += 64) {
        // Interleave four right rows. The missing entries are multiplied
        // by zero, but fill them with zeros as well.
        for (int l = 0; l < k; l += 4) {
            digit *b = buf + l * 64;
            for (int h = 0; h < 4; ++h) {
                if (l + h < k) {
                    const digit *row = right[l + h] + j;
                    for (int x = 0; x < 64; ++x)
                        b[4 * x + h] = row[x];
                } else
                    for (int x = 0; x < 64; ++x)
                        b[4 * x + h] = 0;
            }
        }
        auto apply = [&](int i, auto len) {
            constexpr int b = decltype(len)::value;
            __m512i sums[b][4];
            for (int r = 0; r < b; ++r)
                for (int t = 0; t < 4; ++t)
                    sums[r][t] = _mm512_cvtepu8_epi32(_mm_loadu_si128(
                        reinterpret_cast<const __m128i *>(dest[i + r] + j + 16 * t)));
            for (int l = 0; l < k; l += 4) {
                __m512i blk[4];
                for (int t = 0; t < 4; ++t)
                    blk[t] = _mm512_load_si512(buf + 64 * (l + t));
                for (int r = 0; r < b; ++r) {
                    int c;
                    std::memcpy(&c, left + (i + r) * stride + l, 4);
                    __m512i a = _mm512_set1_epi32(c);
                    for (int t = 0; t < 4; ++t)
                        sums[r][t] = _mm512_dpbusd_epi32(sums[r][t], a, blk[t]);
                }
            }
            for (int r = 0; r < b; ++r)
                for (int t = 0; t < 4; ++t) {
                    // Keep integer division exact. GCC vectorizes division
                    // by this compile-time constant.
                    alignas(64) unsigned a[16];
                    _mm512_store_si512(a, sums[r][t]);
                    for (int h = 0; h < 16; ++h)
                        a[h] %= p;
                    _mm_storeu_si128(reinterpret_cast<__m128i *>(dest[i + r] + j + 16 * t),
                                     _mm512_cvtepi32_epi8(_mm512_load_si512(a)));
                }
        };
        int i = 0;
        for (; i + BS <= m; i += BS)
            apply(i, std::integral_constant<int, BS>{});
        for (; i < m; ++i)
            apply(i, std::integral_constant<int, 1>{});
    }
#else
    for (int i = 0; i < m; ++i) {
        for (int j = offset; j < offset + ld; j += 64) {
            unsigned tmp[64] = {};
            for (int l = 0; l < k; ++l) {
                unsigned c = left[i * stride + l];
                if (c)
                    for (int h = 0; h < 64; ++h)
                        tmp[h] += c * right[l][j + h];
            }
            for (int h = 0; h < 64; ++h)
                dest[i][j + h] = (tmp[h] + dest[i][j + h]) % p;
        }
    }
#endif
}
template <int p> struct Matrix {
    int m, n, ld;
    std::vector<digit> data;
    std::vector<digit *> rows;
    Matrix(int m_, int n_) : m(m_), n(n_), ld(rnd64(n)), data(size_t(m) * ld), rows(m) {
        for (int i = 0; i < m; ++i)
            rows[i] = data.data() + size_t(i) * ld;
    }
    Matrix(const Matrix &) = delete;
    Matrix(Matrix &&) = default;
    digit *operator[](int i) { return rows[i]; }
    digit *operator[](int i) const { return rows[i]; }
    void add(int i, int j, int v) {
        assert(i >= 0 && j >= 0 && i < m && j < n);
        auto &x = rows[i][j];
        x = (x + v + p) % p;
    }
    std::vector<int> piv, free;
    std::vector<std::array<int, 4>> blocks;
    int reduce(int width = 192) {
        // Pivot columns in blocks. Use only row operations. One identity
        // submatrix per block suffices for later back substitution.
        assert(width % 64 == 0 && width <= 512);
        assert(blocks.empty() && piv.empty() && free.empty());
        int rank = 0;
        for (int off = 0; off < n; off += width) {
            int w = std::min(width, n - off), W = rnd64(w);
            int k = 0;
            Matrix<p> sub(w, 2 * W);
            std::vector<int> indices;
            std::vector<digit> v(2 * W);
            for (int a = rank; a < m && k < w; ++a) {
                auto row = rows[a] + off;
                int first = 0;
                while (first < w && !row[first])
                    ++first;
                if (first == w)
                    continue;
                std::copy(row, row + w, v.begin());
                std::fill(v.begin() + w, v.end(), digit(0));
                v[W + k] = 1;
                for (int j = 0; j < k; ++j) {
                    int c = v[indices[j]];
                    if (c) {
                        auto src = sub[j];
                        for (int t = 0; t < 2 * W; ++t)
                            v[t] = (v[t] + (p - c) * src[t]) % p;
                    }
                }
                int h = 0;
                while (h < w && !v[h])
                    ++h;
                if (h == w)
                    continue;
                std::swap(rows[a], rows[rank + k]);
                indices.push_back(h);
                int inv = 1;
                while (v[h] * inv % p != 1)
                    ++inv;
                for (int t = 0; t < 2 * W; ++t)
                    sub[k][t] = v[t] * inv % p;
                for (int j = 0; j < k; ++j)
                    if (int c = sub[j][h]) {
                        for (int t = 0; t < 2 * W; ++t)
                            sub[j][t] = (sub[j][t] + (p - c) * sub[k][t]) % p;
                    }
                ++k;
            }
            std::vector<int> seen(w);
            for (auto h : indices) {
                piv.push_back(off + h);
                seen[h] = 1;
            }
            for (int h = 0; h < w; ++h)
                if (!seen[h])
                    free.push_back(off + h);
            if (!k)
                continue;
            blocks.push_back({off, w, rank, k});
            std::vector<digit *> basis(rows.begin() + rank, rows.begin() + rank + k);
            int end = ld;
            while (end > off + W) {
                bool nz = false;
                for (auto r : basis) {
                    for (int j = end - 64; j < end; ++j)
                        if (r[j]) {
                            nz = true;
                            break;
                        }
                    if (nz)
                        break;
                }
                if (nz)
                    break;
                end -= 64;
            }
            // Left invert pivot block. Split into column panels to bound memory.
            Matrix<p> id(k, W);
            for (int j = 0; j < k; ++j)
                std::copy(sub[j] + W, sub[j] + W + k, id[j]);
            Matrix<p> work(k, 4096);
            for (int j = off; j < end; j += 4096) {
                int ncol = std::min(4096, end - j);
                std::fill(work.data.begin(), work.data.end(), digit(0));
                std::vector<digit *> right;
                for (auto a : basis)
                    right.push_back(a + j);
                plus_product<p>(work.rows, id.data.data(), W, right, ncol);
                for (int i = 0; i < k; ++i)
                    std::copy(work[i], work[i] + ncol, basis[i] + j);
            }
            std::vector<digit *> dest;
            Matrix<p> coef(m - rank - k, W);
            for (int i = rank + k; i < m; ++i) {
                auto row = rows[i] + off;
                auto q = coef[dest.size()];
                int nz = 0;
                for (int h = 0; h < k; ++h) {
                    int x = row[indices[h]];
                    nz |= x;
                    q[h] = x ? p - x : 0;
                }
                if (nz)
                    dest.push_back(rows[i]);
            }
            plus_product<p>(dest, coef.data.data(), W, basis, end - off, off);
            for (int i = 0; i < k; ++i)
                for (int j = 0; j < k; ++j)
                    assert(basis[i][off + indices[j]] == (i == j));
            for (int i = rank + k; i < m; ++i)
                for (int j = 0; j < w; ++j)
                    assert(rows[i][off + j] == 0);
            rank += k;
        }
        assert(rank == int(piv.size()) && rank + int(free.size()) == n);
        return rank;
    }
    // Columns are a basis of the right kernel after reduce().
    Matrix nullvectors() const {
        Matrix out(n, free.size());
        for (int j = 0; j < int(free.size()); ++j)
            out[free[j]][j] = 1;
        for (int b = int(blocks.size()) - 1; b >= 0; --b) {
            auto [off, w, rank, k] = blocks[b];
            std::vector<digit *> dest;
            for (int i = 0; i < k; ++i)
                dest.push_back(out[piv[rank + i]]);
            for (int j = off; j < n; j += 256) {
                int nc = std::min(n - j, 256);
                Matrix<p> c(k, nc);
                for (int i = 0; i < k; ++i)
                    for (int y = 0; y < nc; ++y) {
                        int a = rows[rank + i][j + y];
                        c[i][y] = a ? p - a : 0;
                    }
                // Skip identity entries in the block being solved.
                if (j < off + w)
                    for (int i = 0; i < k; ++i) {
                        int a = piv[rank + i] - j;
                        if (a >= 0 && a < nc)
                            c[i][a] = 0;
                    }
                std::vector<digit *> right(out.rows.begin() + j, out.rows.begin() + j + nc);
                plus_product<p>(dest, c.data.data(), c.ld, right, out.ld);
            }
        }
        for (int i = 0; i < int(free.size()); ++i)
            for (int j = 0; j < int(free.size()); ++j)
                assert(out[free[i]][j] == (i == j));
        return out;
    }
};
