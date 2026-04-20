#pragma once

#include <stddef.h>
#include <stdint.h>

#include <list>
#include <string>
#include <utility>
#include <vector>

#include "cache_stats.hpp"

class CacheLevel {
private:
    size_t sizeBytes = 0;
    size_t lineBytes = 0;
    size_t ways = 0;
    size_t numberOfSets = 0;
    std::string name;
    std::vector<std::list<uint64_t>> sets; // std::list<...> is good for middle access, not like std::stack<...>
    CacheStats stats;

public:
    CacheLevel() = default;
    CacheLevel(size_t sizeBytes, size_t lineBytes, size_t ways, std::string name);

    bool access(uint64_t address);
    void reset();

    const CacheStats& statistics() const;
    const std::string& levelName() const;
    size_t lineSize() const;
    size_t capacity() const;
    size_t associativity() const;
};

inline CacheLevel::CacheLevel(size_t sizeBytes, size_t lineBytes, size_t ways, std::string name):
    sizeBytes(sizeBytes), lineBytes(lineBytes), ways(ways),
    numberOfSets(sizeBytes / (lineBytes * ways)), name(std::move(name)), sets(numberOfSets) {}

inline bool CacheLevel::access(uint64_t address) {
    uint64_t lineId = address / this->lineBytes;
    uint64_t set = lineId % this->numberOfSets;
    uint64_t tag = lineId / this->numberOfSets;
    auto& bucket = this->sets[set];

    for (auto iter = bucket.begin(); iter != bucket.end(); iter++) {
        if (*iter == tag) {
            // ensure that current data is flagged as LRU
            if (iter != bucket.begin()) {
                bucket.splice(bucket.begin(), bucket, iter);
            }

            this->stats.hits += 1;
            return true;
        }
    }

    this->stats.misses += 1;
    bucket.push_front(tag);

    // removes the last recently used
    if (bucket.size() > this->ways) {
        bucket.pop_back();
        this->stats.evictions += 1;
    }

    return false;
}

inline void CacheLevel::reset() {
    for (auto& currentSet : this->sets) {
        currentSet.clear();
    }
    this->stats = {};
}

inline const CacheStats&  CacheLevel::statistics() const { 
    return this->stats; 
}

inline const std::string& CacheLevel::levelName() const { 
    return this->name; 
}

inline size_t CacheLevel::lineSize() const { 
    return this->lineBytes; 
}

inline size_t CacheLevel::capacity() const { 
    return this->sizeBytes; 
}

inline size_t CacheLevel::associativity() const { 
    return this->ways; 
}
