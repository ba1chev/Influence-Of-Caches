import os

import pandas as pd
import matplotlib.pyplot as plt

ELEM = 4
CACHE_BOUNDS = [
    (128 * 1024 // ELEM, "L1D (128 KiB)"),
    (16 * 1024 * 1024 // ELEM, "L2 (16 MiB)"),
    (24 * 1024 * 1024 // ELEM, "SLC (~24 MiB)")
]

ALGO_ORDER = [
    "std_sort",
    "qs_sedgewick",
    "qs_mtuned",
    "msort_base",
    "msort_tiled",
    "msort_multi",
    "radix_naive",
    "radix_swc",
    "heap_naive",
    "heap_tuned"
]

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


def overlay_cache_bounds(ax) -> None:
    yl = ax.get_ylim()
    for n, lbl in CACHE_BOUNDS:
        ax.axvline(n, linestyle=":", color="grey", alpha=0.55, linewidth=1)
        ax.text(n, yl[1] * 0.97, lbl, rotation=90, ha="right", va="top",
                color="grey", fontsize=8)
    ax.set_ylim(*yl)


def plot_cycles_per_key(df: pd.DataFrame) -> None:
    agg = (df.groupby(["algorithm", "n"])
             .agg(med=("cycles_per_key", "median"),
                  q1=("cycles_per_key", lambda s: s.quantile(0.25)),
                  q3=("cycles_per_key", lambda s: s.quantile(0.75)))
             .reset_index())

    fig, ax = plt.subplots(figsize=(9, 5.5))
    for algo in ALGO_ORDER:
        s = agg[agg.algorithm == algo].sort_values("n")
        if s.empty:
            continue
        ax.errorbar(
            s.n, s.med,
            yerr=[s.med - s.q1, s.q3 - s.med],
            marker=MARKERS.get(algo, "o"),
            color=COLORS.get(algo, None),
            label=algo, capsize=3, linewidth=1.5, markersize=6
        )
    ax.set_xscale("log", base=2)
    ax.set_xlabel("n (uint32 keys, log2 scale)")
    ax.set_ylabel("cycles per key")
    ax.set_title("Sort performance on Apple M4 Pro (uniform)")
    ax.grid(True, alpha=0.25, which="both")
    overlay_cache_bounds(ax)
    ax.legend(loc="upper left", fontsize=9, ncol=2)
    fig.tight_layout()


def plot_speedup(df: pd.DataFrame) -> None:
    med = (df.groupby(["algorithm", "n"])
             .agg(med=("cycles_per_key", "median"))
             .reset_index())

    base = med[med.algorithm == "std_sort"][["n", "med"]].rename(columns={"med": "base"})
    if base.empty:
        return
    sub = med.merge(base, on="n", how="inner")
    sub["speedup"] = sub["base"] / sub["med"]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    for algo in ALGO_ORDER:
        s = sub[sub.algorithm == algo].sort_values("n")
        if s.empty or algo == "std_sort":
            continue
        ax.plot(s.n, s.speedup, marker=MARKERS.get(algo, "o"),
                color=COLORS.get(algo), label=algo, linewidth=1.5)
    ax.axhline(1.0, color="black", linestyle="--", alpha=0.4, label="std::sort")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("n (uint32 keys, log2 scale)")
    ax.set_ylabel("speedup over std::sort  (>1 = faster)")
    ax.set_title("Speedup vs std::sort (uniform) on Apple M4 Pro")
    ax.grid(True, alpha=0.25, which="both")
    overlay_cache_bounds(ax)
    ax.legend(loc="best", fontsize=9, ncol=2)
    fig.tight_layout()


def plot_misses(sim: pd.DataFrame) -> None:
    sub = (sim.groupby(["algorithm", "n"])
              .agg(l1=("l1_misses_per_key", "mean"),
                   l2=("l2_misses_per_key", "mean"),
                   slc=("slc_misses_per_key", "mean"))
              .reset_index())

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), sharex=True)
    titles = ["L1D misses per key", "L2 misses per key", "SLC misses per key"]
    cols = ["l1", "l2", "slc"]
    for ax, col, title in zip(axes, cols, titles):
        for algo in ALGO_ORDER:
            s = sub[sub.algorithm == algo].sort_values("n")
            if s.empty:
                continue
            ax.plot(s.n, s[col], marker=MARKERS.get(algo, "o"),
                    color=COLORS.get(algo), label=algo, linewidth=1.5)
        ax.set_xscale("log", base=2)
        ax.set_xlabel("n")
        ax.set_title(title)
        ax.grid(True, alpha=0.25, which="both")
    axes[0].set_ylabel("misses / key (simulated, M4 Pro hierarchy)")
    axes[-1].legend(loc="upper left", fontsize=8, ncol=2, bbox_to_anchor=(1.02, 1.0))
    fig.suptitle("Algorithmic cache-miss profile (3-level LRU simulator)")
    fig.tight_layout()


def plot_instructions(instr: pd.DataFrame) -> None:
    sub = (instr.groupby(["algorithm", "n"])
               .agg(ipk=("instructions_per_key", "mean"))
               .reset_index())

    fig, ax = plt.subplots(figsize=(9, 5.5))
    for algo in ALGO_ORDER:
        s = sub[sub.algorithm == algo].sort_values("n")
        if s.empty:
            continue
        ax.plot(s.n, s.ipk,
                marker=MARKERS.get(algo, "o"),
                color=COLORS.get(algo),
                label=algo, linewidth=1.5, markersize=6)
    ax.set_xscale("log", base=2)
    ax.set_xlabel("n (uint32 keys, log2 scale)")
    ax.set_ylabel("retired instructions per key")
    ax.set_title("Algorithmic work (retired instructions / key) on Apple M4 Pro")
    ax.grid(True, alpha=0.25, which="both")
    overlay_cache_bounds(ax)
    ax.legend(loc="best", fontsize=9, ncol=2)
    fig.tight_layout()


def plot_mountain(mtn: pd.DataFrame) -> None:
    pivot = mtn.pivot(index="stride_bytes", columns="working_set_bytes", values="gibyte_per_s")
    pivot = pivot.sort_index().sort_index(axis=1)
    fig, ax = plt.subplots(figsize=(10, 5))
    im = ax.imshow(pivot.values, aspect="auto", origin="lower", cmap="viridis")
    ax.set_xticks(range(pivot.shape[1]))
    ax.set_xticklabels(
        [f"{c // 1024}K" if c < (1 << 20) else f"{c // (1 << 20)}M"
         for c in pivot.columns], rotation=45, ha="right")
    ax.set_yticks(range(pivot.shape[0]))
    ax.set_yticklabels(pivot.index)
    ax.set_xlabel("working set size")
    ax.set_ylabel("stride (bytes)")
    ax.set_title("Memory mountain — read throughput (GiB/s) on Apple M4 Pro")
    plt.colorbar(im, ax=ax, label="GiB/s")
    fig.tight_layout()


def main() -> None:
    bench_path = "results/bench.csv"
    sim_path = "results/sim.csv"
    mountain_path = "results/mountain.csv"
    instr_path = "results/instructions.csv"

    if os.path.exists(bench_path):
        df = pd.read_csv(bench_path)
        plot_cycles_per_key(df)
        plot_speedup(df)

    if os.path.exists(sim_path):
        sim = pd.read_csv(sim_path)
        plot_misses(sim)

    if os.path.exists(mountain_path):
        mtn = pd.read_csv(mountain_path)
        plot_mountain(mtn)

    if os.path.exists(instr_path):
        instr = pd.read_csv(instr_path)
        plot_instructions(instr)

    plt.show()


if __name__ == "__main__":
    main()
