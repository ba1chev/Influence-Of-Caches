#pragma once

#include <stddef.h>
#include <stdint.h>

#include "cache_stats.hpp"
#include "cache_level.hpp"
#include "hierarchy.hpp"

template <class T>
class TracedArray {
private:
    size_t size = 0;
    T* base = nullptr;
    Hierarchy* hierarchy = nullptr;
    
public:
    class Ref {
    private:
        T* ptr = nullptr;
        Hierarchy* hierarchy = nullptr;

    public:
        Ref(T* ptr, Hierarchy* hierarchy);

        operator T() const;

        Ref& operator=(const T& value);
        Ref& operator=(const Ref& other);

        T* rawAddress() const;
    };

    TracedArray(T* base, size_t size, Hierarchy* hierarchy);

    Ref operator[](size_t index);
    size_t length() const;
};


template <class T>
TracedArray<T>::Ref::Ref(T* ptr, Hierarchy* hierarchy): 
    ptr(ptr), hierarchy(hierarchy) {}

template <class T>
TracedArray<T>::Ref::operator T() const {
    this->hierarchy->access(reinterpret_cast<uint64_t>(this->ptr));
    return *this->ptr;
}

template <class T>
typename TracedArray<T>::Ref& TracedArray<T>::Ref::operator=(const T& value) {
    this->hierarchy->access(reinterpret_cast<uint64_t>(this->ptr));
    *this->ptr = value;
    return *this;
}

template <class T>
typename TracedArray<T>::Ref& TracedArray<T>::Ref::operator=(const Ref& other) {
    T value = static_cast<T>(other);
    return *this = value;
}

template <class T>
T* TracedArray<T>::Ref::rawAddress() const { 
    return this->ptr; 
}

template <class T>
inline bool operator<(const typename TracedArray<T>::Ref& a, const typename TracedArray<T>::Ref& b) {
    return static_cast<T>(a) < static_cast<T>(b);
}

template <class T>
inline bool operator<(const typename TracedArray<T>::Ref& a, const T& b) {
    return static_cast<T>(a) < b;
}

template <class T>
inline bool operator<(const T& a, const typename TracedArray<T>::Ref& b) {
    return a < static_cast<T>(b);
}


template <class T>
TracedArray<T>::TracedArray(T* base, size_t size, Hierarchy* hierarchy): 
    base(base), size(size), hierarchy(hierarchy) {}

template <class T>
typename TracedArray<T>::Ref TracedArray<T>::operator[](size_t index) {
    return Ref(this->base + index, this->hierarchy);
}

template <class T>
size_t TracedArray<T>::length() const { 
    return this->size; 
}
