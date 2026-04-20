#pragma once

#include <stdint.h>

// preprocessor logic for timing
#if defined(__APPLE__)
#include <mach/mach_time.h>

inline mach_timebase_info_data_t& timebase() {
    static mach_timebase_info_data_t tb = []{
        mach_timebase_info_data_t t;
        mach_timebase_info(&t);
        return t;
    }();

    return tb;
}

inline uint64_t nowNs() {
    auto& tb = timebase();
    return mach_absolute_time() * tb.numer / tb.denom;
}

#else
#include <chrono>
inline uint64_t nowNs() {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::steady_clock::now().time_since_epoch()).count();
}
#endif

// prevents the compiler from removing computations whose result is "unused"
template <class T>
inline __attribute__((always_inline)) void doNotOptimize(T& value) {
    asm volatile("" : "+r,m"(value) : : "memory");
}
