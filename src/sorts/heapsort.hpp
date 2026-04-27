#pragma once

#include <algorithm>

namespace detail {
    // binary heap: children at 2i+1, 2i+2 — each sift traverses O(log₂ n) levels,
    // jumping to distant array positions that likely map to different cache lines
    template <class It>
    void binaryHeapSiftDown(It data, ptrdiff_t n, ptrdiff_t i) {
        for (;;) {
            ptrdiff_t left = 2 * i + 1;
            if (left >= n) return;
            ptrdiff_t best = left;
            ptrdiff_t right = left + 1;

            if (right < n && *(data + best) < *(data + right))
                best = right;

            if (*(data + i) < *(data + best)) {
                std::iter_swap(data + i, data + best);
                i = best;
            } else {
                return;
            }
        }
    }

    // 4-ary heap: children at 4i+1..4i+4 — halves tree depth vs binary,
    // so each sift touches fewer cache lines (LaMarca & Ladner's cache-tuned variant)
    template <class It>
    void quadHeapSiftDown(It data, ptrdiff_t n, ptrdiff_t i) {
        for (;;) {
            ptrdiff_t c0 = 4 * i + 1;
            if (c0 >= n) return;
            ptrdiff_t best = c0;
            ptrdiff_t cEnd = std::min(c0 + 4, n);

            for (ptrdiff_t c = c0 + 1; c < cEnd; c++) {
                if (*(data + best) < *(data + c))
                    best = c;
            }

            if (*(data + i) < *(data + best)) {
                std::iter_swap(data + i, data + best);
                i = best;
            } else {
                return;
            }
        }
    }
}

template <class It>
inline void heapsortNaive(It low, It hight) {
    ptrdiff_t n = hight - low;
    if (n < 2) return;

    // Floyd's bottom-up heap construction — O(n)
    for (ptrdiff_t i = n / 2 - 1; i >= 0; i--)
        detail::binaryHeapSiftDown(low, n, i);

    // extract-max loop: swap root to end, shrink heap, restore heap property
    for (ptrdiff_t i = n - 1; i > 0; i--) {
        std::iter_swap(low, low + i);
        detail::binaryHeapSiftDown(low, i, 0);
    }
}

template <class It>
inline void heapsortCacheTuned(It low, It hight) {
    ptrdiff_t n = hight - low;
    if (n < 2) return;

    // 4-ary heap build — last internal node is at (n-2)/4
    for (ptrdiff_t i = (n - 2) / 4; i >= 0; i--)
        detail::quadHeapSiftDown(low, n, i);

    for (ptrdiff_t i = n - 1; i > 0; i--) {
        std::iter_swap(low, low + i);
        detail::quadHeapSiftDown(low, i, 0);
    }
}
