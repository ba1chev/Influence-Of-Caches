#pragma once

#include <stddef.h>
#include <stdint.h>

#include "cache_level.hpp"

class Hierarchy {
private:
    CacheLevel l1;
    CacheLevel l2;
    CacheLevel slc;
    uint64_t totalRefs = 0;

public:
    Hierarchy();
    Hierarchy(size_t l1, size_t l1Ways, size_t l2, size_t l2Ways,
        size_t slc, size_t slcWays, size_t lineBytes = 128);

    void access(uint64_t address);
    void reset();

    uint64_t totalReferences() const;
    const CacheLevel& level1() const;
    const CacheLevel& level2() const;
    const CacheLevel& levelSlc() const;
};

inline Hierarchy::Hierarchy(): 
    l1(128 * 1024,  128, 8, "L1D"),
    l2(16 * 1024 * 1024, 128, 16, "L2"),
    slc(24 * 1024 * 1024, 128, 16, "SLC") {}

inline Hierarchy::Hierarchy(size_t l1, size_t l1Ways, size_t l2, size_t l2Ways,
    size_t slc, size_t slcWays, size_t lineBytes): 
    l1(l1, lineBytes, l1Ways, "L1D"),
    l2(l2, lineBytes, l2Ways, "L2"),
    slc(slc, lineBytes, slcWays, "SLC") {}

inline void Hierarchy::access(uint64_t address) {
    this->totalRefs += 1;
    if (this->l1.access(address)) return;
    if (this->l2.access(address)) return;
    this->slc.access(address);
}

inline void Hierarchy::reset() {
    this->l1.reset();
    this->l2.reset();
    this->slc.reset();
    this->totalRefs = 0;
}

inline uint64_t Hierarchy::totalReferences() const { 
    return this->totalRefs; 
}

inline const CacheLevel& Hierarchy::level1() const { 
    return this->l1; 
}

inline const CacheLevel& Hierarchy::level2() const { 
    return this->l2; 
}

inline const CacheLevel& Hierarchy::levelSlc() const { 
    return this->slc; 
}
