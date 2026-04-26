#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."
make -j4

mkdir -p results

echo "[1/5] native wall-clock benchmark ..."
caffeinate -dimsu ./bin/bench > results/bench.csv

echo "[2/5] cache simulator ..."
./bin/sim_bench > results/sim.csv

echo "[3/5] memory mountain ..."
./bin/memory_mountain > results/mountain.csv

echo "[4/5] retired-instructions sweep ..."
./scripts/measure_instructions.sh

echo "[5/5] plotting ..."
PY=python3
[[ -x .venv/bin/python3 ]] && PY=.venv/bin/python3
mkdir -p .cache/matplotlib .cache/fontconfig
export MPLCONFIGDIR="$PWD/.cache/matplotlib"
export FONTCONFIG_PATH="$PWD/.cache/fontconfig"
export XDG_CACHE_HOME="$PWD/.cache"
"$PY" scripts/plot_results.py

echo "done. results in results/."
