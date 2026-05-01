import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, ax = plt.subplots(figsize=(10, 7))

# --- Trie nodes ---
def draw_trie_node(ax, x, y, label, color='#1f77b4'):
    circle = plt.Circle((x, y), 0.35, facecolor=color,
                         edgecolor='white', linewidth=2, zorder=3)
    ax.add_patch(circle)
    ax.text(x, y, label, ha='center', va='center', fontsize=9,
            fontweight='bold', color='white', zorder=4)

def draw_bucket(ax, x, y, n_items, label, full=False):
    w = 1.2
    h = 0.8
    fc = '#ffe0cc' if not full else '#ffcccc'
    ec = '#ff7f0e' if not full else '#d62728'
    rect = mpatches.FancyBboxPatch((x - w/2, y - h/2), w, h,
                                    boxstyle="round,pad=0.08",
                                    facecolor=fc, edgecolor=ec,
                                    linewidth=1.5)
    ax.add_patch(rect)
    # Show items inside
    item_str = '|' * min(n_items, 8) + ('...' if n_items > 8 else '')
    ax.text(x, y + 0.05, item_str, ha='center', va='center', fontsize=8,
            color='#333', fontfamily='monospace')
    ax.text(x, y - 0.28, label, ha='center', va='center', fontsize=7,
            color='#666')

# Root
draw_trie_node(ax, 5.0, 6.0, 'root')

# Level 1 children
l1_nodes = [('a', 2.0), ('b', 5.0), ('s', 8.0)]
for label, x in l1_nodes:
    draw_trie_node(ax, x, 4.5, f"'{label}'")
    ax.plot([5.0, x], [6.0 - 0.35, 4.5 + 0.35], '-', color='#aaa', lw=1.2)

# Level 2 under 'a'
l2_a = [('n', 1.0), ('p', 3.0)]
for label, x in l2_a:
    draw_trie_node(ax, x, 3.0, f"'{label}'", color='#2ca02c')
    ax.plot([2.0, x], [4.5 - 0.35, 3.0 + 0.35], '-', color='#aaa', lw=1.2)

# Buckets (leaves)
draw_bucket(ax, 1.0, 1.5, 4, '"ant","and","any","an"')
ax.plot([1.0, 1.0], [3.0 - 0.35, 1.5 + 0.4], '--', color='#ff7f0e', lw=1.2)

draw_bucket(ax, 3.0, 1.5, 3, '"app","ape","apt"')
ax.plot([3.0, 3.0], [3.0 - 0.35, 1.5 + 0.4], '--', color='#ff7f0e', lw=1.2)

draw_bucket(ax, 5.0, 3.0, 6, '"bar","bat","be","bit","box","by"')
ax.plot([5.0, 5.0], [4.5 - 0.35, 3.0 + 0.4], '--', color='#ff7f0e', lw=1.2)

# Full bucket about to burst
draw_bucket(ax, 8.0, 3.0, 10, '"sat","saw","sea","set","six","so","sum","sun"...', full=True)
ax.plot([8.0, 8.0], [4.5 - 0.35, 3.0 + 0.4], '--', color='#d62728', lw=1.2)

# Burst annotation
ax.annotate('BURST!\n(threshold exceeded →\nsplit into children)',
            xy=(8.0, 2.55), xytext=(9.5, 1.5),
            ha='center', va='center', fontsize=9, color='#d62728',
            fontweight='bold',
            arrowprops=dict(arrowstyle='->', color='#d62728', lw=1.5),
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#fff5f5',
                      edgecolor='#d62728', linewidth=0.8))

# Cache insight box
ax.text(5.0, -0.3,
        'Cache benefit: each bucket fits in L1/L2 → sorted locally with no misses\n'
        'Trie path stores shared prefix → no redundant character comparisons',
        ha='center', va='top', fontsize=9.5, color='#1f77b4', style='italic',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#f0f7ff',
                  edgecolor='#1f77b4', linewidth=0.8))

ax.set_title('Burstsort: Dynamic Trie with Cache-Sized Buckets',
             fontsize=13, fontweight='bold', pad=12)

ax.set_xlim(-0.5, 11)
ax.set_ylim(-1.0, 7.0)
ax.set_aspect('equal')
ax.axis('off')

plt.tight_layout()
plt.savefig('results/burstsort_trie.png', dpi=300, bbox_inches='tight',
            facecolor='white')
plt.show()
print("Saved: results/burstsort_trie.png")
