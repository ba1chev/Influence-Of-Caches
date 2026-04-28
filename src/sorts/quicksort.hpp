#pragma once

#include <stddef.h>

#include <algorithm>
#include <iterator>

#include "insertion_sort.hpp"

namespace detail {
    template <class It>
    inline It median3Partition(It low, It hight) {
        It middle = low + (hight - low) / 2;
        hight -= 1;

        // sort low, middle, hight to pick median as pivot — avoids worst-case O(n²)
        if (*middle < *low) std::iter_swap(low, middle);
        if (*hight < *low) std::iter_swap(low, hight);
        if (*hight < *middle) std::iter_swap(middle, hight);

        // stash pivot at hight-1 so it stays out of the partitioning loop
        std::iter_swap(middle, hight - 1);
        auto pivot = *(hight - 1);
        It i = low, j = hight - 1;

        for (;;) {
            while (*++i < pivot) {}
            while (pivot < *--j) {}
            if (i >= j) break;
            std::iter_swap(i, j);
        }

        // place pivot in its final sorted position
        std::iter_swap(i, hight - 1);
        return i;
    }

    template <class It>
    void mtunedRecurse(It low, It hight, ptrdiff_t k) {
        while (hight - low > k) {
            It p = median3Partition(low, hight);

            // recurse into the smaller partition — limits stack depth to O(log n)
            if (p - low < hight - p) {
                mtunedRecurse(low, p, k);
                low = p + 1;
            } else {
                mtunedRecurse(p + 1, hight, k);
                hight = p;
            }
        }

        // insertion sort while the small partition is still hot in L1 cache
        insertionSort(low, hight);
    }

    template <class It>
    void sedgewickRecurse(It low, It hight, ptrdiff_t k) {
        while (hight - low > k) {
            It p = median3Partition(low, hight);
            
            if (p - low < hight - p) {
                sedgewickRecurse(low, p, k);
                low = p + 1;
            } else {
                sedgewickRecurse(p + 1, hight, k);
                hight = p;
            }
        }
        // small partitions are left unsorted — a single insertion sort pass at the end cleans up
    }
}

template <class It>
inline void mtunedQuicksort(It low, It hight, ptrdiff_t k = 16) {
    if (hight - low < 2) return;
    detail::mtunedRecurse(low, hight, k);
}

template <class It>
inline void sedgewickQuicksort(It low, It hight, ptrdiff_t k = 16) {
    if (hight - low < 2) return;
    detail::sedgewickRecurse(low, hight, k);
    // deferred insertion sort — data may have been evicted from cache by now
    insertionSort(low, hight);
}
