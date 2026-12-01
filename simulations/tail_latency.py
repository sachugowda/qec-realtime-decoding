"""Per-decode latency distribution for BP vs BP-OSD on the gross code (code-capacity Z noise), one core."""
import os, sys
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
os.makedirs(RESULTS, exist_ok=True)

import sys, time, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bb_bposd_lib import bb_code
from ldpc import BpDecoder, BpOsdDecoder
HX, HZ = bb_code(12, 6, [(3, 0), (0, 1), (0, 2)], [(0, 3), (1, 0), (2, 0)])
n = HX.shape[1]; rng = np.random.default_rng(7); out = {}
for p in (0.01, 0.02, 0.03):
    decs = {"BP": BpDecoder(HX, error_rate=p, max_iter=n, bp_method="minimum_sum", ms_scaling_factor=0.625),
            "BP-OSD-CS10": BpOsdDecoder(HX, error_rate=p, max_iter=n, bp_method="minimum_sum", ms_scaling_factor=0.625, osd_method="osd_cs", osd_order=10)}
    E = (rng.random((50000, n)) < p).astype(np.uint8); S = (E @ HX.T) % 2
    for name, dec in decs.items():
        t = np.empty(len(S))
        for i, s in enumerate(S):
            t0 = time.perf_counter_ns(); dec.decode(s); t[i] = (time.perf_counter_ns() - t0) / 1e3
        q = {k: float(np.percentile(t, v)) for k, v in (("p50", 50), ("p99", 99), ("p999", 99.9), ("max", 100))}
        q["mean"] = float(t.mean()); out[f"{p}_{name}"] = q; print(p, name, {k: round(v, 1) for k, v in q.items()}, flush=True)
json.dump(out, open(os.path.join(RESULTS, "tail_latency.json"), "w"), indent=1)
