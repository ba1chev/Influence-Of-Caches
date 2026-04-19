#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstring>
#include <fstream>
#include <iostream>
#include <memory>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include "../bench/timing.hpp"

namespace {
    constexpr int FANOUT = 256 + 1;
    constexpr int EOS = 256;
    constexpr size_t THRESHOLD = 8192;

    struct Node;

    struct Slot {
        bool isNode = false;
        std::unique_ptr<Node> node;
        std::vector<std::string> bucket;
    };

    struct Node {
        Slot slots[FANOUT];
    };

    inline int branch(const std::string& str, size_t depth) {
        return depth < str.size() ? static_cast<unsigned char>(str[depth]) : EOS;
    }

    void burst(Slot& slot, size_t depth) {
        auto bucket = std::move(slot.bucket);
        slot.bucket.clear();
        slot.bucket.shrink_to_fit();
        slot.isNode = true;
        slot.node = std::make_unique<Node>();

        for (auto& s : bucket) {
            int b = branch(s, depth);
            slot.node->slots[b].bucket.push_back(std::move(s));
        }
    }

    void insert(Node& root, std::string str) {
        Node* current = &root;
        size_t depth = 0;

        for (;;) {
            int b = branch(str, depth);
            Slot& slot = current->slots[b];
            
            if (slot.isNode) {
                current = slot.node.get();
                depth += 1;
                continue;
            }

            slot.bucket.push_back(std::move(str));

            if (b != EOS && slot.bucket.size() > THRESHOLD) {
                burst(slot, depth + 1);
            }

            return;
        }
    }

    void emit(Node& node, std::vector<std::string>& out);

    void emitOne(Slot& slot, std::vector<std::string>& out) {
        if (slot.isNode) {
            emit(*slot.node, out);
        } else if (!slot.bucket.empty()) {
            std::sort(slot.bucket.begin(), slot.bucket.end());

            for (auto& s : slot.bucket) {
                out.push_back(std::move(s));
            }
        }
    }

    void emit(Node& node, std::vector<std::string>& out) {
        emitOne(node.slots[EOS], out);

        for (int b = 0; b < EOS; b++) {
            emitOne(node.slots[b], out);
        }
    }

    std::vector<std::string> burstsort(std::vector<std::string> in) {
        Node root;

        for (auto& s : in) {
            insert(root, std::move(s));
        }

        std::vector<std::string> out;
        out.reserve(in.size());
        emit(root, out);

        return out;
    }

    std::vector<std::string> readWords(const std::string& path) {
        std::ifstream f(path);

        if (!f) {
            std::fprintf(stderr, "could not open %s\n", path.c_str());
            std::exit(2);
        }

        std::vector<std::string> v;
        std::string line;

        while (std::getline(f, line)) {
            v.push_back(std::move(line));
        }

        return v;
    }
}

int main(int argc, char** argv) {
    std::string path = (argc > 1) ? argv[1] : "/usr/share/dict/words";
    auto words = readWords(path);
    std::fprintf(stderr, "loaded %zu strings from %s\n", words.size(), path.c_str());
    if (words.size() < 1000) {
        std::fprintf(stderr, "warning: small input; results will be noisy\n");
    }

    std::vector<std::string> big = words;

    while (big.size() < 10 * words.size() && big.size() < 10'000'000) {
        std::vector<std::string> append = words;
        for (auto& s : append) big.push_back(std::move(s));
    }

    std::fprintf(stderr, "expanded to %zu strings\n", big.size());

    {
        auto v = big;
        uint64_t t0 = nowNs();
        std::sort(v.begin(), v.end());
        uint64_t t1 = nowNs();
        bool ok = std::is_sorted(v.begin(), v.end());
        std::printf("std_sort,%zu,%llu,%d\n", v.size(), (unsigned long long)(t1 - t0), ok ? 1 : 0);
        std::fflush(stdout);
    }

    {
        auto v = big;
        uint64_t t0 = nowNs();
        auto out = burstsort(std::move(v));
        uint64_t t1 = nowNs();
        bool ok = std::is_sorted(out.begin(), out.end());
        std::printf("burstsort,%zu,%llu,%d\n", out.size(), (unsigned long long)(t1 - t0), ok ? 1 : 0);
        std::fflush(stdout);
    }

    return 0;
}
