#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

#include <algorithm>
#include <chrono>
#include <cstring>
#include <vector>

#include "../bench/timing.hpp"

namespace {
    constexpr size_t MAX_BYTES = 256ull << 20; // 256 MiB
    constexpr size_t MIN_BYTES = 32 << 10; // 32 KiB

    __attribute__((noinline))
    uint64_t runPass(const int32_t* data, size_t nElems, size_t strideElems) {
        // fictive variable — the compiler will remove the loop if it is not useful in some way
        uint64_t accumulator = 0;
        size_t currentIndex = 0;
        
        for (; currentIndex + 8 * strideElems < nElems; currentIndex += 8 * strideElems) {
            accumulator += data[currentIndex + 0 * strideElems];
            accumulator += data[currentIndex + 1 * strideElems];
            accumulator += data[currentIndex + 2 * strideElems];
            accumulator += data[currentIndex + 3 * strideElems];
            accumulator += data[currentIndex + 4 * strideElems];
            accumulator += data[currentIndex + 5 * strideElems];
            accumulator += data[currentIndex + 6 * strideElems];
            accumulator += data[currentIndex + 7 * strideElems];
        }

        for (; currentIndex < nElems; currentIndex += strideElems) {
            accumulator += data[currentIndex];
        }

        return accumulator;
    }
}

int main() {
    std::vector<int32_t> buffer(MAX_BYTES / sizeof(int32_t));

    for (size_t i = 0; i < buffer.size(); i++) {
        buffer[i] = static_cast<int32_t>(i);
    }

    std::printf("working_set_bytes,stride_bytes,gibyte_per_s\n");
    std::vector<size_t> sizes;

    for (size_t s = MIN_BYTES; s <= MAX_BYTES; s *= 2) {
        sizes.push_back(s);
    }

    std::vector<size_t> stridesB = {4, 8, 16, 32, 64, 128, 256, 512, 1024};

    for (size_t bytes : sizes) {
        size_t nElems = bytes / sizeof(int32_t);
        for (size_t sB : stridesB) {
            size_t strideElems = sB / sizeof(int32_t);
            if (strideElems == 0) strideElems = 1;

            // inline assembly operation for telling the compiler that the value is important to us
            volatile uint64_t sink = 0;
            // pre-caching in L1 (reduce cache misses)
            sink += runPass(buffer.data(), nElems, strideElems);

            uint64_t startTime = nowNs();
            uint64_t bytesTouched = 0;

            // at least 10x the OS scheduler quantum: 1ms -> 0.1, so 50ms -> 5
            while ((nowNs() - startTime) < 50'000'000ULL) {
                sink += runPass(buffer.data(), nElems, strideElems);
                bytesTouched += (nElems / strideElems) * sizeof(int32_t);
            }

            uint64_t endTime = nowNs();
            // tells the compiler that there is some external usage of this value (could be modified at some point)
            doNotOptimize(sink);

            // some maths
            double secs = double(endTime - startTime) * 1e-9;
            double gibS = (double(bytesTouched) / (1024.0 * 1024.0 * 1024.0)) / secs;
            std::printf("%zu,%zu,%.3f\n", bytes, sB, gibS);
            std::fflush(stdout);
        }
    }

    return 0;
}
