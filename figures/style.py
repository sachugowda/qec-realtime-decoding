import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OK = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "red": "#D55E00",
      "purple": "#CC79A7", "sky": "#56B4E9", "grey": "#666666", "yellow": "#F0E442"}
plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8.5, "legend.fontsize": 7,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "axes.linewidth": 0.7, "lines.linewidth": 1.2,
    "lines.markersize": 4.5, "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "pdf.fonttype": 42,
    "axes.spines.top": False, "axes.spines.right": False, "mathtext.fontset": "dejavusans"})
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output") + os.sep
os.makedirs(OUT, exist_ok=True)
