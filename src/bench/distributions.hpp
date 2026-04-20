#pragma once

#include <stddef.h>
#include <stdint.h>

#include <algorithm>
#include <random>
#include <string>
#include <vector>

enum class Distribution {
    Uniform,
    Sorted,
    Reverse,
    NearlySorted,
    FewUnique
};

inline const char* distName(Distribution distrubution) {
    switch (distrubution) {
        case Distribution::Uniform: return "uniform";
        case Distribution::Sorted: return "sorted";
        case Distribution::Reverse: return "reverse";
        case Distribution::NearlySorted: return "nearly_sorted";
        case Distribution::FewUnique: return "few_unique";
    }

    return "?";
}

inline std::vector<uint32_t> makeInput(size_t countOfNumbers, Distribution distribution, uint64_t seed) {
    std::vector<uint32_t> vector(countOfNumbers);
    std::mt19937_64 randomGenerator(seed);

    switch (distribution) {
        case Distribution::Uniform: {
            std::uniform_int_distribution<uint32_t> uniformInt(0, UINT32_MAX);
            for (uint32_t& currentNumber : vector) currentNumber = uniformInt(randomGenerator);
            break;
        }
        case Distribution::Sorted: {
            for (size_t i = 0; i < countOfNumbers; i++) {
                vector[i] = static_cast<uint32_t>(i);
            }
            break;
        }
        case Distribution::Reverse: {
            for (size_t i = 0; i < countOfNumbers; ++i) {
                vector[i] = static_cast<uint32_t>(countOfNumbers - 1 - i);
            }
            break;
        }
        case Distribution::NearlySorted: {
            for (size_t i = 0; i < countOfNumbers; i++) {
                vector[i] = static_cast<uint32_t>(i);
            }

            size_t swaps = std::max<size_t>(1, countOfNumbers / 100);
            std::uniform_int_distribution<size_t> uniformInt(0, countOfNumbers - 1);

            for (size_t s = 0; s < swaps; s++) {
                size_t i = uniformInt(randomGenerator), j = uniformInt(randomGenerator);
                std::swap(vector[i], vector[j]);
            }
            break;
        }
        case Distribution::FewUnique: {
            std::uniform_int_distribution<uint32_t> uniformInt(0, 31);
            
            for (uint32_t& currentNumber : vector) {
                currentNumber = uniformInt(randomGenerator);
            }
            break;
        }
    }

    return vector;
}

inline uint64_t checksum(const std::vector<uint32_t>& vector) {
    uint64_t h = 1469598103934665603ULL;

    for (uint32_t currentNumber : vector) {
        h ^= currentNumber;
        h *= 1099511628211ULL;
    }
    
    return h;
}

inline bool isSorted(const std::vector<uint32_t>& vector) {
    for (size_t i = 1; i < vector.size(); i++)
        if (vector[i] < vector[i - 1]) return false;
    return true;
}
