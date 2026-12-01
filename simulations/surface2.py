import os, sys
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
os.makedirs(RESULTS, exist_ok=True)
import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qeclib import memory_circuit, collect
out = []
for p in (0.007, 0.009, 0.010, 0.011, 0.013):
    for d in (3, 5, 7, 9):
        sh, er = collect(memory_circuit(d, p), 100_000, 3000)
        pl = er / sh; out.append(dict(d=d, p=p, shots=sh, errors=er, p_round=1 - (1 - pl) ** (1 / d)))
        print(out[-1], flush=True)
json.dump(out, open(os.path.join(RESULTS, "surface_threshold.json"), "w"), indent=1)
