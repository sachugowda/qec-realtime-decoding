import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style import plt, OK, OUT
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

def box(ax, x, y, w, h, title, sub=None, fc="#F2F2F2", ec="#333333", fs=7.6, bold=True, subfs=6.4):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.012", fc=fc, ec=ec, lw=0.8))
    if sub:
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")
        ax.text(x + w / 2, y + h * 0.3, sub, ha="center", va="center", fontsize=subfs, color="#333333")
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")

def arrow(ax, p, q, color="#333333", ls="-", lw=1.0, rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=10, color=color, lw=lw, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}"))

if __name__ == "__main__":
    # ---------------- Stack ----------------
    fig, ax = plt.subplots(figsize=(6.6, 3.3)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    layers = [("Application / algorithm", "target error $10^{-9}$–$10^{-12}$ per logical operation", "#E8F1FA"),
              ("Logical operations", "lattice surgery, transversal gates, magic-state injection; duration $\\approx d\\,\\tau$", "#E8F1FA"),
              ("Real-time decoder (classical)", "throughput $t_{\\rm dec}\\leq\\tau$;  reaction latency $L$ (Willow: 63 $\\mu$s at $d=5$)", "#FDEBD3"),
              ("Syndrome extraction", "QEC cycle $\\tau\\approx1.1\\,\\mu$s (superconducting) to ms (trapped ions)", "#E8F1FA"),
              ("Physical qubits and control", "gates 20–100 ns (superconducting) to $\\mu$s–ms (ions, atoms)", "#E8F1FA")]
    x0, w, h, gap = 0.03, 0.6, 0.135, 0.065
    ys = [0.855 - i * (h + gap) for i in range(5)]
    for (t, s, fc), y in zip(layers, ys):
        box(ax, x0, y, w, h, t, s, fc=fc, ec=("#B35900" if "decoder" in t else "#2B5A85"))
    for i in range(4):
        arrow(ax, (x0 + 0.12, ys[i + 1] + h), (x0 + 0.12, ys[i]), color="#555555")
    ax.text(x0 + 0.135, ys[3] + h + gap / 2, "syndrome stream", fontsize=6.3, va="center", color="#555555")
    arrow(ax, (x0 + w - 0.02, ys[2] + h), (x0 + w - 0.02, ys[1]), color="#B35900")
    ax.text(x0 + w - 0.03, ys[2] + h + gap / 2, "corrections / feed-forward", fontsize=6.3, va="center", ha="right", color="#B35900")
    box(ax, 0.69, ys[1], 0.28, h, "Magic-state factory", "distillation or cultivation of $T$ states", fc="#F4EAF6", ec="#7A3E8F")
    arrow(ax, (0.69, ys[1] + h / 2), (x0 + w, ys[1] + h / 2), color="#7A3E8F")
    box(ax, 0.69, ys[2], 0.28, h, "Backlog if $t_{\\rm dec}>\\tau$", "$k$-th feed-forward waits $\\propto(t_{\\rm dec}/\\tau)^k$", fc="#FFF4E5", ec="#B35900")
    arrow(ax, (0.69, ys[2] + h / 2), (x0 + w, ys[2] + h / 2), color="#B35900", ls="--")
    box(ax, 0.69, ys[3], 0.28, h, "Hardware for decoding", "CPU, FPGA, ASIC, GPU, cryo-CMOS", fc="#FDEBD3", ec="#B35900")
    arrow(ax, (0.69, ys[3] + h / 2), (x0 + 0.48, ys[2]), color="#B35900", ls="--", rad=-0.25)
    fig.savefig(OUT + "fig_stack.pdf"); plt.close(fig)

    # ---------------- Decoder taxonomy ----------------
    fig, ax = plt.subplots(figsize=(6.6, 2.9)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    box(ax, 0.33, 0.86, 0.34, 0.11, "Detector data $\\rightarrow$ correction", fc="#EDEDED", fs=8)
    cols = [("Graph matching", "surface, repetition", OK["sky"],
             [("MWPM", "sparse blossom; CPU, in loop", OK["green"]), ("Union-find", "windowed; FPGA / ASIC", OK["green"])]),
            ("Message passing", "qLDPC (BB codes)", OK["orange"],
             [("BP-OSD", "near-ML; offline; long tail", OK["red"]), ("Relay-BP", "FPGA prototype (preprint)", "#C9A400")]),
            ("Learned", "surface, colour, small qLDPC", OK["green"],
             [("Transformer", "above matching; offline", OK["red"]), ("Small MLP / CNN", "GPU; data-limited", "#C9A400")]),
            ("Search / tensor", "general codes", OK["purple"],
             [("Tesseract (A$^*$)", "near-ML; offline", OK["red"]), ("Tensor network", "near-optimal; offline", OK["red"])])]
    cw, gapx = 0.225, 0.025; x = 0.0125
    for title, codes, c, leaves in cols:
        box(ax, x, 0.6, cw, 0.15, title, codes, fc="#F4F4F4", ec="#444444", fs=7.2)
        arrow(ax, (0.5, 0.86), (x + cw / 2, 0.75), color="#777777", lw=0.7)
        for j, (lt, ls_, sc) in enumerate(leaves):
            y = 0.33 - j * 0.24
            box(ax, x + 0.01, y, cw - 0.02, 0.17, lt, ls_, fc=sc + "22", ec=sc, fs=7.0, subfs=6.1)
            if j == 0: arrow(ax, (x + cw / 2, 0.6), (x + cw / 2, y + 0.17), color="#777777", lw=0.7)
            else: arrow(ax, (x + cw / 2, 0.33), (x + cw / 2, y + 0.17), color="#777777", lw=0.7)
        x += cw + gapx
    for i, (c, t) in enumerate(((OK["green"], "real time demonstrated"), ("#C9A400", "prototype or partial"), (OK["red"], "offline"))):
        ax.add_patch(FancyBboxPatch((0.03 + i * 0.22, 0.0), 0.02, 0.03, boxstyle="square,pad=0", fc=c + "22", ec=c)); ax.text(0.057 + i * 0.22, 0.015, t, fontsize=6.4, va="center")
    fig.savefig(OUT + "fig_decoders.pdf"); plt.close(fig)
    print("ok")
