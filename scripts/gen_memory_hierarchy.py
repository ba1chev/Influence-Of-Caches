import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# --- Data ---
levels = [
    {"label": "Registers",  "size": "~1 KiB",    "latency": "~0.3 ns (1 cycle)"},
    {"label": "L1 Cache",   "size": "128 KiB",   "latency": "~1 ns (3–4 cycles)"},
    {"label": "L2 Cache",   "size": "16 MiB",    "latency": "~4 ns (12–15 cycles)"},
    {"label": "L3 / SLC",   "size": "24 MiB",    "latency": "~12 ns (35–50 cycles)"},
    {"label": "Main Memory (DRAM)", "size": "48 GiB", "latency": "~60 ns (200+ cycles)"},
]

n = len(levels)

# Colors — gradient from warm (fast) to cool (slow)
colors = ['#1a9641', '#6db33f', '#fdae61', '#f46d43', '#d73027']

# --- Plot ---
fig, ax = plt.subplots(figsize=(8, 6))

# Pyramid geometry
top_y = 5.0
layer_height = 0.85
gap = 0.1
min_width = 1.8
max_width = 9.0

for i, level in enumerate(levels):
    y_bottom = top_y - (i + 1) * (layer_height + gap)
    y_center = y_bottom + layer_height / 2

    # Width increases linearly per level (trapezoid look)
    w_top = min_width + (max_width - min_width) * (i / (n - 1)) * 0.85
    w_bot = min_width + (max_width - min_width) * ((i + 0.8) / (n - 1)) * 0.85

    # Draw trapezoid
    verts = [
        (-w_top / 2, y_bottom + layer_height),  # top-left
        (w_top / 2, y_bottom + layer_height),    # top-right
        (w_bot / 2, y_bottom),                   # bottom-right
        (-w_bot / 2, y_bottom),                  # bottom-left
    ]
    poly = mpatches.Polygon(verts, closed=True, facecolor=colors[i],
                            edgecolor='white', linewidth=1.5, alpha=0.9)
    ax.add_patch(poly)

    # Center label (level name)
    ax.text(0, y_center, level["label"], ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # Left annotation (size)
    ax.text(-max_width / 2 - 0.3, y_center, level["size"],
            ha='right', va='center', fontsize=9, color='#333333')

    # Right annotation (latency)
    ax.text(max_width / 2 + 0.3, y_center, level["latency"],
            ha='left', va='center', fontsize=9, color='#333333')

# Column headers
header_y = top_y + 0.15
ax.text(-max_width / 2 - 0.3, header_y, "Capacity", ha='right', va='bottom',
        fontsize=10, fontweight='bold', color='#555555')
ax.text(max_width / 2 + 0.3, header_y, "Latency", ha='left', va='bottom',
        fontsize=10, fontweight='bold', color='#555555')

# Side arrows
arrow_x_left = -max_width / 2 - 1.8
arrow_y_top = top_y - (layer_height + gap) + layer_height / 2
arrow_y_bot = top_y - n * (layer_height + gap) + layer_height / 2

ax.annotate('', xy=(arrow_x_left, arrow_y_bot), xytext=(arrow_x_left, arrow_y_top),
            arrowprops=dict(arrowstyle='->', color='#555555', lw=1.5))
ax.text(arrow_x_left - 0.15, (arrow_y_top + arrow_y_bot) / 2, 'Larger',
        ha='right', va='center', fontsize=9, color='#555555', rotation=90)

arrow_x_right = max_width / 2 + 2.8
ax.annotate('', xy=(arrow_x_right, arrow_y_bot), xytext=(arrow_x_right, arrow_y_top),
            arrowprops=dict(arrowstyle='->', color='#555555', lw=1.5))
ax.text(arrow_x_right + 0.15, (arrow_y_top + arrow_y_bot) / 2, 'Slower',
        ha='left', va='center', fontsize=9, color='#555555', rotation=90)

# Title
ax.set_title('Memory Hierarchy', fontsize=14, fontweight='bold', pad=15)

# Cleanup
ax.set_xlim(-7, 7)
ax.set_ylim(top_y - n * (layer_height + gap) - 0.5, top_y + 0.6)
ax.set_aspect('equal')
ax.axis('off')

plt.tight_layout()
plt.savefig('results/memory_hierarchy_pyramid.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/memory_hierarchy_pyramid.png")
