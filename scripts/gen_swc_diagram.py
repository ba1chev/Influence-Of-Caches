import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, axes = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={'wspace': 0.3})

# ============================================================
# LEFT PANEL: WITHOUT SWC (naive)
# ============================================================
ax = axes[0]
ax.set_title('Without SWC (radix_naive)', fontsize=12, fontweight='bold',
             color='#d62728', pad=10)

# Input array (left column)
input_x = 0.8
n_elems = 6
elem_h = 0.55
elem_w = 0.7
elem_gap = 0.15

input_top_y = 5.0
for i in range(n_elems):
    y = input_top_y - i * (elem_h + elem_gap)
    rect = mpatches.FancyBboxPatch((input_x, y), elem_w, elem_h,
                                    boxstyle="round,pad=0.03",
                                    facecolor='#cce5ff', edgecolor='#1f77b4',
                                    linewidth=1.0)
    ax.add_patch(rect)
    ax.text(input_x + elem_w / 2, y + elem_h / 2, f'key[{i}]',
            ha='center', va='center', fontsize=8, color='#333')

ax.text(input_x + elem_w / 2, input_top_y + elem_h + 0.2, 'Input\n(sequential read)',
        ha='center', va='bottom', fontsize=9, fontweight='bold', color='#333')

# Output buckets (right column, scattered)
bucket_x = 4.5
bucket_w = 1.3
bucket_indices = [7, 203, 42, 156, 91, 12]
bucket_y_positions = [5.2, 4.3, 3.4, 2.5, 1.6, 0.7]

for i, (bidx, by) in enumerate(zip(bucket_indices, bucket_y_positions)):
    rect = mpatches.FancyBboxPatch((bucket_x, by), bucket_w, elem_h,
                                    boxstyle="round,pad=0.03",
                                    facecolor='#ffe0cc', edgecolor='#d62728',
                                    linewidth=1.0)
    ax.add_patch(rect)
    ax.text(bucket_x + bucket_w / 2, by + elem_h / 2, f'Bucket {bidx}',
            ha='center', va='center', fontsize=8, color='#333')

    # Arrow from input element to its bucket
    y_src = input_top_y - i * (elem_h + elem_gap) + elem_h / 2
    y_dst = by + elem_h / 2
    ax.annotate('', xy=(bucket_x - 0.05, y_dst),
                xytext=(input_x + elem_w + 0.05, y_src),
                arrowprops=dict(arrowstyle='->', color='#d62728', lw=1.2,
                               connectionstyle='arc3,rad=0.0'))

# "Miss" labels on arrows
ax.text(2.9, 3.2, 'each write =\ncache miss!', ha='center', va='center',
        fontsize=9, color='#d62728', fontweight='bold', style='italic',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='#fff5f5',
                  edgecolor='#d62728', linewidth=0.6, alpha=0.9))

ax.set_xlim(0, 6.5)
ax.set_ylim(0.0, 6.5)
ax.axis('off')

# ============================================================
# RIGHT PANEL: WITH SWC (radix_swc)
# ============================================================
ax = axes[1]
ax.set_title('With SWC (radix_swc)', fontsize=12, fontweight='bold',
             color='#2ca02c', pad=10)

# Input array (left)
input_x = 0.5
for i in range(n_elems):
    y = input_top_y - i * (elem_h + elem_gap)
    rect = mpatches.FancyBboxPatch((input_x, y), elem_w, elem_h,
                                    boxstyle="round,pad=0.03",
                                    facecolor='#cce5ff', edgecolor='#1f77b4',
                                    linewidth=1.0)
    ax.add_patch(rect)
    ax.text(input_x + elem_w / 2, y + elem_h / 2, f'key[{i}]',
            ha='center', va='center', fontsize=8, color='#333')

ax.text(input_x + elem_w / 2, input_top_y + elem_h + 0.2, 'Input\n(sequential read)',
        ha='center', va='bottom', fontsize=9, fontweight='bold', color='#333')

# Buffers (middle) — 3 shown representing 256
buf_x = 2.8
buf_w = 1.6
buf_h = 0.7
buf_positions = [4.8, 3.2, 1.6]
buf_labels = ['Buffer[7]', 'Buffer[42]', 'Buffer[203]']
buf_fill = [4, 2, 5]  # how many slots filled

ax.text(buf_x + buf_w / 2, input_top_y + elem_h + 0.6,
        'Per-bucket buffers\n(16 slots each, fits in L1)',
        ha='center', va='bottom', fontsize=9, fontweight='bold', color='#2ca02c')

for i, (by, label, fill) in enumerate(zip(buf_positions, buf_labels, buf_fill)):
    # Buffer outline
    rect = mpatches.FancyBboxPatch((buf_x, by), buf_w, buf_h,
                                    boxstyle="round,pad=0.05",
                                    facecolor='#f0fff0', edgecolor='#2ca02c',
                                    linewidth=1.5)
    ax.add_patch(rect)

    # Fill slots
    slot_w = buf_w / 8
    for s in range(8):
        sx = buf_x + 0.05 + s * (slot_w - 0.01)
        fc = '#81c784' if s < fill else '#e8f5e9'
        slot_rect = mpatches.FancyBboxPatch((sx, by + 0.12), slot_w - 0.05, 0.4,
                                             boxstyle="square,pad=0",
                                             facecolor=fc, edgecolor='#aaa',
                                             linewidth=0.4)
        ax.add_patch(slot_rect)

    ax.text(buf_x + buf_w / 2, by - 0.1, label, ha='center', va='top',
            fontsize=8, color='#2ca02c', fontweight='bold')

# Arrows: input → buffers (writes go to local buffer)
for i in range(n_elems):
    y_src = input_top_y - i * (elem_h + elem_gap) + elem_h / 2
    # Point to nearest buffer
    target_buf = i % 3
    y_dst = buf_positions[target_buf] + buf_h / 2
    ax.annotate('', xy=(buf_x - 0.05, y_dst),
                xytext=(input_x + elem_w + 0.05, y_src),
                arrowprops=dict(arrowstyle='->', color='#888888', lw=0.7,
                               alpha=0.5, connectionstyle='arc3,rad=0.1'))

# Output buckets (right)
out_x = 5.8
out_w = 1.2

for i, (by, label) in enumerate(zip(buf_positions, ['Bucket 7', 'Bucket 42', 'Bucket 203'])):
    rect = mpatches.FancyBboxPatch((out_x, by), out_w, buf_h,
                                    boxstyle="round,pad=0.03",
                                    facecolor='#ffe0cc', edgecolor='#ff7f0e',
                                    linewidth=1.0)
    ax.add_patch(rect)
    ax.text(out_x + out_w / 2, by + buf_h / 2, label,
            ha='center', va='center', fontsize=8, color='#333')

    # Flush arrow: buffer → bucket (thick, showing burst)
    ax.annotate('', xy=(out_x - 0.05, by + buf_h / 2),
                xytext=(buf_x + buf_w + 0.05, by + buf_h / 2),
                arrowprops=dict(arrowstyle='->', color='#2ca02c', lw=2.5))

# "flush" label — positioned clearly between buffers and buckets, below top buffer
ax.text(out_x + out_w / 2, buf_positions[0] + buf_h + 0.55,
        'flush (burst write)', ha='center', va='bottom',
        fontsize=10, color='#2ca02c', fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.2', facecolor='white',
                  edgecolor='#2ca02c', linewidth=0.8))

# Explanation box
ax.text(3.8, 0.4,
        'Buffer full → sequential memcpy to bucket\n'
        '(1 burst vs 16 random writes → far fewer misses)',
        ha='center', va='top', fontsize=9, color='#2ca02c', style='italic',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='#f0fff0',
                  edgecolor='#2ca02c', linewidth=0.6))

ax.set_xlim(0, 7.5)
ax.set_ylim(-0.2, 7.2)
ax.axis('off')

# Main title
fig.suptitle('Software Write Combining: Buffering Scatter Writes',
             fontsize=14, fontweight='bold', y=0.98)

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig('results/software_write_combining.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/software_write_combining.png")
