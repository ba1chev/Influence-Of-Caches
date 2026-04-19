CXX      ?= clang++
CXXSTD   ?= -std=c++20
OPT      ?= -O3 -DNDEBUG -flto=thin -fno-omit-frame-pointer
WARN     ?= -Wall -Wextra -Wno-unused-parameter
ARCH     ?= -mcpu=apple-m4

CXXFLAGS := $(CXXSTD) $(OPT) $(WARN) $(ARCH)
LDFLAGS  ?=

BIN := bin
SRC := src

TARGETS := $(BIN)/bench $(BIN)/sim_bench $(BIN)/memory_mountain $(BIN)/burstsort

all: $(TARGETS)

$(BIN):
	mkdir -p $(BIN)

$(BIN)/bench: $(SRC)/bench/bench.cpp \
              $(SRC)/sorts/quicksort.hpp \
              $(SRC)/sorts/radixsort.hpp \
              $(SRC)/sorts/mergesort.hpp \
              $(SRC)/sorts/insertion_sort.hpp \
              $(SRC)/bench/distributions.hpp \
              $(SRC)/bench/timing.hpp | $(BIN)
	$(CXX) $(CXXFLAGS) $< -o $@ $(LDFLAGS)

$(BIN)/sim_bench: $(SRC)/sim_bench/sim_bench.cpp \
                  $(SRC)/cache_sim/cache_sim.hpp \
                  $(SRC)/cache_sim/cache_stats.hpp \
                  $(SRC)/cache_sim/cache_level.hpp \
                  $(SRC)/cache_sim/hierarchy.hpp \
                  $(SRC)/cache_sim/traced_sorts.hpp \
                  $(SRC)/bench/distributions.hpp | $(BIN)
	$(CXX) $(CXXSTD) -O2 -DNDEBUG $(WARN) $(ARCH) $< -o $@

$(BIN)/memory_mountain: $(SRC)/memory_mountain/memory_mountain.cpp \
                        $(SRC)/bench/timing.hpp | $(BIN)
	$(CXX) $(CXXFLAGS) $< -o $@ $(LDFLAGS)

$(BIN)/burstsort: $(SRC)/strings/burstsort.cpp $(SRC)/bench/timing.hpp | $(BIN)
	$(CXX) $(CXXFLAGS) $< -o $@ $(LDFLAGS)

clean:
	rm -rf $(BIN)

.PHONY: all clean
