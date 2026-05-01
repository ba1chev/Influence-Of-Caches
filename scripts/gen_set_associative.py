import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, ax = plt.subplots(figsize=(10, 6))

# --- Part 1: Address breakdown (top) ---
addr_y = 5.0
addr_h = 0.6
total_w = 8.0

fields = [
    {"label": "Tag", "bits": "bits [63:14]", "width": 3.2, "color": "#1f77b4"},
    {"label": "Set Index", "bits": "bits [13:7]", "width": 2.4, "color": "#2ca02c"},
    {"label": "Offset", "bits": "bits [6:0]", "width": 2.4, "color": "#ff7f0e"},
]

x_cursor = 0.5
for f in fields:
    rect = mpatches.FancyBboxPatch((x_cursor, addr_y), f["width"], addr_h,
                                    boxstyle="round,pad=0.05",
                                    facecolor=f["color"], edgecolor='white',
                                    linewidth=1.5, alpha=0.85)
    ax.add_patch(rect)
    ax.text(x_cursor + f["width"] / 2, addr_y + addr_h / 2 + 0.05,
            f["label"], ha='center', va='center', fontsize=10,
            fontweight='bold', color='white')
    ax.text(x_cursor + f["width"] / 2, addr_y - 0.15,
            f["bits"], ha='center', va='top', fontsize=8, color='#555555')
    x_cursor += f["width"] + 0.1

ax.text(0.5 + total_w / 2, addr_y + addr_h + 0.25,
        'Memory Address Decomposition (128B line, 128 sets, 8-way)',
        ha='center', va='bottom', fontsize=11, fontweight='bold', color='#333333')

# --- Part 2: Cache sets (bottom) ---
n_sets_shown = 6
n_ways = 8
set_cell_w = 0.9
set_cell_h = 0.45
sets_start_x = 1.0
sets_start_y = 1.0
set_gap = 0.6

# Draw sets
for s in range(n_sets_shown):
    y = sets_start_y + (n_sets_shown - 1 - s) * (set_cell_h + 0.12)

    # Set label
    if s < 3:
        label = f"Set {s}"
    elif s == 3:
        label = "..."
    elif s == 4:
        label = "Set 126"
    else:
        label = "Set 127"

    ax.text(sets_start_x - 0.15, y + set_cell_h / 2, label,
            ha='right', va='center', fontsize=8, color='#333333')

    if s == 3:
        ax.text(sets_start_x + n_ways * set_cell_w / 2, y + set_cell_h / 2,
                '. . .', ha='center', va='center', fontsize=12, color='#999999')
        continue

    for w in range(n_ways):
        x = sets_start_x + w * set_cell_w
        fc = '#e8f4e8' if s != 1 else '#cce5ff'
        rect = mpatches.FancyBboxPatch((x, y), set_cell_w - 0.05, set_cell_h,
                                        boxstyle="square,pad=0",
                                        facecolor=fc, edgecolor='#aaaaaa',
                                        linewidth=0.6)
        ax.add_patch(rect)

# Way labels on top
for w in range(n_ways):
    x = sets_start_x + w * set_cell_w + (set_cell_w - 0.05) / 2
    y_top = sets_start_y + (n_sets_shown - 1) * (set_cell_h + 0.12) + set_cell_h + 0.1
    ax.text(x, y_top, f"Way {w}", ha='center', va='bottom',
            fontsize=7, color='#666666')

# Arrow from Set Index to sets
idx_center_x = 0.5 + fields[0]["width"] + 0.1 + fields[1]["width"] / 2
set1_y = sets_start_y + (n_sets_shown - 1 - 1) * (set_cell_h + 0.12) + set_cell_h
ax.annotate('', xy=(sets_start_x + n_ways * set_cell_w / 2, set1_y + 0.8),
            xytext=(idx_center_x, addr_y - 0.3),
            arrowprops=dict(arrowstyle='->', color='#2ca02c', lw=1.5,
                           connectionstyle='arc3,rad=-0.1'))
ax.text(idx_center_x + 1.5, (addr_y + set1_y) / 2 + 0.6,
        'Selects set', ha='left', va='center', fontsize=9,
        color='#2ca02c', style='italic')

# Note about tag comparison
ax.text(sets_start_x + n_ways * set_cell_w + 0.3,
        sets_start_y + 2 * (set_cell_h + 0.12) + set_cell_h / 2,
        '← Tag compared\n   against all\n   ways in set\n   (parallel)',
        ha='left', va='center', fontsize=8, color='#1f77b4', style='italic')

# Cleanup
ax.set_xlim(-0.5, 10)
ax.set_ylim(0.3, addr_y + addr_h + 0.7)
ax.set_aspect('equal')
ax.axis('off')

plt.tight_layout()
plt.savefig('results/set_associative_diagram.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/set_associative_diagram.png")
