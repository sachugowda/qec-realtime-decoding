import os
import sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style import plt, OK, OUT
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results") + os.sep
rows = json.load(open(S + "bb_gross_144_12_12.json")) + json.load(open(S + "bb_twogross_288_12_18.json"))
fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 3.1), gridspec_kw=dict(width_ratios=[1.15, 1]))
floor = 2e-6
style = {"BP": ("o", "--"), "BP-OSD0": ("s", ":"), "BP-OSD-CS10": ("D", "-")}
label = {"BP": "BP", "BP-OSD0": "BP-OSD-0", "BP-OSD-CS10": "BP-OSD-CS10"}
for code, col, nm in (("gross_144_12_12", OK["blue"], "gross"), ("twogross_288_12_18", OK["red"], "two-gross")):
    for dec, (mk, ls) in style.items():
        r = sorted([x for x in rows if x["code"] == code and x["decoder"] == dec], key=lambda x: x["p"])
        p = np.array([x["p"] for x in r]) * 100; y = np.array([x["p_logical"] for x in r])
        nz = y > 0
        a.plot(p[nz], y[nz], marker=mk, ls=ls, color=col, ms=3.8, label=f"{nm}, {label[dec]}")
        if (~nz).any():
            a.plot(p[~nz], np.full((~nz).sum(), floor), marker=mk, ls="none", mfc="none", color=col, ms=4.5)
a.axhline(floor * 1.6, color=OK["grey"], lw=0.5, ls="-", alpha=0.5)
a.text(1.0, floor * 2.0, "zero failures in $3\\times10^4$ trials", fontsize=6.3, color=OK["grey"])
a.set_yscale("log"); a.set_ylim(1e-6, 3e-2); a.set_xlabel("physical error rate $p$ (%)"); a.set_ylabel("logical error per logical qubit")
a.set_title("(a) accuracy (code-capacity $Z$ noise)", loc="left")
h, l = a.get_legend_handles_labels()
t = json.load(open(S + "tail_latency.json"))
qs = [("p50", "median"), ("p99", "99th"), ("p999", "99.9th"), ("max", "max")]
w = 0.18
for j, p in enumerate((0.01, 0.02)):
    for i, (dec, col) in enumerate((("BP", OK["sky"]), ("BP-OSD-CS10", OK["blue"]))):
        vals = [t[f"{p}_{dec}"][q] for q, _ in qs]
        x = np.arange(4) + (j * 2 + i - 1.5) * w
        b.bar(x, vals, width=w, color=col, alpha=(1.0 if j == 0 else 0.55), edgecolor="k", lw=0.3,
              hatch=(None if j == 0 else "///"), label=f"{dec}, $p={int(p*100)}\\%$")
b.set_yscale("log"); b.set_xticks(range(4)); b.set_xticklabels([l for _, l in qs]); b.set_ylabel(r"decode latency ($\mu$s)")
b.set_xlabel("percentile"); b.set_title("(b) latency distribution, gross code", loc="left"); b.legend(frameon=False, fontsize=6.2, loc="upper left")
b.set_ylim(5, 2e4)
fig.tight_layout(w_pad=1.5, rect=(0, 0.13, 1, 1)); fig.legend(h, l, frameon=False, fontsize=6.4, ncol=3, loc="lower left", bbox_to_anchor=(0.06, 0.0)); fig.savefig(OUT + "fig_qldpc_decoders.pdf"); plt.close(fig)

# ---------- SOTA map ----------
pts = [("Sycamore surface, $d=5$ (2023)", 49, 2.914e-2, OK["blue"], "o", True),
       ("Willow surface, $d=7$ (2024)", 97, 1.43e-3, OK["blue"], "o", True),
       ("Ocelot repetition-cat, $d=5$ (2025)", 9, 1.65e-2, OK["orange"], "s", True),
       ("BB code, $d=4$ (2025)", 8, 8.91e-2, OK["green"], "^", True),
       ("gross code, simulated at $p=0.1\\%$", 24, 1e-7, OK["purple"], "D", False)]
fig, ax = plt.subplots(figsize=(4.6, 3.0))
for lab, q, e, c, m, filled in pts:
    ax.plot(q, e, m, color=c, ms=7, mfc=(c if filled else "white"), mew=1.3)
    off = {"Sycamore": (1.15, 1.0, "left"), "Willow": (1.15, 1.0, "left"), "Ocelot": (0.86, 0.45, "left"),
           "BB code": (0.86, 1.0, "right"), "gross": (1.15, 1.0, "left")}
    k = next(k for k in off if k in lab); fx, fy, ha = off[k]
    if k == "Ocelot": ax.text(q * 1.0, e * 0.42, lab, fontsize=6.6, va="center", ha="center")
    else: ax.text(q * fx, e * fy, lab, fontsize=6.6, va="center", ha=ha)
ax.fill_between([1, 30], 1e-9, 1e-5, color=OK["green"], alpha=0.07, lw=0)
ax.text(1.5, 3e-9, "target: low overhead\nand low error", fontsize=6.6, color=OK["green"])
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(1, 1000); ax.set_ylim(1e-9, 0.3)
ax.set_xlabel("physical qubits per logical qubit"); ax.set_ylabel("logical error per cycle (per logical qubit)")
fig.savefig(OUT + "fig_sota_map.pdf"); plt.close(fig)
print("ok")
