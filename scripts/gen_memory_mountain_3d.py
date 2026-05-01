import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

df = pd.read_csv('results/mountain.csv')

# Pivot to 2D grid
pivot = df.pivot_table(index='stride_bytes', columns='working_set_bytes',
                       values='gibyte_per_s')

sizes = pivot.columns.values
strides = pivot.index.values
X, Y = np.meshgrid(np.log2(sizes), np.log2(strides))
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
plt.show()
print("Saved: results/memory_mountain_3d.png")
