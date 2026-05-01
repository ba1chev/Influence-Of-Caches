import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, ax = plt.subplots(figsize=(10, 3.5))

# Timeline
y_line = 2.0
x_start = 0.5
x_end = 9.5

ax.plot([x_start, x_end], [y_line, y_line], '-', color='#333333', lw=1.5)

# Events on timeline
events = [
    {"x": 1.5, "label": "Partition\ncompletes\n(data hot in L1)", "color": "#2ca02c"},
    {"x": 3.5, "label": "Recurse into\nother partitions\n(new data fills L1)", "color": "#ff7f0e"},
    {"x": 5.5, "label": "Small partitions\nevicted from L1\n(capacity miss)", "color": "#d62728"},
    {"x": 7.8, "label": "Deferred insertion\nsort runs\n(data cold → re-fetch)", "color": "#d62728"},
]

for ev in events:
    ax.plot(ev["x"], y_line, 'o', color=ev["color"], markersize=10, zorder=3)
    ax.text(ev["x"], y_line + 0.3, ev["label"], ha='center', va='bottom',
            fontsize=8.5, color=ev["color"], fontweight='bold', linespacing=1.3)

# Time arrow
ax.annotate('', xy=(x_end + 0.1, y_line), xytext=(x_end - 0.01, y_line),
            arrowprops=dict(arrowstyle='->', color='#333333', lw=1.5))
ax.text(x_end + 0.2, y_line, 'time', ha='left', va='center', fontsize=9,
        color='#666666')

# Cache state bar below
bar_y = 0.8
bar_h = 0.4

# Hot region
rect_hot = mpatches.FancyBboxPatch((1.0, bar_y), 2.0, bar_h,
                                    boxstyle="round,pad=0.05",
                                    facecolor='#2ca02c', alpha=0.7,
                                    edgecolor='none')
ax.add_patch(rect_hot)
ax.text(2.0, bar_y + bar_h / 2, 'L1: HOT', ha='center', va='center',
        fontsize=8, color='white', fontweight='bold')

# Evicting region
rect_evict = mpatches.FancyBboxPatch((3.0, bar_y), 2.5, bar_h,
                                      boxstyle="round,pad=0.05",
                                      facecolor='#ff7f0e', alpha=0.7,
                                      edgecolor='none')
ax.add_patch(rect_evict)
ax.text(4.25, bar_y + bar_h / 2, 'L1: being replaced', ha='center', va='center',
        fontsize=8, color='white', fontweight='bold')

# Cold region
rect_cold = mpatches.FancyBboxPatch((5.5, bar_y), 3.5, bar_h,
                                     boxstyle="round,pad=0.05",
                                     facecolor='#d62728', alpha=0.7,
                                     edgecolor='none')
ax.add_patch(rect_cold)
ax.text(7.25, bar_y + bar_h / 2, 'L1: COLD (must re-fetch from L2/L3)',
        ha='center', va='center', fontsize=8, color='white', fontweight='bold')

ax.text(0.5, bar_y + bar_h / 2, 'Cache\nstate:', ha='right', va='center',
        fontsize=8, color='#333333', fontweight='bold')

# Title
ax.set_title('Sedgewick Quicksort: Deferred Insertion Sort Causes Cache Misses',
             fontsize=12, fontweight='bold', pad=12)

# vs label
ax.text(5.0, 0.15, 'qs_mtuned fix: run insertion sort at step 1 (while data is still hot)',
        ha='center', va='top', fontsize=9, color='#1f77b4',
        fontweight='bold', style='italic')

ax.set_xlim(0, 10)
ax.set_ylim(-0.1, 3.8)
ax.axis('off')

plt.tight_layout()
plt.savefig('results/small_partition_problem.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/small_partition_problem.png")
