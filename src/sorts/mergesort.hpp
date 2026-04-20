#pragma once

#include <stddef.h>
#include <stdint.h>

#include <algorithm>
#include <vector>

#include "insertion_sort.hpp"

namespace detail {
    template <class T>
    inline void merge(T* data, T* aux, size_t low, size_t middle, size_t hight) {
        for (size_t k = low; k < hight; k++) {
            aux[k] = data[k];
        }

        size_t i = low, j = middle;

        for (size_t k = low; k < hight; k++) {
            if (i >= middle) {
                data[k] = aux[j++];
            }
            else if (j >= hight) {
                data[k] = aux[i++];
            }
            else if (aux[j] < aux[i]) {
                data[k] = aux[j++];
            }
            else {
                data[k] = aux[i++];
            }
        }
    }

    template <class T>
    void baseMsortRec(T* data, T* aux, size_t low, size_t hight) {
        if (hight - low <= 16) {
            insertionSort(data + low, data + hight);
            return;
        }

        size_t middle = low + (hight - low) / 2;

        // divide the array into two subarrays and recursively sort them
        baseMsortRec(data, aux, low, middle);
        baseMsortRec(data, aux, middle, hight);

        // merge the divided subarrays
        merge(data, aux, low, middle, hight);
    }
}

template <class T>
inline void baseMergesort(std::vector<T>& inputVector) {
    if (inputVector.size() < 2) return;
    std::vector<T> aux(inputVector.size());
    detail::baseMsortRec(inputVector.data(), aux.data(), size_t(0), inputVector.size());
}

template <class T>
inline void tiledMergesort(std::vector<T>& inputVector, size_t tileBytes = 8 * 1024 * 1024) {
    const size_t n = inputVector.size();
    if (n < 2) return;
    std::vector<T> aux(n);
    // approximately around 2 million
    // the idea is this: we divide the L2 cache into two parts — one holds the current state of the data
    // and the other holds the previous state (snapshot) -> more efficient computing
    const size_t m = std::max<size_t>(1, tileBytes / sizeof(T));

    // we compute a window with the size of the tile and basically iterate over the array
    for (size_t lowe = 0; lowe < n; lowe += m) {
        size_t hight = std::min(lowe + m, n);
        // sort the current tile (window)
        detail::baseMsortRec(inputVector.data(), aux.data(), lowe, hight);
    }

    // only the last computed tile remains hot in the cache, so this phase pays many cache misses
    for (size_t w = m; w < n; w *= 2) {
        for (size_t low = 0; low + w < n; low += 2 * w) {
            size_t middle = low + w;
            size_t hight  = std::min(low + 2 * w, n);

            // merge all sorted tiles
            detail::merge(inputVector.data(), aux.data(), low, middle, hight);
        }
    }
}

namespace detail {
    template <class T>
    struct HeapEntry {
        T key;
        uint32_t run;
    };

    template <class T>
    inline void heapSiftDown(HeapEntry<T>* heapEntry, int n, int i) {
        while (true) {
            int c0 = 4 * i + 1;
            if (c0 >= n) return;
            int best = c0;
            // upper bound for the 4th child
            // 4*i+1, 4*i+2, 4*i+3, 4*i+4
            int cEnd = std::min(c0 + 4, n);

            for (int c = c0 + 1; c < cEnd; c++) {
                if (heapEntry[c].key < heapEntry[best].key) best = c;
            }

            if (heapEntry[best].key < heapEntry[i].key) {
                std::swap(heapEntry[i], heapEntry[best]);
                i = best;
            } else {
                return;
            }
        }
    }

    template <class T>
    inline void heapBuild(HeapEntry<T>* heapEntry, int n) {
        for (int i = n / 4; i >= 0; i--) {
            heapSiftDown(heapEntry, n, i);
        }
    }
}

template <class T>
inline void multiMergesort(std::vector<T>& inputVector, size_t tileBytes = 8 * 1024 * 1024) {
    const size_t n = inputVector.size();
    if (n < 2) return;
    std::vector<T> aux(n);
    const size_t m = std::max<size_t>(1, tileBytes / sizeof(T));

    for (size_t low = 0; low < n; low += m) {
        size_t hi = std::min(low + m, n);
        detail::baseMsortRec(inputVector.data(), aux.data(), low, hi);
    }

    // number of sorted tiles (ceiling division — the last tile may be shorter than m)
    const size_t k = (n + m - 1) / m;
    if (k == 1) return;

    // cursor[i] = current position inside tile i, end[i] = where tile i ends
    std::vector<size_t> cursor(k), end(k);
    for (size_t i = 0; i < k; i++) {
        cursor[i] = i * m;
        end[i] = std::min(i * m + m, n);
    }

    std::vector<detail::HeapEntry<T>> heap;
    heap.reserve(k);

    // prime the heap with the first (smallest) element from each sorted tile
    for (size_t i = 0; i < k; i++) {
        heap.push_back({inputVector[cursor[i]++], static_cast<uint32_t>(i)});
    }

    detail::heapBuild(heap.data(), static_cast<int>(heap.size()));
    size_t out = 0;

    // classic k-way merge: extract the global minimum, refill from its tile, repeat
    while (!heap.empty()) {
        auto top = heap.front();
        aux[out++] = top.key;
        uint32_t r = top.run;

        // tile still has elements -> load the next one from it and re-heapify
        if (cursor[r] < end[r]) {
            heap.front() = {inputVector[cursor[r]++], r};
            detail::heapSiftDown(heap.data(), static_cast<int>(heap.size()), 0);
        } else {
            // tile is exhausted -> shrink the heap by moving the last entry into the root
            heap.front() = heap.back();
            heap.pop_back();

            if (!heap.empty()) {
                detail::heapSiftDown(heap.data(), static_cast<int>(heap.size()), 0);
            }
        }
    }

    inputVector.swap(aux);
}
