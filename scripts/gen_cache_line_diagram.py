import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

fig, ax = plt.subplots(figsize=(9, 4))

# --- Parameters ---
n_bytes = 32  # visual slots to show (representing a region of memory)
cell_w = 0.25
cell_h = 0.5
start_x = 0.5
y_mem = 2.0    # memory row y
y_cache = 0.3  # cache line y

# --- Draw memory address space (top row) ---
ax.text(start_x + n_bytes * cell_w / 2, y_mem + cell_h + 0.3,
        'Memory (address space)', ha='center', va='bottom',
        fontsize=11, fontweight='bold', color='#333333')

# Cache line boundary: bytes 8..23 (16 cells = 128B conceptually)
line_start = 8
line_end = 24  # exclusive
accessed_byte = 14  # the single byte accessed

for i in range(n_bytes):
    x = start_x + i * cell_w
    if line_start <= i < line_end:
        fc = '#cce5ff'  # highlight the cache line region
    else:
        fc = '#f0f0f0'
    rect = mpatches.FancyBboxPatch((x, y_mem), cell_w, cell_h,
                                    boxstyle="square,pad=0",
                                    facecolor=fc, edgecolor='#999999',
                                    linewidth=0.5)
    ax.add_patch(rect)

# Highlight accessed byte in red
x_acc = start_x + accessed_byte * cell_w
rect_acc = mpatches.FancyBboxPatch((x_acc, y_mem), cell_w, cell_h,
                                    boxstyle="square,pad=0",
                                    facecolor='#d62728', edgecolor='#333333',
                                    linewidth=1.2)
ax.add_patch(rect_acc)

# Label the accessed byte
ax.annotate('1 byte\naccessed', xy=(x_acc + cell_w / 2, y_mem + cell_h),
            xytext=(x_acc + cell_w / 2, y_mem + cell_h + 0.65),
            ha='center', va='bottom', fontsize=9, color='#d62728',
            fontweight='bold',
            arrowprops=dict(arrowstyle='->', color='#d62728', lw=1.5))

# Bracket over the cache line region in memory
brace_y = y_mem - 0.15
brace_x1 = start_x + line_start * cell_w
brace_x2 = start_x + line_end * cell_w
ax.annotate('', xy=(brace_x1, brace_y), xytext=(brace_x2, brace_y),
            arrowprops=dict(arrowstyle='|-|', color='#1f77b4', lw=1.5))
ax.text((brace_x1 + brace_x2) / 2, brace_y - 0.15,
        '128 bytes (1 cache line)', ha='center', va='top',
        fontsize=9, color='#1f77b4', fontweight='bold')

# --- Draw cache line (bottom row) ---
ax.text(start_x + n_bytes * cell_w / 2, y_cache - 0.35,
        'Cache (L1)', ha='center', va='top',
        fontsize=11, fontweight='bold', color='#333333')

cache_line_cells = line_end - line_start
cache_start_x = start_x + (n_bytes - cache_line_cells) * cell_w / 2

for i in range(cache_line_cells):
    x = cache_start_x + i * cell_w
    if i == (accessed_byte - line_start):
        fc = '#d62728'
    else:
        fc = '#1f77b4'
    rect = mpatches.FancyBboxPatch((x, y_cache), cell_w, cell_h,
                                    boxstyle="square,pad=0",
                                    facecolor=fc, edgecolor='white',
                                    linewidth=0.8, alpha=0.85)
    ax.add_patch(rect)

# Arrow from memory to cache (entire line transferred)
arrow_x = start_x + (line_start + line_end) / 2 * cell_w
ax.annotate('', xy=(arrow_x, y_cache + cell_h + 0.02),
            xytext=(arrow_x, y_mem - 0.28),
            arrowprops=dict(arrowstyle='->', color='#333333', lw=2.0,
                           connectionstyle='arc3,rad=0'))
ax.text(arrow_x + 0.6, (y_cache + cell_h + y_mem - 0.28) / 2,
        'Entire line\nloaded into cache', ha='left', va='center',
        fontsize=9, color='#333333', style='italic')

# Address labels
ax.text(start_x - 0.1, y_mem + cell_h / 2, '...', ha='right', va='center',
        fontsize=12, color='#999999')
ax.text(start_x + n_bytes * cell_w + 0.1, y_mem + cell_h / 2, '...',
        ha='left', va='center', fontsize=12, color='#999999')

# Legend
legend_elements = [
    mpatches.Patch(facecolor='#d62728', edgecolor='#333333', label='Byte accessed by program'),
    mpatches.Patch(facecolor='#1f77b4', edgecolor='white', alpha=0.85, label='Additional bytes fetched (spatial prefetch)'),
    mpatches.Patch(facecolor='#f0f0f0', edgecolor='#999999', label='Not loaded'),
]
ax.legend(handles=legend_elements, loc='lower right', fontsize=8,
          framealpha=0.9, edgecolor='#cccccc')

# Cleanup
ax.set_xlim(-0.5, start_x + n_bytes * cell_w + 1.5)
ax.set_ylim(-0.3, y_mem + cell_h + 1.6)
ax.set_aspect('equal')
ax.axis('off')
ax.set_title('Cache Line: The Unit of Transfer', fontsize=13, fontweight='bold', pad=10)

plt.tight_layout()
plt.savefig('results/cache_line_diagram.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/cache_line_diagram.png")
