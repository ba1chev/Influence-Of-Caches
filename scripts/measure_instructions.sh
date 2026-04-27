#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

if [[ ! -x ./bin/bench ]]; then
  echo "bin/bench not found. Run 'make' first." >&2
  exit 1
fi

ALGOS=(std_sort qs_sedgewick qs_mtuned radix_naive radix_swc msort_base msort_tiled msort_multi heap_naive heap_tuned)
NS=(4096 16384 65536 262144 1048576 4194304 16777216)
TRIALS_LOW=1
TRIALS_HIGH=5
TRIALS_DIFF=$(( TRIALS_HIGH - TRIALS_LOW ))

OUT=results/instructions.csv
mkdir -p results
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

measure() {
  local algo="$1" n="$2" trials="$3"
  /usr/bin/time -l ./bin/bench "$algo" "$n" "$trials" \
      >/dev/null 2>"$TMP/time.log"
  awk '/instructions retired/ { print $1; exit }' "$TMP/time.log"
}

echo "algorithm,n,distribution,instructions_per_sort,instructions_per_key" > "$OUT"

total=$(( ${#NS[@]} * ${#ALGOS[@]} ))
done_count=0

echo "measuring instructions: ${#ALGOS[@]} algos x ${#NS[@]} sizes = $total cells"

for n in "${NS[@]}"; do
  for a in "${ALGOS[@]}"; do
    done_count=$((done_count + 1))
    lo=$(measure "$a" "$n" "$TRIALS_LOW")
    hi=$(measure "$a" "$n" "$TRIALS_HIGH")
    diff=$((hi - lo))
    per_sort=$((diff / TRIALS_DIFF))
    per_key=$(awk -v ps="$per_sort" -v n="$n" 'BEGIN{ printf "%.6f", ps / n }')
    echo "$a,$n,uniform,$per_sort,$per_key" >> "$OUT"
    printf "  [%3d/%3d] %-14s n=%-9d : %12d instr/sort   %10s instr/key\n" \
      "$done_count" "$total" "$a" "$n" "$per_sort" "$per_key"
  done
done

echo "wrote $OUT"
