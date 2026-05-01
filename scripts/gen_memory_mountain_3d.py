import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

df = pd.read_csv('results/mountain.csv')

# ============================================================
# 2D version: throughput vs working set size for multiple strides
# ============================================================
fig, ax = plt.subplots(figsize=(10, 6))

strides_to_show = [4, 16, 64, 128, 256, 1024]
colors = ['#1f77b4', '#2ca02c', '#ff7f0e', '#d62728', '#9467bd', '#8c564b']

for stride, color in zip(strides_to_show, colors):
    subset = df[df['stride_bytes'] == stride].sort_values('working_set_bytes')
    if len(subset) == 0:
        continue
    ax.plot(subset['working_set_bytes'], subset['gibyte_per_s'],
            marker='o', color=color, linewidth=2.0, markersize=5,
            markeredgecolor='white', markeredgewidth=0.6,
            label=f'stride = {stride} B', zorder=3)

ax.set_xscale('log', base=2)
ax.set_xlabel('Working set size (bytes)', fontsize=11, labelpad=8)
ax.set_ylabel('Read throughput (GiB/s)', fontsize=11, labelpad=8)
ax.set_title('Memory Mountain (Apple M4 Pro) — Throughput vs Working Set Size',
             fontsize=13, fontweight='bold', pad=12)

# Cache boundary lines
cache_bounds = [
    (128 * 1024, "L1D\n128 KiB"),
    (16 * 1024 * 1024, "L2\n16 MiB"),
]
for bound, label in cache_bounds:
    ax.axvline(bound, color='#999999', linestyle='--', linewidth=1.5, zorder=1)
    ax.text(bound * 1.15, ax.get_ylim()[1] if ax.get_ylim()[1] > 0 else 18,
            label, fontsize=9, color='#666666', va='top', ha='left', fontweight='bold')

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, which='major', linestyle='-', linewidth=0.3, alpha=0.4)
ax.legend(fontsize=9, framealpha=0.9, edgecolor='#cccccc', loc='lower left')
ax.tick_params(axis='both', which='major', labelsize=9)

plt.tight_layout()
plt.savefig('results/memory_mountain_2d.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.close()
print("Saved: results/memory_mountain_2d.png")

# ============================================================
# 3D version (kept for reference)
# ============================================================
pivot = df.pivot_table(index='stride_bytes', columns='working_set_bytes',
                       values='gibyte_per_s')

sizes = pivot.columns.values
strides_all = pivot.index.values
X, Y = np.meshgrid(np.log2(sizes), np.log2(strides_all))
Z = pivot.values

fig = plt.figure(figsize=(9, 6))
ax = fig.add_subplot(111, projection='3d')

surf = ax.plot_surface(X, Y, Z, cmap='viridis', edgecolor='none', alpha=0.9,
                       antialiased=True)

ax.set_xlabel('Working set size (log₂ bytes)', fontsize=9, labelpad=10)
ax.set_ylabel('Stride (log₂ bytes)', fontsize=9, labelpad=10)
ax.set_zlabel('Read throughput (GiB/s)', fontsize=9, labelpad=8)
ax.set_title('Memory Mountain (Apple M4 Pro)', fontsize=13, fontweight='bold', pad=15)

ax.tick_params(axis='both', which='major', labelsize=7)
ax.view_init(elev=25, azim=225)

fig.colorbar(surf, ax=ax, shrink=0.5, aspect=15, label='GiB/s')

plt.tight_layout()
plt.savefig('results/memory_mountain_3d.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.close()
print("Saved: results/memory_mountain_3d.png")
