#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <algorithm>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

#include "../bench/distributions.hpp"
#include "../cache_sim/cache_stats.hpp"
#include "../cache_sim/cache_level.hpp"
#include "../cache_sim/hierarchy.hpp"
#include "../cache_sim/traced_sorts.hpp"

namespace {
    struct Args {
        std::vector<size_t> ns = {1u << 12, 1u << 14, 1u << 16, 1u << 18, 1u << 20};
        std::vector<Distribution> distributions = {Distribution::Uniform};
        std::vector<std::string> algorithms = {"qs_sedgewick", "qs_mtuned", "radix_naive", "radix_swc", "msort_base", "msort_tiled"};

        int trials = 1;
        size_t l1 = 128 * 1024; size_t l1Ways = 8;
        size_t l2 = 16 * 1024 * 1024; size_t l2Ways = 16;
        size_t slc = 24 * 1024 * 1024; size_t slcWays = 16;
        size_t lineBytes = 128;
    };

    std::vector<size_t> parseSizeList(const std::string& str) {
        std::vector<size_t> out;
        std::stringstream ss(str);
        std::string token;

        while (std::getline(ss, token, ',')) {
            if (!token.empty()) out.push_back(std::stoull(token));
        }

        return out;
    }

    std::vector<Distribution> parseDistList(const std::string& str) {
        std::vector<Distribution> out;
        std::stringstream ss(str);
        std::string token;

        while (std::getline(ss, token, ',')) {
            if (token == "uniform") out.push_back(Distribution::Uniform);
            else if (token == "sorted") out.push_back(Distribution::Sorted);
            else if (token == "reverse") out.push_back(Distribution::Reverse);
            else if (token == "nearly_sorted") out.push_back(Distribution::NearlySorted);
            else if (token == "few_unique") out.push_back(Distribution::FewUnique);
        }

        return out;
    }

    std::vector<std::string> parseStrList(const std::string& str) {
        std::vector<std::string> out;
        std::stringstream ss(str);
        std::string token;

        while (std::getline(ss, token, ',')) {
            if (!token.empty()) out.push_back(token);
        }

        return out;
    }

    Args parseArgs(int argc, char** argv) {
        Args arguments;

        for (int i = 1; i < argc; i++) {
            std::string k = argv[i];

            auto need = [&](const char* name) {
                if (i + 1 >= argc) {
                    std::fprintf(stderr, "missing value for %s\n", name);
                    std::exit(2);
                }

                return std::string(argv[++i]);
            };

            if (k == "--ns") arguments.ns = parseSizeList(need("--ns"));
            else if (k == "--ds") arguments.distributions = parseDistList(need("--ds"));
            else if (k == "--trials") arguments.trials = std::stoi(need("--trials"));
            else if (k == "--algos") arguments.algorithms = parseStrList(need("--algos"));
            else if (k == "--l1") arguments.l1 = std::stoull(need("--l1"));
            else if (k == "--l2") arguments.l2 = std::stoull(need("--l2"));
            else if (k == "--slc") arguments.slc = std::stoull(need("--slc"));
            else if (k == "--line") arguments.lineBytes = std::stoull(need("--line"));
            else if (k == "-h" || k == "--help") {
                std::fprintf(stderr, "usage: sim_bench [--ns CSV] [--ds CSV] [--trials N] " "[--algos CSV]\n");
                std::exit(0);
            } else {
                std::fprintf(stderr, "unknown arg: %s\n", k.c_str());
                std::exit(2);
            }
        }

        return arguments;
    }

    void runOne(const std::string& algorithm, std::vector<uint32_t> work, Hierarchy& hierarchy, 
        size_t n, Distribution distribution, int trial, uint64_t seed) {
        hierarchy.reset();

        if (algorithm == "qs_sedgewick") traced::quicksortSedgewick(work, hierarchy);
        else if (algorithm == "qs_mtuned") traced::quicksortMtuned(work, hierarchy);
        else if (algorithm == "radix_naive") traced::radixLsdNaive(work, hierarchy);
        else if (algorithm == "radix_swc") traced::radixLsdSwc(work, hierarchy);
        else if (algorithm == "msort_base") traced::baseMergesort(work, hierarchy);
        else if (algorithm == "msort_tiled") traced::tiledMergesort(work, hierarchy);
        else {
            std::fprintf(stderr, "unknown traced algo: %s\n", algorithm.c_str());
            std::exit(2);
        }

        bool ok = isSorted(work);
        auto& s1 = hierarchy.level1().statistics();
        auto& s2 = hierarchy.level2().statistics();
        auto& s3 = hierarchy.levelSlc().statistics();
        uint64_t total = hierarchy.totalReferences();

        std::printf("%s,%zu,%s,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu," 
            "%.6f,%.6f,%.6f,%d\n", algorithm.c_str(), n, distName(distribution), trial, (unsigned long long)seed, (unsigned long long)total,
            (unsigned long long)s1.hits, (unsigned long long)s1.misses, (unsigned long long)s2.hits, (unsigned long long)s2.misses,
            (unsigned long long)s3.hits, (unsigned long long)s3.misses, (unsigned long long)s3.evictions,
            double(s1.misses) / double(n), double(s2.misses) / double(n), double(s3.misses) / double(n), ok ? 1 : 0);
        std::fflush(stdout);
    }
}

int main(int argc, char** argv) {
    Args arguments = parseArgs(argc, argv);

    std::printf(
        "algorithm,n,distribution,trial,seed,total_refs,"
        "l1_hits,l1_misses,l2_hits,l2_misses,slc_hits,slc_misses,"
        "slc_evictions,l1_misses_per_key,l2_misses_per_key,"
        "slc_misses_per_key,sorted_ok\n");

    Hierarchy hierarchy(arguments.l1, arguments.l1Ways, arguments.l2, arguments.l2Ways, arguments.slc, arguments.slcWays, arguments.lineBytes);

    for (Distribution currentDistribution : arguments.distributions) {
        for (size_t n : arguments.ns) {
            uint64_t seed = 0xDADAULL ^ (uint64_t(n) * 2654435761ULL) ^ (uint64_t(int(currentDistribution)) << 17);
            auto orig = makeInput(n, currentDistribution, seed);

            for (const auto& currentAlgorithm : arguments.algorithms) {
                for (int t = 0; t < arguments.trials; t++) {
                    runOne(currentAlgorithm, orig, hierarchy, n, currentDistribution, t, seed);
                }
            }
        }
    }
    return 0;
}
