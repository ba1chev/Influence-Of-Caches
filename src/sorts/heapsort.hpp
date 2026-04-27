#pragma once

#include <algorithm>

namespace detail {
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

    for (ptrdiff_t i = n / 2 - 1; i >= 0; i--)
        detail::binaryHeapSiftDown(low, n, i);

    for (ptrdiff_t i = n - 1; i > 0; i--) {
        std::iter_swap(low, low + i);
        detail::binaryHeapSiftDown(low, i, 0);
    }
}

template <class It>
inline void heapsortCacheTuned(It low, It hight) {
    ptrdiff_t n = hight - low;
    if (n < 2) return;

    for (ptrdiff_t i = (n - 2) / 4; i >= 0; i--)
        detail::quadHeapSiftDown(low, n, i);

    for (ptrdiff_t i = n - 1; i > 0; i--) {
        std::iter_swap(low, low + i);
        detail::quadHeapSiftDown(low, i, 0);
    }
}
