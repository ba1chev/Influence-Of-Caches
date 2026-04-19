import os
import argparse

import pandas as pd
import matplotlib.pyplot as plt

# Apple M4 Pro P-core defaults; element size = 4 bytes (uint32)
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
    "radix_swc"
]

COLORS = {
    "std_sort":     "#444444",
    "qs_sedgewick": "#1f77b4",
    "qs_mtuned":    "#0a4d8c",
    "msort_base":   "#2ca02c",
    "msort_tiled":  "#1a6b1a",
    "msort_multi":  "#155b15",
    "radix_naive":  "#d62728",
    "radix_swc":    "#8b1a1b"
}

MARKERS = {
    "std_sort":     "x",
    "qs_sedgewick": "o",
    "qs_mtuned":    "s",
    "msort_base":   "^",
    "msort_tiled":  "v",
    "msort_multi":  "D",
    "radix_naive":  "P",
    "radix_swc":    "*"
}


def overlay_cache_bounds(ax) -> None:
    yl = ax.get_ylim()
    for n, lbl in CACHE_BOUNDS:
        ax.axvline(n, linestyle=":", color="grey", alpha=0.55, linewidth=1)
        ax.text(n, yl[1] * 0.97, lbl, rotation=90, ha="right", va="top",
                color="grey", fontsize=8)
    ax.set_ylim(*yl)


def aggregate_bench(df: pd.DataFrame) -> pd.DataFrame:
    g = (df.groupby(["algorithm", "n", "distribution"])
            .agg(med=("cycles_per_key", "median"),
                 q1=("cycles_per_key", lambda s: s.quantile(0.25)),
                 q3=("cycles_per_key", lambda s: s.quantile(0.75)),
                 ns_med=("wall_time_ns", "median"))
            .reset_index())
    return g


def plot_cycles_per_key(agg: pd.DataFrame, dist: str) -> None:
    sub = agg[agg.distribution == dist]
    if sub.empty:
        return
    fig, ax = plt.subplots(figsize=(9, 5.5), num=f"cycles per key — {dist}")
    for algo in ALGO_ORDER:
        s = sub[sub.algorithm == algo].sort_values("n")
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
    ax.set_ylabel("cycles per key  (≈ wall time × 4.512 GHz / n)")
    ax.set_title(f"Sort performance on Apple M4 Pro — distribution: {dist}")
    ax.grid(True, alpha=0.25, which="both")
    overlay_cache_bounds(ax)
    ax.legend(loc="upper left", fontsize=9, ncol=2)
    fig.tight_layout()


def plot_speedup(agg: pd.DataFrame) -> None:
    if "std_sort" not in set(agg.algorithm):
        return
    base = (agg[(agg.algorithm == "std_sort") & (agg.distribution == "uniform")] [["n", "med"]].rename(columns={"med": "base"}))
    sub = agg[agg.distribution == "uniform"].merge(base, on="n", how="inner")
    sub["speedup"] = sub["base"] / sub["med"]
    fig, ax = plt.subplots(figsize=(9, 5.5), num="speedup vs std::sort")
    for algo in ALGO_ORDER:
        s = sub[sub.algorithm == algo].sort_values("n")
        if s.empty or algo == "std_sort":
            continue
        ax.plot(s.n, s.speedup, marker=MARKERS.get(algo, "o"),color=COLORS.get(algo), label=algo, linewidth=1.5)
    ax.axhline(1.0, color="black", linestyle="--", alpha=0.4, label="std::sort")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("n (uint32 keys, log2 scale)")
    ax.set_ylabel("speedup over std::sort  (>1 = faster)")
    ax.set_title("Speedup vs std::sort (uniform input) on Apple M4 Pro")
    ax.grid(True, alpha=0.25, which="both")
    overlay_cache_bounds(ax)
    ax.legend(loc="best", fontsize=9, ncol=2)
    fig.tight_layout()


def plot_misses(sim: pd.DataFrame) -> None:
    sub = sim[sim.distribution == "uniform"].copy()
    if sub.empty:
        return
    sub = (sub.groupby(["algorithm", "n"]) .agg(
        l1=("l1_misses_per_key", "mean"), l2=("l2_misses_per_key", "mean"), slc=("slc_misses_per_key", "mean")).reset_index())

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), sharex=True, num="cache misses per key")
    titles = ["L1D misses per key", "L2 misses per key", "SLC misses per key"]
    cols = ["l1", "l2", "slc"]
    for ax, col, title in zip(axes, cols, titles):
        for algo in ALGO_ORDER:
            s = sub[sub.algorithm == algo].sort_values("n")
            if s.empty:
                continue
            ax.plot(s.n, s[col], marker=MARKERS.get(algo, "o"), color=COLORS.get(algo), label=algo, linewidth=1.5)
        ax.set_xscale("log", base=2)
        ax.set_xlabel("n")
        ax.set_title(title)
        ax.grid(True, alpha=0.25, which="both")
    axes[0].set_ylabel("misses / key (simulated, M4 Pro hierarchy)")
    axes[-1].legend(loc="upper left", fontsize=8, ncol=2, bbox_to_anchor=(1.02, 1.0))
    fig.suptitle("Algorithmic cache-miss profile (3-level LRU simulator)")
    fig.tight_layout()


def plot_instructions(instr: pd.DataFrame) -> None:
    sub = instr[instr.distribution == "uniform"].copy()
    if sub.empty:
        return
    sub = (sub.groupby(["algorithm", "n"])
              .agg(ipk=("instructions_per_key", "mean"))
              .reset_index())

    fig, ax = plt.subplots(figsize=(9, 5.5), num="instructions per key")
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
    ax.set_title("Algorithmic work (retired instructions / key) on Apple M4 Pro\n"
                 "(includes ~9 instr/key per-trial overhead, identical across algos)")
    ax.grid(True, alpha=0.25, which="both")
    overlay_cache_bounds(ax)
    ax.legend(loc="best", fontsize=9, ncol=2)
    fig.tight_layout()


def plot_mountain(mtn: pd.DataFrame) -> None:
    pivot = mtn.pivot(index="stride_bytes", columns="working_set_bytes", values="gibyte_per_s")
    pivot = pivot.sort_index().sort_index(axis=1)
    fig, ax = plt.subplots(figsize=(10, 5), num="memory mountain")
    im = ax.imshow(pivot.values, aspect="auto", origin="lower", cmap="viridis")
    ax.set_xticks(range(pivot.shape[1]))
    ax.set_xticklabels([f"{c // 1024}K" if c < (1 << 20) else f"{c // (1 << 20)}M" for c in pivot.columns], rotation=45, ha="right")
    ax.set_yticks(range(pivot.shape[0]))
    ax.set_yticklabels(pivot.index)
    ax.set_xlabel("working set size")
    ax.set_ylabel("stride (bytes)")
    ax.set_title("Memory mountain — read throughput (GiB/s) on Apple M4 Pro")
    plt.colorbar(im, ax=ax, label="GiB/s")
    fig.tight_layout()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--bench")
    p.add_argument("--sim")
    p.add_argument("--mountain")
    p.add_argument("--instructions")
    args = p.parse_args()

    if args.bench and os.path.exists(args.bench):
        df = pd.read_csv(args.bench)
        agg = aggregate_bench(df)
        for dist in agg.distribution.unique():
            plot_cycles_per_key(agg, dist)
        plot_speedup(agg)

    if args.sim and os.path.exists(args.sim):
        sim = pd.read_csv(args.sim)
        plot_misses(sim)

    if args.mountain and os.path.exists(args.mountain):
        mtn = pd.read_csv(args.mountain)
        plot_mountain(mtn)

    if args.instructions and os.path.exists(args.instructions):
        instr = pd.read_csv(args.instructions)
        plot_instructions(instr)

    plt.show()


if __name__ == "__main__":
    main()
