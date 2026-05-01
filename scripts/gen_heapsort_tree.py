import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

fig, ax = plt.subplots(figsize=(10, 7))

# --- Binary heap tree ---
# Level colors showing increasing cache distance
level_colors = ['#1a9641', '#6db33f', '#fdae61', '#f46d43', '#d62728']

def draw_node(ax, x, y, val, level):
    circle = plt.Circle((x, y), 0.3, facecolor=level_colors[min(level, 4)],
                         edgecolor='white', linewidth=1.5, zorder=3)
    ax.add_patch(circle)
    ax.text(x, y, str(val), ha='center', va='center', fontsize=8,
            fontweight='bold', color='white', zorder=4)

# Tree layout (4 levels)
positions = {}
levels_nodes = {0: [0], 1: [1, 2], 2: [3, 4, 5, 6], 3: [7, 8, 9, 10, 11, 12, 13, 14]}

y_base = 6.5
y_gap = 1.5
for level, nodes in levels_nodes.items():
    y = y_base - level * y_gap
    n_nodes = len(nodes)
    x_spread = 8.0 / (2 ** level)
    x_start = 5.0 - (n_nodes - 1) * x_spread / (2 * max(n_nodes - 1, 1))

    for i, node_idx in enumerate(nodes):
        if n_nodes > 1:
            x = 5.0 - (n_nodes - 1) * x_spread / (2 * (n_nodes - 1)) + i * x_spread / (n_nodes - 1) * (n_nodes - 1) / max(n_nodes - 1, 1)
            x = 1.0 + i * 8.0 / (n_nodes - 1) if n_nodes > 1 else 5.0
        else:
            x = 5.0
        positions[node_idx] = (x, y)
        draw_node(ax, x, y, node_idx, level)

# Draw edges
for node_idx in range(7):
    left = 2 * node_idx + 1
    right = 2 * node_idx + 2
    if left in positions:
        px, py = positions[node_idx]
        lx, ly = positions[left]
        ax.plot([px, lx], [py - 0.3, ly + 0.3], '-', color='#aaaaaa', lw=1.0, zorder=1)
    if right in positions:
        px, py = positions[node_idx]
        rx, ry = positions[right]
        ax.plot([px, rx], [py - 0.3, ry + 0.3], '-', color='#aaaaaa', lw=1.0, zorder=1)

# Sift-down path highlight
sift_path = [0, 2, 5, 12]
for i in range(len(sift_path) - 1):
    x1, y1 = positions[sift_path[i]]
    x2, y2 = positions[sift_path[i + 1]]
    ax.annotate('', xy=(x2, y2 + 0.3), xytext=(x1, y1 - 0.3),
                arrowprops=dict(arrowstyle='->', color='#333333', lw=2.0))

ax.text(10.2, 5.0, 'Sift-down path\n(log₂ n hops)\n\nEach level:\ndouble the stride\nin memory',
        ha='left', va='center', fontsize=9, color='#333333', style='italic',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='#f9f9f9', edgecolor='#cccccc'))

# --- Array layout (bottom) ---
arr_y = 0.3
arr_h = 0.5
arr_w = 0.55
arr_start = 0.7

ax.text(5.0, arr_y + arr_h + 0.3, 'Array layout in memory (sequential addresses)',
        ha='center', va='bottom', fontsize=10, fontweight='bold', color='#333333')

for i in range(15):
    x = arr_start + i * arr_w
    level = int(np.log2(i + 1))
    rect = mpatches.FancyBboxPatch((x, arr_y), arr_w - 0.03, arr_h,
                                    boxstyle="square,pad=0",
                                    facecolor=level_colors[min(level, 4)],
                                    edgecolor='white', linewidth=0.8)
    ax.add_patch(rect)
    ax.text(x + arr_w / 2 - 0.015, arr_y + arr_h / 2, str(i),
            ha='center', va='center', fontsize=7, color='white', fontweight='bold')

# Stride annotations
ax.annotate('', xy=(arr_start + 2 * arr_w + arr_w / 2, arr_y - 0.15),
            xytext=(arr_start + 0 * arr_w + arr_w / 2, arr_y - 0.15),
            arrowprops=dict(arrowstyle='<->', color='#333', lw=1.0))
ax.text(arr_start + 1 * arr_w + arr_w / 2, arr_y - 0.3, 'stride 2',
        ha='center', fontsize=7, color='#333')

ax.annotate('', xy=(arr_start + 6 * arr_w + arr_w / 2, arr_y - 0.55),
            xytext=(arr_start + 2 * arr_w + arr_w / 2, arr_y - 0.55),
            arrowprops=dict(arrowstyle='<->', color='#333', lw=1.0))
ax.text(arr_start + 4 * arr_w + arr_w / 2, arr_y - 0.7, 'stride 4',
        ha='center', fontsize=7, color='#333')

# Level legend — placed bottom-left to avoid overlap with tree
for i, (col, lab) in enumerate(zip(level_colors[:4], ['Level 0 (root)', 'Level 1', 'Level 2', 'Level 3 (leaves)'])):
    ax.plot(-1.5, 1.8 - i * 0.4, 'o', color=col, markersize=10)
    ax.text(-1.2, 1.8 - i * 0.4, lab, va='center', fontsize=8, color='#333')

ax.set_title('Binary Heap: Increasing Stride at Each Level',
             fontsize=13, fontweight='bold', pad=10)

ax.set_xlim(-2.0, 12.0)
ax.set_ylim(-1.0, 7.2)
ax.set_aspect('equal')
ax.axis('off')

plt.tight_layout()
plt.savefig('results/heapsort_cache_problem.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/heapsort_cache_problem.png")
