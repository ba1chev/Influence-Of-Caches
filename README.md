# Sorting and the Cache: a LaMarca–Ladner replication on Apple Silicon

A reproducible replication of LaMarca & Ladner, *The Influence of Caches
on the Performance of Sorting* (J. Algorithms, 1999), targeting an
Apple M4 Pro. Answers **"how can O(n log n) beat O(n)?"** with
wall-clock numbers, retired-instruction counts, and algorithmic
cache-miss counts.

All inputs are **uniform random uint32** keys. Configuration (N sizes,
trial counts, cache parameters) is hardcoded — no command-line flags
needed.

## Target hardware

Apple M4 Pro (12-core: 8P + 4E), 48 GB unified memory, macOS.

| Property | P-core (perflevel 0) | E-core (perflevel 1) |
|---|---|---|
| L1D cache | 128 KiB, 8-way | 64 KiB, 8-way |
| L1I cache | 192 KiB | 128 KiB |
| L2 cache | 16 MiB shared / 4 cores, 16-way | 4 MiB shared / 4 cores, 16-way |
| SLC (system-level cache) | ~24 MiB shared across all cores, 16-way | (same) |
| Cache line | 128 bytes | 128 bytes |
| Page size | 16 KiB | 16 KiB |
| P-core frequency | ~4.5 GHz (boost) | — |

The 128-byte cache line (vs 64 on x86) means each scatter write in
naive radix sort touches twice as much data per miss. The 16 KiB page
size tightens DTLB reach, making a 256-bucket radix sort even more
expensive than on 4 KiB-page machines.

The cache simulator (`src/cache_sim/hierarchy.hpp`) uses the P-core
parameters: L1D 128 KiB / 8-way, L2 16 MiB / 16-way, SLC 24 MiB /
16-way, 128-byte lines.

## Algorithms

| Family | Naive variant | Cache-tuned variant |
|---|---|---|
| Quicksort | `qs_sedgewick` — insertion sort deferred to end | `qs_mtuned` — insertion sort inside recursion (data hot in cache) |
| Radix (LSD) | `radix_naive` — 8-bit digit, scatter writes | `radix_swc` — software write combining (16-element per-bucket buffer) |
| Mergesort | `msort_base` — top-down recursive | `msort_tiled` — L2-sized tiles + bottom-up merge; `msort_multi` — tiles + 4-ary k-way merge |
| Baseline | `std_sort` (libc++ pdqsort) | — |

## Layout

```
src/
  sorts/              header-only sort implementations (untouched)
  cache_sim/          3-level set-associative LRU simulator (M4 Pro defaults)
  bench/              wall-clock benchmark (bench.cpp, timing.hpp, distributions.hpp)
  sim_bench/          cache-simulator benchmark (sim_bench.cpp)
  memory_mountain/    Bryant–O'Hallaron read-throughput map
  strings/            burstsort string appendix (standalone)
scripts/
  run_bench.sh        end-to-end pipeline
  measure_instructions.sh   retired-instructions via /usr/bin/time -l
  plot_results.py     matplotlib visualization
results/              CSV + PDF outputs
```

## Quick start

```bash
make
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./scripts/run_bench.sh
```

The pipeline builds everything, runs the wall-clock benchmark, cache
simulator, memory mountain, instruction measurement, and plots. Results
land in `results/`.

## Outputs

- `results/bench.csv` — wall-clock cycles per key (5 trials × 7 sizes × 8 algos)
- `results/sim.csv` — simulated L1/L2/SLC miss counts per key
- `results/mountain.csv` — memory-mountain throughput map
- `results/instructions.csv` — retired instructions per key via `/usr/bin/time -l`
- Plots via `plt.show()` from `scripts/plot_results.py`

## Running individual binaries

```bash
# Full benchmark (hardcoded config):
./bin/bench > results/bench.csv

# Single cell (used by the instruction-measurement script):
./bin/bench qs_mtuned 4096 1

# Cache simulator (no arguments):
./bin/sim_bench > results/sim.csv

# Memory mountain:
./bin/memory_mountain > results/mountain.csv

# Burstsort (string appendix, not part of the integer experiment):
./bin/burstsort
```

## Measurement approach

- **Wall-clock**: `mach_absolute_time` on macOS, `steady_clock` elsewhere.
  Warm cache (2 warmup runs per cell). `caffeinate -dimsu` keeps the
  laptop awake.
- **Instructions**: `/usr/bin/time -l` differential method — run T_high
  and T_low trials, subtract, divide by the difference. Eliminates
  startup overhead.
- **Cache misses**: software 3-level LRU simulator (L1D 128 KiB / 8-way,
  L2 16 MiB / 16-way, SLC 24 MiB / 16-way, 128-byte lines).
  Deterministic, hardware-independent.

## Key result

Past L1D, naive radix sort burns ~1 L1 miss per key (~32× more than
tuned quicksort) due to scatter writes across 256 buckets. Software
write combining (`radix_swc`) closes most of the gap. The `qs_mtuned`
vs `qs_sedgewick` gap is smaller but consistent — running insertion sort
while the leaf partition is still in cache avoids re-fetching.

## References

- LaMarca & Ladner. *The Influence of Caches on the Performance of
  Sorting.* J. Algorithms 31(1), 1999.
- Rahman & Raman. *Adapting Radix Sort to the Memory Hierarchy.* JEA 5,
  2000.
- Sinha & Zobel. *Cache-conscious sorting of large sets of strings with
  dynamic tries.* JEA 9, 2004.
- Bryant & O'Hallaron. *Computer Systems: A Programmer's Perspective*
  (memory mountain, Ch. 6).
