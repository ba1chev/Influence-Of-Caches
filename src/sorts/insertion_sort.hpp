#pragma once

#include <iterator>
#include <utility>

template <class It>
inline void insertionSort(It low, It hight) {
    for (It i = low + 1; i < hight; i++) {
        auto x = std::move(*i);
        It j = i;

        for (; j > low && x < *(j - 1); j--) {
            *j = std::move(*(j - 1));
        }
        *j = std::move(x);
    }
}
