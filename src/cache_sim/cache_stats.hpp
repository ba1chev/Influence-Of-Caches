#pragma once

#include <stdint.h>

struct CacheStats {
public:
    uint64_t hits = 0;
    uint64_t misses = 0;
    uint64_t evictions = 0;

    double missRate() const;
};

inline double CacheStats::missRate() const {
    uint64_t total = this->hits + this->misses;
    return total ? double(this->misses) / double(total) : 0.0;
}
