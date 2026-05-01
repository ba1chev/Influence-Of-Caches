import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# ============================================================
# FIGURE 1: Tiled Mergesort
# ============================================================
fig, ax = plt.subplots(figsize=(10, 5.5))

# --- Phase 1: Array split into tiles ---
n_tiles = 4
tile_w = 2.0
tile_h = 0.7
tile_gap = 0.3
tiles_start_x = 0.8
phase1_y = 4.0

ax.text(tiles_start_x + (n_tiles * (tile_w + tile_gap)) / 2 - tile_gap / 2,
        phase1_y + tile_h + 0.6,
        'Phase 1: Sort each tile independently (tile fits in L2)',
        ha='center', va='bottom', fontsize=11, fontweight='bold', color='#2ca02c')

for i in range(n_tiles):
    x = tiles_start_x + i * (tile_w + tile_gap)
    rect = mpatches.FancyBboxPatch((x, phase1_y), tile_w, tile_h,
                                    boxstyle="round,pad=0.05",
                                    facecolor='#e8f4e8', edgecolor='#2ca02c',
                                    linewidth=1.5)
    ax.add_patch(rect)
    ax.text(x + tile_w / 2, phase1_y + tile_h / 2,
            f'Tile {i}\n(≤ L2 size)', ha='center', va='center',
            fontsize=9, color='#333')

    # Small sort icon inside
    ax.text(x + tile_w - 0.2, phase1_y + 0.1, '↕ sort', ha='right', va='bottom',
            fontsize=7, color='#2ca02c', style='italic')

# L2 bracket
ax.annotate('', xy=(tiles_start_x, phase1_y - 0.15),
            xytext=(tiles_start_x + tile_w, phase1_y - 0.15),
            arrowprops=dict(arrowstyle='<->', color='#1f77b4', lw=1.2))
ax.text(tiles_start_x + tile_w / 2, phase1_y - 0.35, '≤ L2 cache',
        ha='center', va='top', fontsize=8, color='#1f77b4', fontweight='bold')

# --- Phase 2: Bottom-up merge ---
phase2_y = 1.5

ax.text(tiles_start_x + (n_tiles * (tile_w + tile_gap)) / 2 - tile_gap / 2,
        phase2_y + tile_h + 0.6,
        'Phase 2: Merge sorted tiles bottom-up (2-way merge)',
        ha='center', va='bottom', fontsize=11, fontweight='bold', color='#1f77b4')

# Merge pass 1: pairs
merge1_positions = []
for i in range(0, n_tiles, 2):
    x = tiles_start_x + i * (tile_w + tile_gap) + tile_gap / 2
    w = 2 * tile_w + tile_gap
    rect = mpatches.FancyBboxPatch((x, phase2_y), w, tile_h,
                                    boxstyle="round,pad=0.05",
                                    facecolor='#cce5ff', edgecolor='#1f77b4',
                                    linewidth=1.5)
    ax.add_patch(rect)
    ax.text(x + w / 2, phase2_y + tile_h / 2,
            f'Merged [{i},{i+1}]', ha='center', va='center',
            fontsize=9, color='#333')
    merge1_positions.append((x + w / 2, phase2_y + tile_h))

# Arrows from tiles to merged
for i in range(n_tiles):
    x_src = tiles_start_x + i * (tile_w + tile_gap) + tile_w / 2
    x_dst = merge1_positions[i // 2][0]
    ax.annotate('', xy=(x_dst, phase2_y + tile_h + 0.02),
                xytext=(x_src, phase1_y - 0.02),
                arrowprops=dict(arrowstyle='->', color='#888', lw=0.8,
                               connectionstyle='arc3,rad=0.0'))

# Final output
final_y = 0.2
full_w = n_tiles * tile_w + (n_tiles - 1) * tile_gap
rect = mpatches.FancyBboxPatch((tiles_start_x, final_y),
                                full_w, tile_h * 0.6,
                                boxstyle="round,pad=0.05",
                                facecolor='#fff3cd', edgecolor='#ff7f0e',
                                linewidth=1.5)
ax.add_patch(rect)
ax.text(tiles_start_x + full_w / 2, final_y + tile_h * 0.3,
        'Fully sorted array', ha='center', va='center',
        fontsize=10, color='#333', fontweight='bold')

# Arrows from merged pairs to final
for (mx, my) in merge1_positions:
    ax.annotate('', xy=(tiles_start_x + full_w / 2, final_y + tile_h * 0.6 + 0.02),
                xytext=(mx, phase2_y - 0.02),
                arrowprops=dict(arrowstyle='->', color='#888', lw=0.8))

# Key insight box
ax.text(9.5, 2.5,
        'Key insight:\nPhase 1 has almost\nzero L2 misses\n(all data fits in cache)',
        ha='center', va='center', fontsize=9, color='#2ca02c',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#f0fff0',
                  edgecolor='#2ca02c', linewidth=0.8))

ax.set_title('Tiled Mergesort: Exploiting L2 Locality',
             fontsize=13, fontweight='bold', pad=12)

ax.set_xlim(-0.2, 11)
ax.set_ylim(-0.3, 5.8)
ax.axis('off')

plt.tight_layout()
plt.savefig('results/tiled_mergesort.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/tiled_mergesort.png")


# ============================================================
# FIGURE 2: Multi-way Merge (4-ary k-way)
# ============================================================
fig, ax = plt.subplots(figsize=(10, 5.5))

# 4 input streams
n_streams = 4
stream_x = 0.8
stream_w = 1.8
stream_h = 0.6
stream_gap = 0.25
streams_top_y = 4.5

ax.text(stream_x + stream_w / 2, streams_top_y + stream_h + 0.3,
        'Sorted tiles\n(4 input streams)',
        ha='center', va='bottom', fontsize=10, fontweight='bold', color='#333')

stream_colors = ['#cce5ff', '#d4edda', '#fff3cd', '#f8d7da']
for i in range(n_streams):
    y = streams_top_y - i * (stream_h + stream_gap)
    rect = mpatches.FancyBboxPatch((stream_x, y), stream_w, stream_h,
                                    boxstyle="round,pad=0.05",
                                    facecolor=stream_colors[i],
                                    edgecolor='#666', linewidth=1.0)
    ax.add_patch(rect)
    ax.text(stream_x + stream_w / 2, y + stream_h / 2,
            f'Stream {i} (sorted tile)', ha='center', va='center',
            fontsize=8, color='#333')

# 4-ary min-heap (center)
heap_x = 5.0
heap_y = 3.5
heap_r = 0.6

heap_circle = plt.Circle((heap_x, heap_y), heap_r,
                           facecolor='#ff7f0e', edgecolor='white',
                           linewidth=2, zorder=3)
ax.add_patch(heap_circle)
ax.text(heap_x, heap_y, '4-ary\nmin-heap', ha='center', va='center',
        fontsize=9, fontweight='bold', color='white', zorder=4)

# Arrows: streams → heap
for i in range(n_streams):
    y_src = streams_top_y - i * (stream_h + stream_gap) + stream_h / 2
    ax.annotate('', xy=(heap_x - heap_r - 0.05, heap_y),
                xytext=(stream_x + stream_w + 0.05, y_src),
                arrowprops=dict(arrowstyle='->', color='#666', lw=1.0,
                               connectionstyle='arc3,rad=0.0'))

# Output stream (right)
out_x = 7.0
out_w = 2.5
out_y = heap_y - stream_h / 2
rect = mpatches.FancyBboxPatch((out_x, out_y), out_w, stream_h,
                                boxstyle="round,pad=0.05",
                                facecolor='#e8f4e8', edgecolor='#2ca02c',
                                linewidth=1.5)
ax.add_patch(rect)
ax.text(out_x + out_w / 2, out_y + stream_h / 2,
        'Merged output (sorted)', ha='center', va='center',
        fontsize=9, fontweight='bold', color='#333')

# Arrow: heap → output
ax.annotate('', xy=(out_x - 0.05, heap_y),
            xytext=(heap_x + heap_r + 0.05, heap_y),
            arrowprops=dict(arrowstyle='->', color='#2ca02c', lw=2.0))

# Comparison: 2-way vs 4-way
comp_y = 0.8
ax.text(5.0, comp_y + 0.9, '2-way merge: log₂(tiles) passes over data',
        ha='center', fontsize=9, color='#d62728')
ax.text(5.0, comp_y + 0.4, '4-way merge: log₄(tiles) passes over data  (half!)',
        ha='center', fontsize=9, color='#2ca02c', fontweight='bold')
ax.text(5.0, comp_y - 0.2, '→ Fewer passes = fewer total cache misses',
        ha='center', fontsize=10, color='#333', style='italic')

# Trade-off box
ax.text(8.5, 1.8,
        'Trade-off:\nMore comparisons\nper element\n(heap operations)\n\nBut fewer total\nmemory passes',
        ha='center', va='center', fontsize=8, color='#555',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='#f9f9f9',
                  edgecolor='#cccccc', linewidth=0.8))

ax.set_title('Multi-way Merge: 4 Streams via Min-Heap (Fewer Passes)',
             fontsize=13, fontweight='bold', pad=12)

ax.set_xlim(-0.2, 10.5)
ax.set_ylim(0.0, 5.8)
ax.axis('off')

plt.tight_layout()
plt.savefig('results/multiway_merge.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/multiway_merge.png")
