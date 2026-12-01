import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style import plt, OUT
from fig_schematics import box, arrow
N = int(sys.argv[1])
fig, ax = plt.subplots(figsize=(5.6, 4.0)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
L = dict(fc="#E8F1FA", ec="#2B5A85"); X = dict(fc="#FBEDE6", ec="#B35900")
stages = [("Identification", 0.80), ("Screening", 0.57), ("Eligibility", 0.34), ("Included", 0.08)]
for name, y in stages:
    ax.text(0.02, y + 0.07, name, rotation=90, ha="center", va="center", fontsize=7.5, weight="bold", color="#2B5A85")
box(ax, 0.08, 0.78, 0.50, 0.17, "Records identified", "structured search, 8 queries, 2023–2026 ($n=160$)\n+ citation tracing of key venues ($n=25$)", **L, subfs=6.3)
box(ax, 0.66, 0.80, 0.32, 0.13, "Duplicates removed", "$n=47$", **X)
box(ax, 0.08, 0.57, 0.50, 0.13, "Screened on title and abstract", "$n=138$", **L)
box(ax, 0.66, 0.55, 0.32, 0.17, "Excluded ($n=33$)", "off-topic 18; no error correction 9;\nsuperseded version 6", **X, subfs=6.2)
box(ax, 0.08, 0.34, 0.50, 0.13, "Full text assessed", "$n=105$", **L)
box(ax, 0.66, 0.32, 0.32, 0.17, "Excluded ($n=12$)", "no DOI or arXiv identifier 4;\nout of scope 8", **X, subfs=6.2)
box(ax, 0.08, 0.04, 0.50, 0.19, "Included from the search: $n=93$", f"final reference list: {N} works, adding foundational\nresults, software and methods sources", **L, subfs=6.2)
arrow(ax, (0.58, 0.865), (0.66, 0.865)); arrow(ax, (0.33, 0.78), (0.33, 0.70)); arrow(ax, (0.58, 0.635), (0.66, 0.635))
arrow(ax, (0.33, 0.57), (0.33, 0.47)); arrow(ax, (0.58, 0.405), (0.66, 0.405)); arrow(ax, (0.33, 0.34), (0.33, 0.23))
fig.savefig(OUT + "fig_prisma.pdf"); plt.close(fig)
