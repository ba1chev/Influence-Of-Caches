import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter

# --- Data ---
# CPU single-core performance relative to 1980 (approx improvement factor)
# Based on clock frequency × IPC gains over time
cpu_years = np.array([1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020])
cpu_perf = np.array([1, 2, 10, 100, 1000, 3000, 5000, 8000, 12000])

# DRAM latency improvement factor relative to 1980
# DRAM latency went from ~200 ns (1980) to ~50 ns (2020) — only ~4× improvement
dram_years = np.array([1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020])
dram_perf = np.array([1, 1.2, 1.5, 2.0, 2.5, 3.0, 3.3, 3.7, 4.0])

# --- Plot ---
fig, ax = plt.subplots(figsize=(8, 5))

ax.semilogy(cpu_years, cpu_perf, 'o-', color='#1f77b4', linewidth=2.0,
            markersize=6, markerfacecolor='#1f77b4', markeredgecolor='white',
            markeredgewidth=0.8, label='CPU performance', zorder=3)

ax.semilogy(dram_years, dram_perf, 's-', color='#d62728', linewidth=2.0,
            markersize=6, markerfacecolor='#d62728', markeredgecolor='white',
            markeredgewidth=0.8, label='DRAM latency improvement', zorder=3)

# Annotate the gap
ax.annotate('', xy=(2017, 10000), xytext=(2017, 3.8),
            arrowprops=dict(arrowstyle='<->', color='#333333', lw=1.5))
ax.text(2017.8, 120, 'Performance\ngap\n(~3000×)', fontsize=9,
        ha='left', va='center', color='#333333', style='italic')

# Styling — academic look
ax.set_xlabel('Year', fontsize=11, labelpad=8)
ax.set_ylabel('Performance improvement\n(relative to 1980)', fontsize=11, labelpad=8)
ax.set_title('The Memory Wall: CPU vs DRAM Performance Gap',
             fontsize=13, fontweight='bold', pad=12)

ax.set_xlim(1978, 2022)
ax.set_ylim(0.8, 20000)
ax.set_xticks(np.arange(1980, 2025, 5))
ax.yaxis.set_major_formatter(ScalarFormatter())
ax.yaxis.get_major_formatter().set_scientific(False)

ax.legend(loc='upper left', fontsize=10, framealpha=0.9, edgecolor='#cccccc')
ax.grid(True, which='major', linestyle='-', linewidth=0.4, alpha=0.5)
ax.grid(True, which='minor', linestyle=':', linewidth=0.3, alpha=0.3)

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(0.6)
ax.spines['bottom'].set_linewidth(0.6)
ax.tick_params(axis='both', which='major', labelsize=9, width=0.6)

fig.text(0.99, 0.01,
         'Data: Hennessy & Patterson, Computer Architecture (6th ed.)',
         ha='right', va='bottom', fontsize=7, color='#888888', style='italic')

plt.tight_layout()
plt.savefig('results/memory_wall.pdf', dpi=300, bbox_inches='tight')
plt.savefig('results/memory_wall.png', dpi=300, bbox_inches='tight')
plt.show()
print("Saved: results/memory_wall.pdf, results/memory_wall.png")
