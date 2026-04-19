#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

if [[ ! -x ./bin/bench ]]; then
  echo "bin/bench not found. Run 'make' first." >&2
  exit 1
fi

if [[ "${FAST:-0}" == "1" ]]; then
  : "${NS:=4096,16384,65536,262144,1048576}"
  : "${DS:=uniform}"
  : "${TRIALS_LOW:=1}"
  : "${TRIALS_HIGH:=4}"
elif [[ "${FULL:-0}" == "1" ]]; then
  : "${NS:=4096,16384,65536,262144,1048576,4194304,16777216}"
  : "${DS:=uniform,sorted,nearly_sorted}"
  : "${TRIALS_LOW:=1}"
  : "${TRIALS_HIGH:=6}"
else
  : "${NS:=4096,16384,65536,262144,1048576,4194304}"
  : "${DS:=uniform}"
  : "${TRIALS_LOW:=1}"
  : "${TRIALS_HIGH:=5}"
fi

: "${ALGOS:=std_sort,qs_sedgewick,qs_mtuned,radix_naive,radix_swc,msort_base,msort_tiled,msort_multi}"
: "${OUT:=results/instructions.csv}"

mkdir -p results .cache
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT


measure_instructions() {
  local algo="$1" n="$2" dist="$3" trials="$4"
  /usr/bin/time -l ./bin/bench \
      --ns "$n" --ds "$dist" \
      --trials "$trials" --warmup 0 \
      --algos "$algo" \
      >/dev/null 2>"$TMP/time.log"
  awk '/instructions retired/ { print $1; exit }' "$TMP/time.log"
}

trials_diff=$(( TRIALS_HIGH - TRIALS_LOW ))
if (( trials_diff <= 0 )); then
  echo "TRIALS_HIGH ($TRIALS_HIGH) must be greater than TRIALS_LOW ($TRIALS_LOW)" >&2
  exit 2
fi

echo "algorithm,n,distribution,instructions_per_sort,instructions_per_key" > "$OUT"

IFS=',' read -ra NS_ARR    <<< "$NS"
IFS=',' read -ra DS_ARR    <<< "$DS"
IFS=',' read -ra ALGOS_ARR <<< "$ALGOS"

total=$(( ${#NS_ARR[@]} * ${#DS_ARR[@]} * ${#ALGOS_ARR[@]} ))
done_count=0

echo "measuring instructions: ${#ALGOS_ARR[@]} algos x ${#NS_ARR[@]} sizes x ${#DS_ARR[@]} distributions = $total cells"
echo "(each cell = 2 invocations of bin/bench: --trials $TRIALS_LOW and --trials $TRIALS_HIGH)"

for d in "${DS_ARR[@]}"; do
  for n in "${NS_ARR[@]}"; do
    for a in "${ALGOS_ARR[@]}"; do
      done_count=$((done_count + 1))
      lo=$(measure_instructions "$a" "$n" "$d" "$TRIALS_LOW")
      hi=$(measure_instructions "$a" "$n" "$d" "$TRIALS_HIGH")
      diff=$((hi - lo))
      per_sort=$((diff / trials_diff))
      per_key=$(awk -v ps="$per_sort" -v n="$n" 'BEGIN{ printf "%.6f", ps / n }')
      echo "$a,$n,$d,$per_sort,$per_key" >> "$OUT"
      printf "  [%3d/%3d] %-14s n=%-9d %-15s : %12d instr/sort   %10s instr/key\n" \
        "$done_count" "$total" "$a" "$n" "$d" "$per_sort" "$per_key"
    done
  done
done

echo "wrote $OUT"
