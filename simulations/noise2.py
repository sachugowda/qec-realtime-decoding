import os, sys
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
os.makedirs(RESULTS, exist_ok=True)
import sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qeclib import memory_circuit, collect
cfgs = {"base": None, "two_qubit_x0.5": {"after_clifford_depolarization": .5},
        "data_idle_x0.5": {"before_round_data_depolarization": .5},
        "measure_x0.5": {"before_measure_flip_probability": .5},
        "reset_x0.5": {"after_reset_flip_probability": .5},
        "two_qubit_x1.5": {"after_clifford_depolarization": 1.5}, "data_idle_x1.5": {"before_round_data_depolarization": 1.5},
        "measure_x1.5": {"before_measure_flip_probability": 1.5}, "reset_x1.5": {"after_reset_flip_probability": 1.5}}
out = {}
for name, sc in cfgs.items():
    pts = {}
    for d in (3, 5, 7):
        sh, er = collect(memory_circuit(d, 0.003, sc), 10_000_000, 800)
        pl = er / sh; pts[d] = (1 - (1 - pl) ** (1 / d), er, sh)
    ds = sorted(pts); lam = float(np.exp(-2 * np.polyfit(ds, np.log([pts[d][0] for d in ds]), 1)[0]))
    out[name] = dict(Lambda=lam, points=pts); print(name, round(lam, 3), pts, flush=True)
json.dump(out, open(os.path.join(RESULTS, "noise_budget.json"), "w"), indent=1)
