#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."
make -j4

mkdir -p results

if [[ "${FAST:-0}" == "1" ]]; then
  NS_BENCH="4096,16384,65536,262144,1048576"
  NS_SIM="4096,16384,65536,262144"
  DS="uniform"
  TRIALS=3
  WARMUP=1
elif [[ "${FULL:-0}" == "1" ]]; then
  NS_BENCH="4096,16384,65536,262144,1048576,4194304,16777216,67108864"
  NS_SIM="4096,16384,65536,262144,1048576,4194304"
  DS="uniform,sorted,reverse,nearly_sorted,few_unique"
  TRIALS=10
  WARMUP=3
else
  NS_BENCH="4096,16384,65536,262144,1048576,4194304,16777216"
  NS_SIM="4096,16384,65536,262144,1048576"
  DS="uniform,sorted,nearly_sorted"
  TRIALS=5
  WARMUP=2
fi

ALGOS_NATIVE="std_sort,qs_sedgewick,qs_mtuned,radix_naive,radix_swc,msort_base,msort_tiled,msort_multi"
ALGOS_SIM="qs_sedgewick,qs_mtuned,radix_naive,radix_swc,msort_base,msort_tiled"

echo "[1/5] native wall-clock benchmark ..."
caffeinate -dimsu ./bin/bench \
    --ns "$NS_BENCH" --ds "$DS" \
    --trials "$TRIALS" --warmup "$WARMUP" \
    --algos "$ALGOS_NATIVE" \
    > results/bench.csv

echo "[2/5] cache simulator ..."
./bin/sim_bench \
    --ns "$NS_SIM" --ds "$DS" \
    --algos "$ALGOS_SIM" \
    > results/sim.csv

echo "[3/5] memory mountain ..."
./bin/memory_mountain > results/mountain.csv

echo "[4/5] retired-instructions sweep (no sudo, /usr/bin/time -l) ..."
NS="$NS_BENCH" DS="$DS" ALGOS="$ALGOS_NATIVE" \
    ./scripts/measure_instructions.sh

echo "[5/5] plotting ..."
PY=python3
[[ -x .venv/bin/python3 ]] && PY=.venv/bin/python3
mkdir -p .cache/matplotlib .cache/fontconfig
export MPLCONFIGDIR="$PWD/.cache/matplotlib"
export FONTCONFIG_PATH="$PWD/.cache/fontconfig"
export XDG_CACHE_HOME="$PWD/.cache"
"$PY" scripts/plot_results.py \
    --bench results/bench.csv \
    --sim   results/sim.csv \
    --mountain results/mountain.csv \
    --instructions results/instructions.csv

echo "done. results in results/."