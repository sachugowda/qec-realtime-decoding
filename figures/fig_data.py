import os
import sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style import plt, OK, OUT
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results") + os.sep

def fit_lambda(pts):
    ds = np.array(sorted(int(k) for k in pts)); e = np.array([pts[str(d)][0] if str(d) in pts else pts[d][0] for d in ds])
    n = np.array([pts[str(d)][1] if str(d) in pts else pts[d][1] for d in ds], float)
    y = np.log(e); w = n  # var(ln e) ~ 1/n
    A = np.vstack([ds, np.ones_like(ds)]).T; W = np.diag(w)
    cov = np.linalg.inv(A.T @ W @ A); b = cov @ A.T @ W @ y
    lam = np.exp(-2 * b[0]); sig = 2 * np.sqrt(cov[0, 0]) * lam
    return lam, sig

# ---------- Fig: threshold + collapse ----------
thr = json.load(open(S + "surface_threshold.json"))
lamc = json.load(open(S + "lambda_check.json"))
fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.55))
marks = {3: "o", 5: "s", 7: "^", 9: "D"}; cols = {3: OK["sky"], 5: OK["blue"], 7: OK["green"], 9: OK["red"]}
for d in (3, 5, 7, 9):
    r = sorted([x for x in thr if x["d"] == d], key=lambda x: x["p"])
    p = np.array([x["p"] for x in r]) * 100; e = np.array([x["p_round"] for x in r])
    err = e / np.sqrt([x["errors"] for x in r])
    a.errorbar(p, e, yerr=err, marker=marks[d], color=cols[d], ms=3.8, capsize=0, label=f"$d={d}$")
a.axvspan(1.1, 1.3, color=OK["grey"], alpha=0.12, lw=0)
a.text(1.2, 0.0037, "crossing\n1.1–1.3%", ha="center", fontsize=6.8, color=OK["grey"])
a.set_yscale("log"); a.set_xlabel("physical error rate $p$ (%)"); a.set_ylabel(r"logical error per round $\varepsilon_d$")
a.set_title("(a) threshold crossing", loc="left"); a.legend(frameon=False, loc="lower right", ncol=2, bbox_to_anchor=(0.66, 0.0))
student = [(0.005, 1.85), (0.003, 3.29), (0.002, 5.17), (0.001, 10.38)]
x = np.array([1 / p for p, _ in student]); b.plot(x, [l for _, l in student], "o", color=OK["blue"], label="scans to $d=21$")
xs, ys, es = [], [], []
for k, v in lamc.items():
    lam, sig = fit_lambda(v["points"]); xs.append(1 / float(k)); ys.append(lam); es.append(sig)
b.errorbar(xs, ys, yerr=es, fmt="s", mfc="none", color=OK["red"], ms=5, capsize=2, label="scans over $d=3$–7")
xx = np.linspace(150, 1100, 50); b.plot(xx, 0.01 * xx, color=OK["grey"], lw=1, zorder=0, label=r"$\Lambda=p_{\rm th,eff}/p$, $p_{\rm th,eff}=1\%$")
b.plot([1 / (0.01 / 2.14)], [2.14], "*", color="k", ms=8, zorder=5); b.annotate("Willow ($\\Lambda=2.14$)", (214, 2.14), (330, 1.4), fontsize=6.8, arrowprops=dict(arrowstyle="-", lw=0.6))
b.set_xlabel("$1/p$"); b.set_ylabel(r"suppression factor $\Lambda$"); b.set_title("(b) $\\Lambda$ scales as $1/p$", loc="left")
b.set_xlim(0, 1150); b.set_ylim(0, 11.5); b.legend(frameon=False, loc="upper left")
fig.tight_layout(w_pad=2.0); fig.savefig(OUT + "fig_threshold_collapse.pdf"); plt.close(fig)
print("collapse my lambdas:", list(zip(xs, ys, es)))

# ---------- Fig: noise budget ----------
nb = json.load(open(S + "noise_budget.json"))
base = nb["base"]["Lambda"]; bs = fit_lambda(nb["base"]["points"])[1]
chans = [("reset", "reset flip"), ("measure", "measurement flip"), ("data_idle", "data idle (per round)"), ("two_qubit", "two-qubit gate")]
fig, ax = plt.subplots(figsize=(4.6, 2.1))
for i, (k, lab) in enumerate(chans):
    for f, c, off in (("x0.5", OK["green"], 0.17), ("x1.5", OK["red"], -0.17)):
        v = nb[f"{k}_{f}"]; lam, sig = fit_lambda(v["points"])
        ax.barh(i + off, lam - base, left=base, height=0.32, color=c, alpha=0.85,
                label=("noise $\\times0.5$" if f == "x0.5" else "noise $\\times1.5$") if i == 3 else None)
        ax.errorbar(lam, i + off, xerr=sig, color="k", lw=0.7, capsize=1.5)
        ax.text(lam + (0.2 if lam >= base else -0.2), i + off, f"{lam:.2f}", va="center", ha="left" if lam >= base else "right", fontsize=6.5)
ax.axvline(base, color="k", ls="--", lw=0.8); ax.text(base, 3.62, f"base $\\Lambda={base:.2f}$ ($p=0.3\\%$)", ha="center", fontsize=6.8)
ax.set_yticks(range(4)); ax.set_yticklabels([l for _, l in chans]); ax.set_xlabel(r"suppression factor $\Lambda$ (fit over $d=3$–7)")
ax.set_xlim(2.0, 6.6); ax.set_ylim(-0.5, 3.8); ax.legend(frameon=False, loc="lower right")
fig.savefig(OUT + "fig_noise_budget.pdf"); plt.close(fig)
for k in nb: print(k, round(nb[k]["Lambda"], 3), round(fit_lambda(nb[k]["points"])[1], 3))
