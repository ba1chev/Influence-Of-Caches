import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# --- Load data ---
bench = pd.read_csv('results/bench.csv')
sim = pd.read_csv('results/sim.csv')

# Median over trials
bench_med = bench.groupby(['algorithm', 'n'])['cycles_per_key'].median().reset_index()
sim_med = sim.groupby(['algorithm', 'n']).median(numeric_only=True).reset_index()

# Common styling
COLORS = {
    "std_sort":     "#444444",
    "qs_sedgewick": "#1f77b4",
    "qs_mtuned":    "#0a4d8c",
    "msort_base":   "#2ca02c",
    "msort_tiled":  "#1a6b1a",
    "msort_multi":  "#155b15",
    "radix_naive":  "#d62728",
    "radix_swc":    "#8b1a1b",
    "heap_naive":   "#ff7f0e",
    "heap_tuned":   "#cc5500"
}

MARKERS = {
    "std_sort":     "x",
    "qs_sedgewick": "o",
    "qs_mtuned":    "s",
    "msort_base":   "^",
    "msort_tiled":  "v",
    "msort_multi":  "D",
    "radix_naive":  "P",
    "radix_swc":    "*",
    "heap_naive":   "h",
    "heap_tuned":   "H"
}

CACHE_BOUNDS = [
    (128 * 1024 // 4, "L1D 128 KiB"),
    (16 * 1024 * 1024 // 4, "L2 16 MiB"),
]

def add_cache_lines(ax):
    for bound, label in CACHE_BOUNDS:
        ax.axvline(bound, color='#cccccc', linestyle='--', linewidth=1.0, zorder=1)
        ax.text(bound, ax.get_ylim()[1] * 0.95, f' {label}', fontsize=7,
                color='#999999', va='top', ha='left')

def style_axis(ax):
    ax.set_xscale('log', base=2)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_linewidth(0.6)
    ax.spines['bottom'].set_linewidth(0.6)
    ax.tick_params(axis='both', which='major', labelsize=9, width=0.6)
    ax.grid(True, which='major', linestyle='-', linewidth=0.3, alpha=0.4)
    ax.set_xlabel('Array size (elements)', fontsize=10, labelpad=8)


# ============================================================
# CHART 1: Quicksort — 3 subplots: L1 misses/key, refs/key, cycles/key
# ============================================================
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(16, 5))

# Compute refs_per_key
sim_med['refs_per_key'] = sim_med['total_refs'] / sim_med['n']

# Left: L1 misses/key
for algo in ['qs_sedgewick', 'qs_mtuned']:
    data = sim_med[sim_med['algorithm'] == algo]
    ax1.plot(data['n'], data['l1_misses_per_key'],
            marker=MARKERS[algo], color=COLORS[algo], linewidth=2.0,
            markersize=7, markeredgecolor='white', markeredgewidth=0.8,
            label=algo, zorder=3)

style_axis(ax1)
ax1.set_ylabel('L1 cache misses per key', fontsize=10, labelpad=8)
ax1.set_title('L1 Cache Misses', fontsize=12, fontweight='bold', pad=10)
ax1.legend(fontsize=9, framealpha=0.9, edgecolor='#cccccc')
add_cache_lines(ax1)

# Middle: memory refs per key (proxy for instruction count)
for algo in ['qs_sedgewick', 'qs_mtuned']:
    data = sim_med[sim_med['algorithm'] == algo]
    ax2.plot(data['n'], data['refs_per_key'],
            marker=MARKERS[algo], color=COLORS[algo], linewidth=2.0,
            markersize=7, markeredgecolor='white', markeredgewidth=0.8,
            label=algo, zorder=3)

style_axis(ax2)
ax2.set_ylabel('Memory references per key', fontsize=10, labelpad=8)
ax2.set_title('Memory References (≈ instructions)', fontsize=12, fontweight='bold', pad=10)
ax2.legend(fontsize=9, framealpha=0.9, edgecolor='#cccccc')
add_cache_lines(ax2)

# Right: cycles/key (wall-clock)
for algo in ['qs_sedgewick', 'qs_mtuned']:
    data = bench_med[bench_med['algorithm'] == algo]
    ax3.plot(data['n'], data['cycles_per_key'],
            marker=MARKERS[algo], color=COLORS[algo], linewidth=2.0,
            markersize=7, markeredgecolor='white', markeredgewidth=0.8,
            label=algo, zorder=3)

style_axis(ax3)
ax3.set_ylabel('Cycles per key (wall-clock)', fontsize=10, labelpad=8)
ax3.set_title('Wall-Clock Performance', fontsize=12, fontweight='bold', pad=10)
ax3.legend(fontsize=9, framealpha=0.9, edgecolor='#cccccc')
add_cache_lines(ax3)

fig.suptitle('Quicksort: Cache-Tuned vs Sedgewick — Full Comparison',
             fontsize=13, fontweight='bold', y=0.98)

plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.savefig('results/quicksort_l1_comparison.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.close()
print("Saved: results/quicksort_l1_comparison.png")


# ============================================================
# CHART 2: Radix — 3 subplots: L1 misses/key, refs/key, cycles/key
# ============================================================
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(16, 5))

radix_algos = ['radix_naive', 'radix_swc', 'qs_mtuned']

# Left: L1 misses/key
for algo in radix_algos:
    data = sim_med[sim_med['algorithm'] == algo]
    ax1.plot(data['n'], data['l1_misses_per_key'],
             marker=MARKERS[algo], color=COLORS[algo], linewidth=2.0,
             markersize=7, markeredgecolor='white', markeredgewidth=0.8,
             label=algo, zorder=3)

style_axis(ax1)
ax1.set_ylabel('L1 cache misses per key', fontsize=10, labelpad=8)
ax1.set_title('L1 Cache Misses', fontsize=12, fontweight='bold', pad=10)
ax1.legend(fontsize=9, framealpha=0.9, edgecolor='#cccccc')
add_cache_lines(ax1)

# Middle: memory refs per key (proxy for instruction count)
for algo in radix_algos:
    data = sim_med[sim_med['algorithm'] == algo]
    ax2.plot(data['n'], data['refs_per_key'],
             marker=MARKERS[algo], color=COLORS[algo], linewidth=2.0,
             markersize=7, markeredgecolor='white', markeredgewidth=0.8,
             label=algo, zorder=3)

style_axis(ax2)
ax2.set_ylabel('Memory references per key', fontsize=10, labelpad=8)
ax2.set_title('Memory References (≈ instructions)', fontsize=12, fontweight='bold', pad=10)
ax2.legend(fontsize=9, framealpha=0.9, edgecolor='#cccccc')
add_cache_lines(ax2)

# Right: cycles/key (wall-clock)
for algo in radix_algos:
    data = bench_med[bench_med['algorithm'] == algo]
    ax3.plot(data['n'], data['cycles_per_key'],
             marker=MARKERS[algo], color=COLORS[algo], linewidth=2.0,
             markersize=7, markeredgecolor='white', markeredgewidth=0.8,
             label=algo, zorder=3)

style_axis(ax3)
ax3.set_ylabel('Cycles per key (wall-clock)', fontsize=10, labelpad=8)
ax3.set_title('Wall-Clock Performance', fontsize=12, fontweight='bold', pad=10)
ax3.legend(fontsize=9, framealpha=0.9, edgecolor='#cccccc')
add_cache_lines(ax3)

fig.suptitle('Radix Sort: O(n) Complexity vs Cache Reality — Full Comparison',
             fontsize=13, fontweight='bold', y=0.98)

plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.savefig('results/radix_comparison.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.close()
print("Saved: results/radix_comparison.png")


# ============================================================
# CHART 3: Mergesort — 3 subplots: L2 misses/key, refs/key, cycles/key
# ============================================================
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(16, 5))

merge_algos = ['msort_base', 'msort_tiled', 'msort_multi']

# Left: L2 misses/key
for algo in merge_algos:
    data = sim_med[sim_med['algorithm'] == algo]
    ax1.plot(data['n'], data['l2_misses_per_key'],
            marker=MARKERS[algo], color=COLORS[algo], linewidth=2.0,
            markersize=7, markeredgecolor='white', markeredgewidth=0.8,
            label=algo, zorder=3)

style_axis(ax1)
ax1.set_ylabel('L2 cache misses per key', fontsize=10, labelpad=8)
ax1.set_title('L2 Cache Misses', fontsize=12, fontweight='bold', pad=10)
ax1.legend(fontsize=9, framealpha=0.9, edgecolor='#cccccc')
add_cache_lines(ax1)

# Middle: memory refs per key
for algo in merge_algos:
    data = sim_med[sim_med['algorithm'] == algo]
    ax2.plot(data['n'], data['refs_per_key'],
            marker=MARKERS[algo], color=COLORS[algo], linewidth=2.0,
            markersize=7, markeredgecolor='white', markeredgewidth=0.8,
            label=algo, zorder=3)

style_axis(ax2)
ax2.set_ylabel('Memory references per key', fontsize=10, labelpad=8)
ax2.set_title('Memory References (≈ instructions)', fontsize=12, fontweight='bold', pad=10)
ax2.legend(fontsize=9, framealpha=0.9, edgecolor='#cccccc')
add_cache_lines(ax2)

# Right: cycles/key (wall-clock)
for algo in merge_algos:
    data = bench_med[bench_med['algorithm'] == algo]
    ax3.plot(data['n'], data['cycles_per_key'],
            marker=MARKERS[algo], color=COLORS[algo], linewidth=2.0,
            markersize=7, markeredgecolor='white', markeredgewidth=0.8,
            label=algo, zorder=3)

style_axis(ax3)
ax3.set_ylabel('Cycles per key (wall-clock)', fontsize=10, labelpad=8)
ax3.set_title('Wall-Clock Performance', fontsize=12, fontweight='bold', pad=10)
ax3.legend(fontsize=9, framealpha=0.9, edgecolor='#cccccc')
add_cache_lines(ax3)

fig.suptitle('Mergesort Variants — Full Comparison',
             fontsize=13, fontweight='bold', y=0.98)

plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.savefig('results/mergesort_l2_comparison.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.close()
print("Saved: results/mergesort_l2_comparison.png")


# ============================================================
# CHART 4: All algorithms — 3 subplots: L1 misses/key, refs/key, cycles/key
# ============================================================
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 6))

algo_order = [
    "std_sort", "qs_sedgewick", "qs_mtuned",
    "msort_base", "msort_tiled", "msort_multi",
    "radix_naive", "radix_swc",
    "heap_naive", "heap_tuned"
]

# Left: L1 misses/key
for algo in algo_order:
    data = sim_med[sim_med['algorithm'] == algo]
    ax1.plot(data['n'], data['l1_misses_per_key'],
            marker=MARKERS[algo], color=COLORS[algo], linewidth=1.8,
            markersize=6, markeredgecolor='white', markeredgewidth=0.6,
            label=algo, zorder=3)

style_axis(ax1)
ax1.set_ylabel('L1 cache misses per key', fontsize=10, labelpad=8)
ax1.set_title('L1 Cache Misses', fontsize=12, fontweight='bold', pad=10)
ax1.legend(fontsize=7, framealpha=0.9, edgecolor='#cccccc', ncol=2, loc='upper left')
add_cache_lines(ax1)

# Middle: memory refs per key
for algo in algo_order:
    data = sim_med[sim_med['algorithm'] == algo]
    ax2.plot(data['n'], data['refs_per_key'],
            marker=MARKERS[algo], color=COLORS[algo], linewidth=1.8,
            markersize=6, markeredgecolor='white', markeredgewidth=0.6,
            label=algo, zorder=3)

style_axis(ax2)
ax2.set_ylabel('Memory references per key', fontsize=10, labelpad=8)
ax2.set_title('Memory References (≈ instructions)', fontsize=12, fontweight='bold', pad=10)
ax2.legend(fontsize=7, framealpha=0.9, edgecolor='#cccccc', ncol=2, loc='upper left')
add_cache_lines(ax2)

# Right: cycles/key (wall-clock)
for algo in algo_order:
    data = bench_med[bench_med['algorithm'] == algo]
    ax3.plot(data['n'], data['cycles_per_key'],
            marker=MARKERS[algo], color=COLORS[algo], linewidth=1.8,
            markersize=6, markeredgecolor='white', markeredgewidth=0.6,
            label=algo, zorder=3)

style_axis(ax3)
ax3.set_ylabel('Cycles per key (wall-clock)', fontsize=10, labelpad=8)
ax3.set_title('Wall-Clock Performance', fontsize=12, fontweight='bold', pad=10)
ax3.legend(fontsize=7, framealpha=0.9, edgecolor='#cccccc', ncol=2, loc='upper left')
add_cache_lines(ax3)

fig.suptitle('All Algorithms — Full Comparison',
             fontsize=14, fontweight='bold', y=0.98)

plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.savefig('results/all_algorithms_cycles.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.close()
print("Saved: results/all_algorithms_cycles.png")
