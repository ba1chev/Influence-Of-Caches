import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(14, 8))
fig.patch.set_facecolor('white')

for ax in (ax_l, ax_r):
    ax.set_xlim(-0.5, 10.5)
    ax.set_ylim(-1.5, 9.5)
    ax.set_aspect('equal')
    ax.axis('off')


def draw_node(ax, x, y, r=0.22, fill='white', lw=1.2):
    c = plt.Circle((x, y), r, fc=fill, ec='black', lw=lw, zorder=3)
    ax.add_patch(c)


def draw_edge(ax, x1, y1, x2, y2):
    ax.plot([x1, x2], [y1, y2], 'k-', lw=0.9, zorder=1)


def draw_array(ax, vals, x_start, y, cell_w=0.9, cell_h=0.55, fontsize=9):
    for i, v in enumerate(vals):
        cx = x_start + i * cell_w
        rect = patches.FancyBboxPatch((cx - cell_w/2, y - cell_h/2), cell_w, cell_h,
                                       boxstyle="square,pad=0", fc='white', ec='black', lw=1.0, zorder=3)
        ax.add_patch(rect)
        ax.text(cx, y, str(v), ha='center', va='center', fontsize=fontsize,
                fontfamily='serif', zorder=4)


# --- Binary heap tree (left): depth 4 = log₂(15)+1 ---
# 15 nodes for illustration
binary_positions = {}
levels_b = {
    0: [5.0],
    1: [2.5, 7.5],
    2: [1.25, 3.75, 6.25, 8.75],
    3: [0.6, 1.9, 3.1, 4.4, 5.6, 6.9, 8.1, 9.4],
}

y_levels_b = {0: 7.5, 1: 6.0, 2: 4.5, 3: 3.0}

idx = 0
for level in range(4):
    for i, x in enumerate(levels_b[level]):
        binary_positions[idx] = (x, y_levels_b[level])
        idx += 1

# Draw edges
for i in range(15):
    left = 2 * i + 1
    right = 2 * i + 2
    px, py = binary_positions[i]
    if left < 15:
        cx, cy = binary_positions[left]
        draw_edge(ax_l, px, py, cx, cy)
    if right < 15:
        cx, cy = binary_positions[right]
        draw_edge(ax_l, px, py, cx, cy)

# Draw nodes
for i in range(15):
    x, y = binary_positions[i]
    draw_node(ax_l, x, y)

# depth labels on right side
for level in range(4):
    rx = 10.2
    ry = y_levels_b[level]
    ax_l.text(rx, ry, f'd={level}', ha='left', va='center', fontsize=8,
              fontfamily='serif', color='gray')

# Array below
vals = [91, 65, 37, 22, 12, 8, 13, 4]
draw_array(ax_l, vals, x_start=1.35, y=1.3, cell_w=1.05, cell_h=0.55, fontsize=9)
ax_l.text(5.0, 2.1, 'array (implicit binary heap layout)', ha='center', va='center',
          fontsize=9, fontfamily='serif', style='italic')

# Arrows showing sift-down jumps
for start_i, color, alpha in [(0, 'black', 0.35)]:
    path_indices = [0, 1, 3, 7]  # root -> left -> left -> left
    for k in range(len(path_indices) - 1):
        x1, y1 = binary_positions[path_indices[k]]
        x2, y2 = binary_positions[path_indices[k + 1]]
        ax_l.annotate('', xy=(x2, y2 + 0.25), xytext=(x1, y1 - 0.25),
                      arrowprops=dict(arrowstyle='->', color='red', lw=1.8, alpha=0.6),
                      zorder=5)

ax_l.text(5.0, 0.3, 'sift-down traverses log₂(n) = 4 levels\n'
          'parent → child jumps span distant array indices → cache misses',
          ha='center', va='center', fontsize=8.5, fontfamily='serif', style='italic', color='#333333')

# Title
ax_l.text(5.0, 9.1, '(a) Naive — binary heap (2-ary)', ha='center', va='center',
          fontsize=12, fontfamily='serif', fontweight='bold')


# --- 4-ary heap tree (right): depth 2+root = 3 levels for 21 nodes, show ~13 ---
quad_positions = {}
levels_q = {
    0: [5.0],
    1: [2.0, 3.8, 6.2, 8.0],
    2: [],
}
# 4 children per level-1 node (16 total at level 2), show a subset
l2_groups = [
    [0.8, 1.4, 2.0, 2.6],
    [3.0, 3.6, 4.2, 4.8],
    [5.4, 6.0, 6.6, 7.2],
    [7.6, 8.2, 8.8, 9.4],
]
for g in l2_groups:
    levels_q[2].extend(g)

y_levels_q = {0: 7.5, 1: 5.5, 2: 3.5}

idx = 0
for level in range(3):
    for x in levels_q[level]:
        quad_positions[idx] = (x, y_levels_q[level])
        idx += 1

n_q = idx

# Draw edges: root(0) -> children 1..4, node i -> children 4i+1..4i+4
for i in range(n_q):
    for c in range(4 * i + 1, min(4 * i + 5, n_q)):
        px, py = quad_positions[i]
        cx, cy = quad_positions[c]
        draw_edge(ax_r, px, py, cx, cy)

# Draw nodes
for i in range(n_q):
    x, y = quad_positions[i]
    draw_node(ax_r, x, y)

# depth labels
for level in range(3):
    rx = 10.2
    ry = y_levels_q[level]
    ax_r.text(rx, ry, f'd={level}', ha='left', va='center', fontsize=8,
              fontfamily='serif', color='gray')

# Array below
draw_array(ax_r, vals, x_start=1.35, y=1.3, cell_w=1.05, cell_h=0.55, fontsize=9)
ax_r.text(5.0, 2.1, 'array (implicit 4-ary heap layout)', ha='center', va='center',
          fontsize=9, fontfamily='serif', style='italic')

# Arrows showing sift-down jumps (shorter!)
path_indices_q = [0, 1, 5]  # root -> first child -> first grandchild
for k in range(len(path_indices_q) - 1):
    x1, y1 = quad_positions[path_indices_q[k]]
    x2, y2 = quad_positions[path_indices_q[k + 1]]
    ax_r.annotate('', xy=(x2, y2 + 0.25), xytext=(x1, y1 - 0.25),
                  arrowprops=dict(arrowstyle='->', color='red', lw=1.8, alpha=0.6),
                  zorder=5)

ax_r.text(5.0, 0.3, 'sift-down traverses log₄(n) = 2 levels\n'
          'half the depth → half the cache-line crossings per sift',
          ha='center', va='center', fontsize=8.5, fontfamily='serif', style='italic', color='#333333')

# Title
ax_r.text(5.0, 9.1, '(b) Cache-tuned — 4-ary heap', ha='center', va='center',
          fontsize=12, fontfamily='serif', fontweight='bold')

# Divider
line_x = 0.5
fig.patches.append(patches.FancyBboxPatch(
    (0.498, 0.05), 0.004, 0.9, transform=fig.transFigure,
    boxstyle="square,pad=0", fc='black', ec='none', alpha=0.3, zorder=10
))

# Bottom caption
fig.text(0.5, 0.02,
         'Figure 5.  Two variants of heapsort.  The 4-ary heap halves tree depth,\n'
         'reducing the number of parent → child jumps that cross cache-line boundaries.',
         ha='center', va='center', fontsize=10, fontfamily='serif', style='italic')

fig.tight_layout(rect=[0, 0.06, 1, 0.97])
fig.savefig('results/heapsort_comparison.png', dpi=200, bbox_inches='tight',
            facecolor='white', edgecolor='none')
fig.savefig('results/heapsort_comparison.pdf', bbox_inches='tight',
            facecolor='white', edgecolor='none')
print("saved to results/heapsort_comparison.png and .pdf")
plt.show()
