#pragma once

#include <stddef.h>
#include <stdint.h>

#include <array>
#include <cstring>
#include <vector>

namespace detail {
    inline void computeHistograms4x256(const uint32_t* data, size_t n, uint32_t counter[4][256]) {
        std::memset(counter, 0, sizeof(uint32_t) * 4 * 256);

        for (size_t i = 0; i < n; i++) {
            uint32_t v = data[i];
            counter[0][ v & 0xff] += 1;
            counter[1][(v >>  8) & 0xff] += 1;
            counter[2][(v >> 16) & 0xff] += 1;
            counter[3][(v >> 24) & 0xff] += 1;
        }
    }

    inline void exclusivePrefixSum256(uint32_t* row) {
        uint32_t sum = 0;

        for (int k = 0; k < 256; k++) {
            uint32_t c = row[k];
            row[k] = sum;
            sum += c;
        }
    }
}

inline void radixLsdNaive(std::vector<uint32_t>& inputVector) {
    const size_t n = inputVector.size();
    if (n < 2) return;

    std::vector<uint32_t> b(n);
    uint32_t counter[4][256];
    detail::computeHistograms4x256(inputVector.data(), n, counter);

    for (int p = 0; p < 4; p++) {
        detail::exclusivePrefixSum256(counter[p]);
    }

    auto pass = [&](const uint32_t* source, uint32_t* destination, int shift, int p) {
        for (size_t i = 0; i < n; i++) {
            uint32_t value = source[i];
            destination[counter[p][(value >> shift) & 0xff]++] = value;
        }
    };

    pass(inputVector.data(), b.data(), 0, 0);
    pass(b.data(), inputVector.data(), 8, 1);
    pass(inputVector.data(), b.data(), 16, 2);
    pass(b.data(), inputVector.data(), 24, 3);
}

inline void radixLsdSwc(std::vector<uint32_t>& inputVector) {
    constexpr int BUFFER = 16;
    const size_t n = inputVector.size();
    if (n < 2) return;

    std::vector<uint32_t> b(n);
    uint32_t counter[4][256];
    detail::computeHistograms4x256(inputVector.data(), n, counter);

    for (int p = 0; p < 4; p++) {
        detail::exclusivePrefixSum256(counter[p]);
    }

    alignas(64) uint32_t buf[256][BUFFER];
    int fill[256];

    auto pass = [&](const uint32_t* source, uint32_t* destination, int shift, int p) {
        std::memset(fill, 0, sizeof(fill));

        for (size_t i = 0; i < n; i++) {
            uint32_t value = source[i];
            unsigned k = (value >> shift) & 0xff;
            buf[k][fill[k]++] = value;

            if (fill[k] == BUFFER) {
                uint32_t off = counter[p][k];
                std::memcpy(&destination[off], buf[k], BUFFER * sizeof(uint32_t));
                counter[p][k] = off + BUFFER;
                fill[k] = 0;
            }
        }
        
        for (int k = 0; k < 256; k++) {
            int f = fill[k];

            if (f) {
                uint32_t off = counter[p][k];
                std::memcpy(&destination[off], buf[k], f * sizeof(uint32_t));
                counter[p][k] = off + f;
            }
        }
    };

    pass(inputVector.data(), b.data(), 0, 0);
    pass(b.data(), inputVector.data(), 8, 1);
    pass(inputVector.data(), b.data(), 16, 2);
    pass(b.data(), inputVector.data(), 24, 3);
}
