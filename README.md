# Sorting and the Cache: a LaMarca–Ladner replication on Apple Silicon

A reproducible, presentation-ready replication of LaMarca & Ladner,
*The Influence of Caches on the Performance of Sorting* (Journal of
Algorithms 31:66–104, 1999), targeting an Apple M4 Pro instead of a 1999
DEC Alpha. Built for a student presentation: it answers
**"how can O(n log n) beat O(n)?"** with both wall-clock numbers and
algorithmic cache-miss counts.

## What you get

Eight algorithm variants on uint32 keys, in two cache-relevant pairs each:

| Algorithm | Naive variant | Cache-tuned variant |
|---|---|---|
| Quicksort | `qs_sedgewick` — Hoare + median-of-3 + Sedgewick's deferred final insertion sort | `qs_mtuned` — same partition, but insertion sort runs **inside** recursion while the leaf is hot in cache |
| LSD Radix sort | `radix_naive` — 8-bit digit, 4 passes, scatter writes one key per cache line | `radix_swc` — software write combining: per-bucket 16-element buffer, flushed in a burst |
| Mergesort | `msort_base` — top-down recursive, single aux buffer | `msort_tiled`, `msort_multi` — pre-sort L2-sized tiles in cache, then bottom-up binary merges (`tiled`) or one 4-ary k-way merge (`multi`) |
| Reference | `std_sort` — libc++'s pdqsort, used as a baseline | — |

Plus three measurement infrastructures:

- **`bench`** — native wall-clock benchmark, mach-tick timed,
  long-format CSV output, supports cold/warm cache modes and arbitrary
  N / distribution grids.
- **`sim_bench`** — runs *traced* versions of the same sorts through a
  3-level set-associative LRU cache simulator (M4 Pro defaults baked in:
  L1D = 128 KiB / 8-way, L2 = 16 MiB / 16-way, SLC ≈ 24 MiB / 16-way,
  128-byte line). Gives deterministic, hardware-independent
  per-algorithm miss counts.
- **`memory_mountain`** — Bryant & O'Hallaron read-throughput map; reveals
  the actual L1/L2/SLC cliffs on your machine and lets you overlay them
  on the sort plot.

Plus an optional **`burstsort`** binary that demonstrates Sinha & Zobel
2003 burstsort on `/usr/share/dict/words`. Burstsort is a *string* sort
and is intentionally not part of the integer experiment.

## Why mergesort and not heapsort or funnelsort

The plan that drives this project (see "Algorithms: which to implement
and how" in the design notes) picks mergesort + tiled + multi-mergesort
as the "extra" algorithm because it is the cleanest pedagogical match to
the paper's two big positive techniques (in-recursion insertion sort for
quicksort, tiling + k-way merge for mergesort). Heapsort would only
duplicate the negative case already supplied by naive radix; funnelsort
is too much work for a semester project. Burstsort is presented
conceptually plus this small string appendix.

## Layout

```
src/
  sorts/                native, header-only sort implementations
    insertion_sort.hpp
    quicksort.hpp       qs_sedgewick + qs_mtuned
    radixsort.hpp       radix_lsd_naive + radix_lsd_swc
    mergesort.hpp       base + tiled + multi
  cache_sim/            3-level LRU simulator + traced sorts
    cache_sim.hpp
    traced_array.hpp    (proxy; not used by sim_bench but kept as ref)
    traced_sorts.hpp    explicit, hand-traced versions of the sorts
  bench/                native wall-clock benchmark
    distributions.hpp
    timing.hpp
    bench.cpp
  sim_bench/            cache-simulator-driven benchmark
    sim_bench.cpp
  memory_mountain/      Bryant–O'Hallaron mountain
    memory_mountain.cpp
  strings/              optional burstsort string appendix
    burstsort.cpp
scripts/
  run_bench.sh          end-to-end pipeline (bench + sim + mountain + plot)
  plot_results.py       matplotlib plotting
results/                CSV outputs and PDF figures land here
Makefile
requirements.txt
```

## Quick start

```bash
# Build everything (clang++ from Xcode CLT or homebrew; -mcpu=apple-m4).
make

# One-time Python setup for the plotting script.
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Run a quick (~30s) end-to-end smoke pipeline. Outputs to results/.
FAST=1 ./scripts/run_bench.sh

# Default "presentation" run (a few minutes).
./scripts/run_bench.sh

# Big run (multiple distributions, up to 64M keys, ~30 minutes).
FULL=1 ./scripts/run_bench.sh
```

After the pipeline completes:

- `results/bench.csv` — per-trial wall-clock numbers
- `results/sim.csv` — per-algorithm simulated cache miss counts
- `results/mountain.csv` — memory-mountain throughput map
- `results/figures/fig_main.pdf` — cycles/key vs N (the headline plot)
- `results/figures/fig_speedup.pdf` — speedup over `std::sort`
- `results/figures/fig_misses.pdf` — L1/L2/SLC misses per key
- `results/figures/fig_mountain.pdf` — memory-mountain heatmap

## Reading the headline plot

`fig_main.pdf` plots wall-clock cycles per key against N (log scale) for
all eight algorithms, with dashed vertical lines at the M4 Pro cache
boundaries (L1D, L2, SLC). Below L1D the algorithm with the fewest
instructions wins (radix sort). Past L1D, then L2, then SLC, the
cache-tuned variants pull ahead of their naive counterparts; the gap
between `radix_naive` and `radix_swc` is the most dramatic, while the
`qs_mtuned` ↔ `qs_sedgewick` gap is small but consistent. This is the
plot equivalent of the paper's Section 6 result, on hardware that is
~10⁴× faster.

The simulator plot `fig_misses.pdf` is the *why*: at large N the
naive radix sort burns ~1 L1 miss per key (~32× more than tuned
quicksort), entirely accounting for its wall-clock disadvantage.

## Running individual binaries

Every binary takes `--help`. Common flags:

```bash
# Wall-clock benchmark, cold cache, 10 trials, multiple input shapes.
./bin/bench --cold --trials 10 \
  --ns 1048576,4194304,16777216 \
  --ds uniform,sorted,reverse,nearly_sorted,few_unique \
  > results/bench_cold.csv

# Cache simulator, 1 trial (deterministic).
./bin/sim_bench --ns 4096,65536,1048576 --ds uniform > results/sim.csv

# Custom hierarchy (e.g. simulate an x86 with 64-byte lines for comparison).
./bin/sim_bench --line 64 --l1 32768 --l2 1048576 --slc 8388608 \
  --ns 1048576 --ds uniform > results/sim_x86_like.csv

# Memory mountain (~7s).
./bin/memory_mountain > results/mountain.csv

# Burstsort string appendix.
./bin/burstsort                          # uses /usr/share/dict/words
./bin/burstsort path/to/your/words.txt
```

## Hardware-counter mode (kperf, optional, advanced)

This repo deliberately ships with **wall-clock + simulator** as the
primary measurement path because both work without root, private APIs,
or driver gymnastics on macOS. If you also want real hardware counts
(L1D miss, DTLB miss, branch mispredict, retired instructions), the
practical route on Apple Silicon is the private `kperf.framework`.

The recommended drop-in wrappers:

- `mperf` (https://github.com/tmcgilchrist/mperf) — `perf stat`-shape CLI
- `lauka` (https://github.com/verte-zerg/lauka) — Zig, A/B comparator
- ibireme's `kpc_demo.c`
  (https://gist.github.com/ibireme/173517c208c7dc333ba962c1f0d67d12) —
  the canonical 200-line C example

Workflow:

```bash
# Quit Xcode/Instruments first (it locks the counters).
sudo mperf stat -e \
  cycles,instructions,L1D_CACHE_MISS_LD_NONSPEC,L1D_TLB_MISS_NONSPEC,\
BRANCH_MISPRED_NONSPEC \
  ./bin/bench --ns 16777216 --trials 5 --algos qs_mtuned,radix_naive
```

There is **no stable L2 / SLC miss event** in Apple's public PMU
descriptor (`/usr/share/kpep/as4.plist` on M4); for those levels rely on
the software simulator.

## Methodology notes

- **Apple Silicon scheduler.** `thread_policy_set(THREAD_AFFINITY_POLICY)`
  returns `KERN_NOT_SUPPORTED`. Use `pthread_set_qos_class_self_np(QOS_CLASS_USER_INTERACTIVE)`
  to *hint* P-core preference. The benchmark prepends `caffeinate -dimsu`
  via `run_bench.sh` to keep the laptop awake; sleep failures inside a
  sandbox are harmless warnings.
- **Thermals.** Running > ~5 minutes on battery on a 14" MacBook Pro will
  throttle the P-cores from ~4.5 GHz to ~4.0 GHz. Run on AC, with the
  laptop elevated, and consider `sleep 2` between large-N trials in a
  longer experiment.
- **Cache lines on Apple Silicon are 128 bytes**, not 64; the simulator
  and the SWC radix variant both reflect this. If you compare to x86
  numbers, override with `--line 64` on `sim_bench`.
- **Pages on Apple Silicon are 16 KiB**, not 4 KiB, which tightens DTLB
  reach. This is the modern reason a 2048-bucket radix sort suffers (see
  Rahman & Raman 2000).
- **All algorithms see byte-identical inputs** for a given (n, dist) cell
  (same seed). The CSV's `checksum` column is order-independent and is
  identical across algorithms when they all sort correctly.
- **Cold vs warm cache.** Pass `--cold` to `bench` to flush a 64 MiB junk
  buffer before each trial. The cold numbers are the ones directly
  comparable to LaMarca & Ladner; warm numbers reflect what an inner-loop
  call inside a hot pipeline looks like.

## What this project does NOT do (and why)

- **Funnelsort / cache-oblivious.** Brodal & Fagerberg 2003 showed
  funnelsort ends up ~1.6× *slower* than tuned quicksort in practice;
  van-Emde-Boas layout is a multi-week implementation. Out of scope.
- **Parallel sorts (IPS²Ra, S⁵).** This is a single-threaded study. The
  cache argument generalizes but the parallel engineering obscures it.
- **Burstsort on integers.** Burstsort exists to exploit shared string
  prefixes. On 32-bit ints it degenerates to MSD radix. We instead
  cover burstsort conceptually + use the `burstsort` binary on text.
- **Hardware prefetchers / out-of-order overlap in the simulator.** The
  simulator counts misses; it does not estimate cycles. Wall-clock
  numbers come from `bench`. Treat them as complementary evidence.

## References

- Anthony LaMarca and Richard E. Ladner. *The Influence of Caches on the
  Performance of Sorting.* Journal of Algorithms 31(1):66–104, 1999.
  DOI: 10.1006/jagm.1998.0985.
- Naila Rahman and Rajeev Raman. *Adapting Radix Sort to the Memory
  Hierarchy.* JEA 5, 2000.
- Ranjan Sinha and Justin Zobel. *Cache-conscious sorting of large sets
  of strings with dynamic tries.* JEA 9, 2004.
- Matteo Frigo, Charles Leiserson, Harald Prokop, Sridhar Ramachandran.
  *Cache-Oblivious Algorithms.* FOCS 1999.
- Paul Biggar. *Sorting and Searching on the Cell Broadband Engine.* TCD
  Technical Report 2005-57.
- Michael Axtmann, Sascha Witt, Daniel Ferizovic, Peter Sanders.
  *In-Place Parallel Super Scalar Samplesort (IPS⁴o).* ESA 2017.
- Randal E. Bryant and David R. O'Hallaron. *Computer Systems: A
  Programmer's Perspective* (memory mountain, Ch. 6).
