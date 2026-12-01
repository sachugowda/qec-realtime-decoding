import os, sys
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
os.makedirs(RESULTS, exist_ok=True)
import sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qeclib import memory_circuit, collect
out = {}
for p, maxs in ((0.005, 2_000_000), (0.003, 10_000_000), (0.002, 20_000_000), (0.001, 40_000_000)):
    pts = {}
    for d in (3, 5, 7):
        sh, er = collect(memory_circuit(d, p), maxs, 600, batch=50000)
        pl = er / sh; pts[d] = (1 - (1 - pl) ** (1 / d), er, sh)
    ds = [d for d in sorted(pts) if pts[d][1] >= 20]
    lam = float(np.exp(-2 * np.polyfit(ds, np.log([pts[d][0] for d in ds]), 1)[0]))
    out[str(p)] = dict(Lambda=lam, points=pts); print(p, round(lam, 3), pts, flush=True)
json.dump(out, open(os.path.join(RESULTS, "lambda_check.json"), "w"), indent=1)
