#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

#include <algorithm>
#include <string>
#include <vector>

#include "../bench/distributions.hpp"
#include "../cache_sim/cache_stats.hpp"
#include "../cache_sim/cache_level.hpp"
#include "../cache_sim/hierarchy.hpp"
#include "../cache_sim/traced_sorts.hpp"

namespace {
    const std::vector<size_t> NS = {
        1u << 12, 1u << 14, 1u << 16, 1u << 18, 1u << 20, 1u << 22
    };

    const std::vector<std::string> ALGOS = {
        "qs_sedgewick", "qs_mtuned",
        "radix_naive", "radix_swc",
        "msort_base", "msort_tiled", "msort_multi",
        "heap_naive", "heap_tuned"
    };

    void runOne(const std::string& algorithm, std::vector<uint32_t> work,
                Hierarchy& hierarchy, size_t n, uint64_t seed) {
        hierarchy.reset();

        if (algorithm == "qs_sedgewick") traced::quicksortSedgewick(work, hierarchy);
        else if (algorithm == "qs_mtuned") traced::quicksortMtuned(work, hierarchy);
        else if (algorithm == "radix_naive") traced::radixLsdNaive(work, hierarchy);
        else if (algorithm == "radix_swc") traced::radixLsdSwc(work, hierarchy);
        else if (algorithm == "msort_base") traced::baseMergesort(work, hierarchy);
        else if (algorithm == "msort_tiled") traced::tiledMergesort(work, hierarchy);
        else if (algorithm == "msort_multi") traced::multiMergesort(work, hierarchy);
        else if (algorithm == "heap_naive") traced::heapsortNaive(work, hierarchy);
        else if (algorithm == "heap_tuned") traced::heapsortCacheTuned(work, hierarchy);
        else {
            std::fprintf(stderr, "unknown traced algo: %s\n", algorithm.c_str());
            return;
        }

        bool ok = isSorted(work);
        auto& s1 = hierarchy.level1().statistics();
        auto& s2 = hierarchy.level2().statistics();
        auto& s3 = hierarchy.levelSlc().statistics();
        uint64_t total = hierarchy.totalReferences();

        std::printf("%s,%zu,uniform,0,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,"
            "%.6f,%.6f,%.6f,%d\n",
            algorithm.c_str(), n, (unsigned long long)seed,
            (unsigned long long)total,
            (unsigned long long)s1.hits, (unsigned long long)s1.misses,
            (unsigned long long)s2.hits, (unsigned long long)s2.misses,
            (unsigned long long)s3.hits, (unsigned long long)s3.misses,
            (unsigned long long)s3.evictions,
            double(s1.misses) / double(n),
            double(s2.misses) / double(n),
            double(s3.misses) / double(n),
            ok ? 1 : 0);
        std::fflush(stdout);
    }
}

int main() {
    std::printf(
        "algorithm,n,distribution,trial,seed,total_refs,"
        "l1_hits,l1_misses,l2_hits,l2_misses,slc_hits,slc_misses,"
        "slc_evictions,l1_misses_per_key,l2_misses_per_key,"
        "slc_misses_per_key,sorted_ok\n");

    Hierarchy hierarchy;

    for (size_t n : NS) {
        uint64_t seed = 0xDADAULL ^ (uint64_t(n) * 2654435761ULL);
        auto orig = makeInput(n, Distribution::Uniform, seed);

        for (const auto& algo : ALGOS) {
            runOne(algo, orig, hierarchy, n, seed);
        }
    }

    return 0;
}
