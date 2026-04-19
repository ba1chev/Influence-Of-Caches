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

#include "../sorts/quicksort.hpp"
#include "../sorts/radixsort.hpp"
#include "../sorts/mergesort.hpp"
#include "distributions.hpp"
#include "timing.hpp"

namespace {
    struct Args {
        std::vector<size_t> ns = {1u << 12, 1u << 14, 1u << 16, 1u << 18, 1u << 20, 1u << 22, 1u << 24};
        std::vector<Distribution> distributions = {Distribution::Uniform};
        int trials = 5;
        int warmup = 2;
        bool cold = false;
        double ghz = 4.512;

        std::vector<std::string> algorithms = {
            "std_sort",
            "qs_sedgewick",
            "qs_mtuned",
            "radix_naive",
            "radix_swc",
            "msort_base",
            "msort_tiled",
            "msort_multi"};
    };

    std::vector<size_t> parseSizeList(const std::string& str) {
        std::vector<size_t> out;
        std::stringstream ss(str);
        std::string token;

        while (std::getline(ss, token, ',')) {
            if (!token.empty()) {
                out.push_back(static_cast<size_t>(std::stoull(token)));
            }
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
            else if (k == "--warmup") arguments.warmup = std::stoi(need("--warmup"));
            else if (k == "--cold") arguments.cold = true;
            else if (k == "--ghz") arguments.ghz = std::stod(need("--ghz"));
            else if (k == "--algos") arguments.algorithms = parseStrList(need("--algos"));
            else if (k == "-h" || k == "--help") {
                std::fprintf(stderr, "usage: bench [--ns CSV] [--ds CSV] [--trials N] " "[--warmup N] [--cold] [--ghz F] [--algos CSV]\n");
                std::exit(0);
            } else {
                std::fprintf(stderr, "unknown arg: %s\n", k.c_str());
                std::exit(2);
            }
        }

        return arguments;
    }

    void runAlgorithm(const std::string& algorithm, std::vector<uint32_t>& inputVector) {
        if (algorithm == "std_sort") std::sort(inputVector.begin(), inputVector.end());
        else if (algorithm == "qs_sedgewick") sedgewickQuicksort(inputVector.begin(), inputVector.end());
        else if (algorithm == "qs_mtuned") mtunedQuicksort(inputVector.begin(), inputVector.end());
        else if (algorithm == "radix_naive") radixLsdNaive(inputVector);
        else if (algorithm == "radix_swc") radixLsdSwc(inputVector);
        else if (algorithm == "msort_base") baseMergesort(inputVector);
        else if (algorithm == "msort_tiled") tiledMergesort(inputVector);
        else if (algorithm == "msort_multi") multiMergesort(inputVector);
        else {
            std::fprintf(stderr, "unknown algo: %s\n", algorithm.c_str());
            std::exit(2);
        }
    }

    void cacheFlush(std::vector<uint8_t>& junk) {
        volatile uint64_t s = 0;
        for (size_t i = 0; i < junk.size(); i += 64) s += junk[i];
        doNotOptimize(s);
    }

    void runOne(const std::string& algo, std::vector<uint32_t>& work, const std::vector<uint32_t>& orig, double ghz, int trial, 
        const Args& arguments, Distribution distribution, uint64_t seed, std::vector<uint8_t>& flushBuffer) {
        size_t n = work.size();
        if (arguments.cold) cacheFlush(flushBuffer);
        std::memcpy(work.data(), orig.data(), n * sizeof(uint32_t));

        uint64_t startTime = nowNs();
        runAlgorithm(algo, work);
        doNotOptimize(work);
        uint64_t endTime = nowNs();
        uint64_t ns = endTime - startTime;

        bool ok = isSorted(work);
        double cpk = (double(ns) * ghz) / double(n);
        uint64_t csum = checksum(work);

        std::printf("%s,%zu,%s,%d,%llu,%llu,%.4f,%llu,%s,%d\n",
            algo.c_str(), n, distName(distribution), trial, (unsigned long long)seed, (unsigned long long)ns,
            cpk, (unsigned long long)csum, arguments.cold ? "cold" : "warm", ok ? 1 : 0);
        std::fflush(stdout);
    }
}

int main(int argc, char** argv) {
    Args args = parseArgs(argc, argv);
    std::printf("algorithm,n,distribution,trial,seed,wall_time_ns," "cycles_per_key,checksum,cache_state,sorted_ok\n");

    std::vector<uint8_t> flushBuffer(args.cold ? (64 << 20) : 0);
    std::fill(flushBuffer.begin(), flushBuffer.end(), 0xA5);

    for (Distribution currentDistribution : args.distributions) {
        for (size_t n : args.ns) {
            uint64_t seed = 0xC0FFEEULL ^ (uint64_t(n) * 2654435761ULL) ^ (uint64_t(int(currentDistribution)) << 17);
            auto orig = makeInput(n, currentDistribution, seed);
            std::vector<uint32_t> work(n);

            for (const auto& currentAlgorithm : args.algorithms) {
                for (int t = 0; t < args.warmup; t++) {
                    std::memcpy(work.data(), orig.data(), n * sizeof(uint32_t));
                    runAlgorithm(currentAlgorithm, work);
                    doNotOptimize(work);
                }
                
                for (int t = 0; t < args.trials; t++) {
                    runOne(currentAlgorithm, work, orig, args.ghz, t, args, currentDistribution, seed, flushBuffer);
                }
            }
        }
    }

    return 0;
}
