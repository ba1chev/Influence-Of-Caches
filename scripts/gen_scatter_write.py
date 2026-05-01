import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, ax = plt.subplots(figsize=(9, 5.5))

# Input stream (left)
input_x = 1.0
input_y_start = 4.5
input_h = 0.3
n_input = 8

ax.text(input_x + 0.3, input_y_start + 0.5, 'Input array\n(sequential read)',
        ha='center', va='bottom', fontsize=10, fontweight='bold', color='#333333')

for i in range(n_input):
    y = input_y_start - i * (input_h + 0.05)
    rect = mpatches.FancyBboxPatch((input_x, y), 0.6, input_h,
                                    boxstyle="square,pad=0",
                                    facecolor='#cce5ff', edgecolor='#1f77b4',
                                    linewidth=0.8)
    ax.add_patch(rect)

# Arrow down showing sequential read
ax.annotate('', xy=(input_x + 0.3, input_y_start - n_input * (input_h + 0.05) + 0.1),
            xytext=(input_x + 0.3, input_y_start + 0.05),
            arrowprops=dict(arrowstyle='->', color='#1f77b4', lw=1.5))

# Buckets (right) — show ~12 of 256
bucket_x = 6.5
n_buckets_shown = 12
bucket_y_start = 5.0
bucket_gap = 0.38

ax.text(bucket_x + 0.4, bucket_y_start + 0.4, 'Output buckets (256 total)\n(scattered writes)',
        ha='center', va='bottom', fontsize=10, fontweight='bold', color='#333333')

bucket_positions = []
for i in range(n_buckets_shown):
    y = bucket_y_start - i * bucket_gap
    if i == 6:
        ax.text(bucket_x + 0.4, y + 0.1, '. . .', ha='center', va='center',
                fontsize=10, color='#999999')
        bucket_positions.append(None)
        continue
    fc = '#ffe0cc'
    rect = mpatches.FancyBboxPatch((bucket_x, y), 0.8, input_h,
                                    boxstyle="square,pad=0",
                                    facecolor=fc, edgecolor='#d62728',
                                    linewidth=0.8)
    ax.add_patch(rect)
    label = f"Bucket {i}" if i < 6 else f"Bucket {250 + i - 7}"
    ax.text(bucket_x + 0.85, y + input_h / 2, f"  {label}", ha='left', va='center',
            fontsize=7, color='#666666')
    bucket_positions.append(y + input_h / 2)

# Scatter arrows from input to random buckets
arrow_targets = [0, 4, 1, 10, 2, 8, 11, 3]
for i, t in enumerate(arrow_targets):
    y_src = input_y_start - i * (input_h + 0.05) + input_h / 2
    if bucket_positions[t] is None:
        continue
    y_dst = bucket_positions[t]
    ax.annotate('', xy=(bucket_x - 0.05, y_dst),
                xytext=(input_x + 0.65, y_src),
                arrowprops=dict(arrowstyle='->', color='#d62728', lw=0.8,
                               alpha=0.6, connectionstyle='arc3,rad=0.1'))

# Problem annotation
ax.text(3.8, 0.8,
        '• Each write goes to a different memory region\n'
        '• 256 active cache lines needed simultaneously\n'
        '• L1 (128 KiB / 128B lines = 1024 lines) cannot hold all\n'
        '• Result: ~1 cache miss per element written',
        ha='center', va='top', fontsize=9, color='#d62728',
        fontfamily='monospace',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#fff5f5', edgecolor='#d62728',
                  linewidth=0.8))

ax.set_title('Radix Sort: The Scatter Write Problem', fontsize=13,
             fontweight='bold', pad=12)

ax.set_xlim(0, 9)
ax.set_ylim(0.3, 6.0)
ax.axis('off')

plt.tight_layout()
plt.savefig('results/scatter_write_problem.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/scatter_write_problem.png")
