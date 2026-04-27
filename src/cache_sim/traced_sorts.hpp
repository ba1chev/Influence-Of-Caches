#pragma once

#include <stddef.h>
#include <stdint.h>

#include <algorithm>
#include <cstring>
#include <utility>
#include <vector>

#include "cache_stats.hpp"
#include "cache_level.hpp"
#include "hierarchy.hpp"

namespace traced {
    inline uint32_t traceLoad(const uint32_t* data, size_t index, Hierarchy& hierarchy) {
        hierarchy.access(reinterpret_cast<uint64_t>(data + index));
        return data[index];
    }

    inline void traceStore(uint32_t* data, size_t index, uint32_t value, Hierarchy& hierarchy) {
        hierarchy.access(reinterpret_cast<uint64_t>(data + index));
        data[index] = value;
    }

    inline void traceSwap(uint32_t* data, size_t leftIndex, size_t rightIndex, Hierarchy& hierarchy) {
        if (leftIndex == rightIndex) return;
        uint32_t loadedData1 = traceLoad(data, leftIndex, hierarchy);
        uint32_t loadedData2= traceLoad(data, rightIndex, hierarchy);

        traceStore(data, leftIndex, loadedData2, hierarchy);
        traceStore(data, rightIndex, loadedData1, hierarchy);
    }

    inline void tInsertion(uint32_t* data, size_t low, size_t hight, Hierarchy& hierarchy) {
        for (size_t i = low + 1; i < hight; i++) {
            uint32_t x = traceLoad(data, i, hierarchy);
            size_t j = i;

            while (j > low) {
                uint32_t prev = traceLoad(data, j - 1, hierarchy);
                if (!(x < prev)) break;
                traceStore(data, j, prev, hierarchy);
                j -= 1;
            }

            traceStore(data, j, x, hierarchy);
        }
    }

    inline size_t tPartition(uint32_t* data, size_t low, size_t hight, Hierarchy& hierarchy) {
        size_t middle = low + (hight - low) / 2;
        hight -= 1;
        uint32_t va = traceLoad(data, low, hierarchy);
        uint32_t vm = traceLoad(data, middle, hierarchy);
        uint32_t vh = traceLoad(data, hight, hierarchy);

        if (vm < va) { traceSwap(data, low, middle, hierarchy); std::swap(va, vm); }
        if (vh < va) { traceSwap(data, low, hight, hierarchy);  std::swap(va, vh); }
        if (vh < vm) { traceSwap(data, middle, hight, hierarchy); std::swap(vm, vh); }

        traceSwap(data, middle, hight - 1, hierarchy);
        uint32_t pivot = traceLoad(data, hight - 1, hierarchy);
        size_t i = low, j = hight - 1;

        for (;;) {
            do { ++i; } while (traceLoad(data, i, hierarchy) < pivot);
            do { --j; } while (pivot < traceLoad(data, j, hierarchy));
            if (i >= j) break;
            traceSwap(data, i, j, hierarchy);
        }

        traceSwap(data, i, hight - 1, hierarchy);
        return i;
    }

    inline void tQsMtuned(uint32_t* data, size_t low, size_t hight, size_t k, Hierarchy& hierarchy) {
        while (hight - low > k) {
            size_t p = tPartition(data, low, hight, hierarchy);
            if (p - low < hight - p) {
                tQsMtuned(data, low, p, k, hierarchy);
                low = p + 1;
            } else {
                tQsMtuned(data, p + 1, hight, k, hierarchy);
                hight = p;
            }
        }

        tInsertion(data, low, hight, hierarchy);
    }

    inline void tQsSedgewick(uint32_t* data, size_t low, size_t hight, size_t k, Hierarchy& hierarchy) {
        while (hight - low > k) {
            size_t p = tPartition(data, low, hight, hierarchy);
            if (p - low < hight - p) {
                tQsSedgewick(data, low, p, k, hierarchy);
                low = p + 1;
            } else {
                tQsSedgewick(data, p + 1, hight, k, hierarchy);
                hight = p;
            }
        }
    }

    inline void quicksortMtuned(std::vector<uint32_t>& inputVector, Hierarchy& hierarchy, size_t k = 16) {
        if (inputVector.size() < 2) return;
        tQsMtuned(inputVector.data(), 0, inputVector.size(), k, hierarchy);
    }

    inline void quicksortSedgewick(std::vector<uint32_t>& inputVector, Hierarchy& hierarchy, size_t k = 16) {
        if (inputVector.size() < 2) return;
        tQsSedgewick(inputVector.data(), 0, inputVector.size(), k, hierarchy);
        tInsertion(inputVector.data(), 0, inputVector.size(), hierarchy);
    }

    inline void radixLsdNaive(std::vector<uint32_t>& inputVector, Hierarchy& hierarchy) {
        const size_t n = inputVector.size();
        if (n < 2) return;
        std::vector<uint32_t> b(n);
        uint32_t counter[4][256];
        std::memset(counter, 0, sizeof(counter));

        for (size_t i = 0; i < n; i++) {
            uint32_t loadedValue = traceLoad(inputVector.data(), i, hierarchy);
            counter[0][ loadedValue & 0xff] += 1;
            counter[1][(loadedValue >>  8) & 0xff] += 1;
            counter[2][(loadedValue >> 16) & 0xff] += 1;
            counter[3][(loadedValue >> 24) & 0xff] += 1;
        }

        for (int p = 0; p < 4; p++) {
            uint32_t s = 0;

            for (int k = 0; k < 256; k++) {
                uint32_t c = counter[p][k];
                counter[p][k] = s;
                s += c;
            }
        }

        auto pass = [&](uint32_t* src, uint32_t* dst, int shift, int p) {
            for (size_t i = 0; i < n; i++) {
                uint32_t laodedValue = traceLoad(src, i, hierarchy);
                unsigned k = (laodedValue >> shift) & 0xff;
                traceStore(dst, counter[p][k]++, laodedValue, hierarchy);
            }
        };

        pass(inputVector.data(), b.data(), 0, 0);
        pass(b.data(), inputVector.data(), 8, 1);
        pass(inputVector.data(), b.data(), 16, 2);
        pass(b.data(), inputVector.data(), 24, 3);
    }

    inline void radixLsdSwc(std::vector<uint32_t>& inputVector, Hierarchy& hierarchy) {
        constexpr int BUFFER = 16;
        const size_t n = inputVector.size();
        if (n < 2) return;

        std::vector<uint32_t> b(n);
        uint32_t counter[4][256];
        std::memset(counter, 0, sizeof(counter));

        for (size_t i = 0; i < n; i++) {
            uint32_t loadedValue = traceLoad(inputVector.data(), i, hierarchy);
            counter[0][ loadedValue & 0xff] += 1;
            counter[1][(loadedValue >>  8) & 0xff] += 1;
            counter[2][(loadedValue >> 16) & 0xff] += 1;
            counter[3][(loadedValue >> 24) & 0xff] += 1;
        }

        for (int p = 0; p < 4; p++) {
            uint32_t s = 0;

            for (int k = 0; k < 256; k++) {
                uint32_t c = counter[p][k];
                counter[p][k] = s;
                s += c;
            }
        }

        alignas(64) uint32_t buf[256][BUFFER];
        int fill[256];

        auto pass = [&](uint32_t* source, uint32_t* destination, int shift, int p) {
            std::memset(fill, 0, sizeof(fill));

            for (size_t i = 0; i < n; i++) {
                uint32_t loadedValue = traceLoad(source, i, hierarchy);
                unsigned k = (loadedValue >> shift) & 0xff;
                buf[k][fill[k]++] = loadedValue;

                if (fill[k] == BUFFER) {
                    uint32_t off = counter[p][k];

                    for (int bi = 0; bi < BUFFER; bi++) {
                        traceStore(destination, off + bi, buf[k][bi], hierarchy);
                    }

                    counter[p][k] = off + BUFFER;
                    fill[k] = 0;
                }
            }

            for (int k = 0; k < 256; k++) {
                int f = fill[k];
                if (!f) continue;
                uint32_t off = counter[p][k];

                for (int bi = 0; bi < f; bi++) {
                    traceStore(destination, off + bi, buf[k][bi], hierarchy);
                }

                counter[p][k] = off + f;
            }
        };

        pass(inputVector.data(), b.data(),  0, 0);
        pass(b.data(), inputVector.data(),  8, 1);
        pass(inputVector.data(), b.data(), 16, 2);
        pass(b.data(), inputVector.data(), 24, 3);
    }

    inline void tMerge(uint32_t* data, uint32_t* aux, size_t low, size_t middle, size_t hight, Hierarchy& hierarchy) {
        for (size_t k = low; k < hight; k++) {
            uint32_t v = traceLoad(data, k, hierarchy);
            traceStore(aux, k, v, hierarchy);
        }

        size_t i = low, j = middle;

        for (size_t k = low; k < hight; k++) {
            if (i >= middle) {
                uint32_t v = traceLoad(aux, j, hierarchy); traceStore(data, k, v, hierarchy); j += 1;
            } else if (j >= hight) {
                uint32_t v = traceLoad(aux, i, hierarchy); traceStore(data, k, v, hierarchy); i += 1;
            } else {
                uint32_t vi = traceLoad(aux, i, hierarchy);
                uint32_t vj = traceLoad(aux, j, hierarchy);
                if (vj < vi) { traceStore(data, k, vj, hierarchy); j += 1; }
                else { traceStore(data, k, vi, hierarchy); i += 1; }
            }
        }
    }

    inline void tMsortRec(uint32_t* data, uint32_t* aux, size_t low, size_t hight, Hierarchy& hierarchy) {
        if (hight - low <= 16) {
            tInsertion(data, low, hight, hierarchy);
            return;
        }

        size_t middle = low + (hight - low) / 2;
        tMsortRec(data, aux, low, middle, hierarchy);
        tMsortRec(data, aux, middle, hight, hierarchy);
        tMerge(data, aux, low, middle, hight, hierarchy);
    }

    inline void baseMergesort(std::vector<uint32_t>& inputVector, Hierarchy& hierarchy) {
        if (inputVector.size() < 2) return;
        std::vector<uint32_t> aux(inputVector.size());
        tMsortRec(inputVector.data(), aux.data(), 0, inputVector.size(), hierarchy);
    }

    inline void tiledMergesort(std::vector<uint32_t>& inputVector, Hierarchy& hierarchy, size_t tileBytes = 8 * 1024 * 1024) {
        const size_t n = inputVector.size();
        if (n < 2) return;

        std::vector<uint32_t> aux(n);
        const size_t m = std::max<size_t>(1, tileBytes / sizeof(uint32_t));

        for (size_t low = 0; low < n; low += m) {
            size_t hight = std::min(low + m, n);
            tMsortRec(inputVector.data(), aux.data(), low, hight, hierarchy);
        }

        for (size_t w = m; w < n; w *= 2) {
            for (size_t low = 0; low + w < n; low += 2 * w) {
                size_t middle = low + w;
                size_t hight  = std::min(low + 2 * w, n);
                tMerge(inputVector.data(), aux.data(), low, middle, hight, hierarchy);
            }
        }
    }

    struct HeapEntry {
    public:
        uint32_t key;
        uint32_t run;
    };

    inline void heapSiftDown(HeapEntry* heap, int n, int i) {
        while (true) {
            int c0 = 4 * i + 1;
            if (c0 >= n) return;
            int best = c0;
            int cEnd = std::min(c0 + 4, n);

            for (int c = c0 + 1; c < cEnd; c++) {
                if (heap[c].key < heap[best].key) best = c;
            }

            if (heap[best].key < heap[i].key) {
                std::swap(heap[i], heap[best]);
                i = best;
            } else {
                return;
            }
        }
    }

    inline void heapBuild(HeapEntry* heap, int n) {
        for (int i = n / 4; i >= 0; i--) {
            heapSiftDown(heap, n, i);
        }
    }

    inline void multiMergesort(std::vector<uint32_t>& inputVector, Hierarchy& hierarchy, size_t tileBytes = 8 * 1024 * 1024) {
        const size_t n = inputVector.size();
        if (n < 2) return;

        std::vector<uint32_t> aux(n);
        const size_t m = std::max<size_t>(1, tileBytes / sizeof(uint32_t));

        for (size_t low = 0; low < n; low += m) {
            size_t hi = std::min(low + m, n);
            tMsortRec(inputVector.data(), aux.data(), low, hi, hierarchy);
        }

        const size_t k = (n + m - 1) / m;
        if (k == 1) return;

        std::vector<size_t> cursor(k), end(k);
        for (size_t i = 0; i < k; i++) {
            cursor[i] = i * m;
            end[i] = std::min(i * m + m, n);
        }

        std::vector<HeapEntry> heap;
        heap.reserve(k);

        for (size_t i = 0; i < k; i++) {
            uint32_t v = traceLoad(inputVector.data(), cursor[i], hierarchy);
            cursor[i]++;
            heap.push_back({v, static_cast<uint32_t>(i)});
        }

        heapBuild(heap.data(), static_cast<int>(heap.size()));
        size_t out = 0;

        while (!heap.empty()) {
            auto top = heap.front();
            traceStore(aux.data(), out, top.key, hierarchy);
            out++;
            uint32_t r = top.run;

            if (cursor[r] < end[r]) {
                uint32_t v = traceLoad(inputVector.data(), cursor[r], hierarchy);
                cursor[r]++;
                heap.front() = {v, r};
                heapSiftDown(heap.data(), static_cast<int>(heap.size()), 0);
            } else {
                heap.front() = heap.back();
                heap.pop_back();

                if (!heap.empty()) {
                    heapSiftDown(heap.data(), static_cast<int>(heap.size()), 0);
                }
            }
        }

        inputVector.swap(aux);
    }

    inline void tBinaryHeapSiftDown(uint32_t* data, size_t n, size_t i, Hierarchy& hierarchy) {
        for (;;) {
            size_t left = 2 * i + 1;
            if (left >= n) return;
            size_t best = left;
            size_t right = left + 1;

            uint32_t vBest = traceLoad(data, best, hierarchy);
            if (right < n) {
                uint32_t vRight = traceLoad(data, right, hierarchy);
                if (vBest < vRight) { best = right; vBest = vRight; }
            }

            uint32_t vi = traceLoad(data, i, hierarchy);
            if (vi < vBest) {
                traceStore(data, i, vBest, hierarchy);
                traceStore(data, best, vi, hierarchy);
                i = best;
            } else {
                return;
            }
        }
    }

    inline void tQuadHeapSiftDown(uint32_t* data, size_t n, size_t i, Hierarchy& hierarchy) {
        for (;;) {
            size_t c0 = 4 * i + 1;
            if (c0 >= n) return;
            size_t best = c0;
            size_t cEnd = std::min(c0 + 4, n);

            uint32_t vBest = traceLoad(data, best, hierarchy);
            for (size_t c = c0 + 1; c < cEnd; c++) {
                uint32_t vc = traceLoad(data, c, hierarchy);
                if (vBest < vc) { best = c; vBest = vc; }
            }

            uint32_t vi = traceLoad(data, i, hierarchy);
            if (vi < vBest) {
                traceStore(data, i, vBest, hierarchy);
                traceStore(data, best, vi, hierarchy);
                i = best;
            } else {
                return;
            }
        }
    }

    inline void heapsortNaive(std::vector<uint32_t>& inputVector, Hierarchy& hierarchy) {
        size_t n = inputVector.size();
        if (n < 2) return;
        uint32_t* data = inputVector.data();

        for (size_t i = n / 2; i-- > 0;)
            tBinaryHeapSiftDown(data, n, i, hierarchy);

        for (size_t i = n - 1; i > 0; i--) {
            uint32_t v0 = traceLoad(data, 0, hierarchy);
            uint32_t vi = traceLoad(data, i, hierarchy);
            traceStore(data, 0, vi, hierarchy);
            traceStore(data, i, v0, hierarchy);
            tBinaryHeapSiftDown(data, i, 0, hierarchy);
        }
    }

    inline void heapsortCacheTuned(std::vector<uint32_t>& inputVector, Hierarchy& hierarchy) {
        size_t n = inputVector.size();
        if (n < 2) return;
        uint32_t* data = inputVector.data();

        for (size_t i = (n - 2) / 4 + 1; i-- > 0;)
            tQuadHeapSiftDown(data, n, i, hierarchy);

        for (size_t i = n - 1; i > 0; i--) {
            uint32_t v0 = traceLoad(data, 0, hierarchy);
            uint32_t vi = traceLoad(data, i, hierarchy);
            traceStore(data, 0, vi, hierarchy);
            traceStore(data, i, v0, hierarchy);
            tQuadHeapSiftDown(data, i, 0, hierarchy);
        }
    }
}
