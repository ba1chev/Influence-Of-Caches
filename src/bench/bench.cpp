#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <algorithm>
#include <string>
#include <vector>

#include "../sorts/quicksort.hpp"
#include "../sorts/radixsort.hpp"
#include "../sorts/mergesort.hpp"
#include "../sorts/heapsort.hpp"
#include "distributions.hpp"
#include "timing.hpp"

namespace {
    constexpr double GHZ = 4.512;
    constexpr int TRIALS = 5;
    constexpr int WARMUP = 2;

    const std::vector<size_t> NS = {
        1u << 12, 1u << 14, 1u << 16, 1u << 18,
        1u << 20, 1u << 22, 1u << 24
    };

    const std::vector<std::string> ALGOS = {
        "std_sort", "qs_sedgewick", "qs_mtuned",
        "radix_naive", "radix_swc",
        "msort_base", "msort_tiled", "msort_multi",
        "heap_naive", "heap_tuned"
    };

    void runAlgorithm(const std::string& algorithm, std::vector<uint32_t>& inputVector) {
        if (algorithm == "std_sort") std::sort(inputVector.begin(), inputVector.end());
        else if (algorithm == "qs_sedgewick") sedgewickQuicksort(inputVector.begin(), inputVector.end());
        else if (algorithm == "qs_mtuned") mtunedQuicksort(inputVector.begin(), inputVector.end());
        else if (algorithm == "radix_naive") radixLsdNaive(inputVector);
        else if (algorithm == "radix_swc") radixLsdSwc(inputVector);
        else if (algorithm == "msort_base") baseMergesort(inputVector);
        else if (algorithm == "msort_tiled") tiledMergesort(inputVector);
        else if (algorithm == "msort_multi") multiMergesort(inputVector);
        else if (algorithm == "heap_naive") heapsortNaive(inputVector.begin(), inputVector.end());
        else if (algorithm == "heap_tuned") heapsortCacheTuned(inputVector.begin(), inputVector.end());
        else {
            std::fprintf(stderr, "unknown algo: %s\n", algorithm.c_str());
            std::exit(2);
        }
    }

    void runCell(const std::string& algo, size_t n, int trials, int warmup) {
        uint64_t seed = 0xC0FFEEULL ^ (uint64_t(n) * 2654435761ULL);
        auto orig = makeInput(n, Distribution::Uniform, seed);
        std::vector<uint32_t> work(n);

        for (int t = 0; t < warmup; t++) {
            std::memcpy(work.data(), orig.data(), n * sizeof(uint32_t));
            runAlgorithm(algo, work);
            doNotOptimize(work);
        }

        for (int t = 0; t < trials; t++) {
            std::memcpy(work.data(), orig.data(), n * sizeof(uint32_t));

            uint64_t startTime = nowNs();
            runAlgorithm(algo, work);
            doNotOptimize(work);
            uint64_t endTime = nowNs();
            uint64_t ns = endTime - startTime;

            bool ok = isSorted(work);
            double cpk = (double(ns) * GHZ) / double(n);
            uint64_t csum = checksum(work);

            std::printf("%s,%zu,uniform,%d,%llu,%llu,%.4f,%llu,%s,%d\n",
                algo.c_str(), n, t, (unsigned long long)seed,
                (unsigned long long)ns, cpk, (unsigned long long)csum,
                "warm", ok ? 1 : 0);
            std::fflush(stdout);
        }
    }
}

int main(int argc, char** argv) {
    std::printf("algorithm,n,distribution,trial,seed,wall_time_ns,"
                "cycles_per_key,checksum,cache_state,sorted_ok\n");

    if (argc == 4) {
        std::string algo = argv[1];
        size_t n = std::stoull(argv[2]);
        int trials = std::stoi(argv[3]);
        runCell(algo, n, trials, 0);
        return 0;
    }

    for (size_t n : NS) {
        for (const auto& algo : ALGOS) {
            runCell(algo, n, TRIALS, WARMUP);
        }
    }

    return 0;
}
