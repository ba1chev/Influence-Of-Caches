import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, ax = plt.subplots(figsize=(9, 3.5))

n = 20
cell_w = 0.4
cell_h = 0.6
start_x = 0.5
y = 1.5

# Draw array cells
for i in range(n):
    x = start_x + i * cell_w
    if i < 5:
        fc = '#cce5ff'  # left scanned region
    elif i > 14:
        fc = '#ffe0cc'  # right scanned region
    else:
        fc = '#f5f5f5'  # unscanned
    rect = mpatches.FancyBboxPatch((x, y), cell_w, cell_h,
                                    boxstyle="square,pad=0",
                                    facecolor=fc, edgecolor='#aaaaaa',
                                    linewidth=0.6)
    ax.add_patch(rect)

# Pivot element (first)
pivot_x = start_x
rect_p = mpatches.FancyBboxPatch((pivot_x, y), cell_w, cell_h,
                                  boxstyle="square,pad=0",
                                  facecolor='#2ca02c', edgecolor='#333333',
                                  linewidth=1.2, alpha=0.8)
ax.add_patch(rect_p)
ax.text(pivot_x + cell_w / 2, y + cell_h + 0.15, 'pivot', ha='center',
        va='bottom', fontsize=8, color='#2ca02c', fontweight='bold')

# Left pointer (i)
i_pos = 5
x_i = start_x + i_pos * cell_w + cell_w / 2
ax.annotate('', xy=(x_i, y - 0.05), xytext=(x_i, y - 0.5),
            arrowprops=dict(arrowstyle='->', color='#1f77b4', lw=2.0))
ax.text(x_i, y - 0.65, 'i →', ha='center', va='top', fontsize=10,
        fontweight='bold', color='#1f77b4')

# Right pointer (j)
j_pos = 14
x_j = start_x + j_pos * cell_w + cell_w / 2
ax.annotate('', xy=(x_j, y - 0.05), xytext=(x_j, y - 0.5),
            arrowprops=dict(arrowstyle='->', color='#d62728', lw=2.0))
ax.text(x_j, y - 0.65, '← j', ha='center', va='top', fontsize=10,
        fontweight='bold', color='#d62728')

# Arrows showing scan direction
ax.annotate('', xy=(start_x + 7 * cell_w, y + cell_h + 0.4),
            xytext=(start_x + 2 * cell_w, y + cell_h + 0.4),
            arrowprops=dict(arrowstyle='->', color='#1f77b4', lw=1.5))
ax.annotate('', xy=(start_x + 12 * cell_w, y + cell_h + 0.4),
            xytext=(start_x + 18 * cell_w, y + cell_h + 0.4),
            arrowprops=dict(arrowstyle='->', color='#d62728', lw=1.5))

ax.text(start_x + 4.5 * cell_w, y + cell_h + 0.55, 'sequential scan',
        ha='center', va='bottom', fontsize=8, color='#1f77b4', style='italic')
ax.text(start_x + 15 * cell_w, y + cell_h + 0.55, 'sequential scan',
        ha='center', va='bottom', fontsize=8, color='#d62728', style='italic')

# Note
ax.text(start_x + n * cell_w / 2, y - 1.2,
        'Both pointers traverse memory sequentially → excellent spatial locality\n'
        '(each cache line used fully before moving to the next)',
        ha='center', va='top', fontsize=9, color='#333333', style='italic')

ax.set_title('Quicksort Partition: Sequential Access Pattern',
             fontsize=13, fontweight='bold', pad=12)

ax.set_xlim(-0.2, start_x + n * cell_w + 0.5)
ax.set_ylim(y - 1.5, y + cell_h + 1.2)
ax.set_aspect('equal')
ax.axis('off')

plt.tight_layout()
plt.savefig('results/quicksort_access_pattern.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/quicksort_access_pattern.png")
