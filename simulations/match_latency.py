"""PyMatching latency: single-shot decode (latency) and batch decode (throughput), p=0.3%, rounds=d, one core."""
import os, sys
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
os.makedirs(RESULTS, exist_ok=True)

import stim, pymatching, time, json, numpy as np
p = 0.003; out = []
for d in (3, 5, 7, 9, 11, 15, 19, 23):
    c = stim.Circuit.generated("surface_code:rotated_memory_z", distance=d, rounds=d,
        after_clifford_depolarization=p, before_round_data_depolarization=p,
        before_measure_flip_probability=p, after_reset_flip_probability=p)
    m = pymatching.Matching.from_detector_error_model(c.detector_error_model(decompose_errors=True))
    n = 20000 if d <= 11 else 4000
    det, _ = c.compile_detector_sampler(seed=1).sample(n, separate_observables=True)
    t0 = time.perf_counter(); m.decode_batch(det); tb = (time.perf_counter() - t0) / n
    t0 = time.perf_counter()
    for i in range(min(n, 4000)): m.decode(det[i])
    ts = (time.perf_counter() - t0) / min(n, 4000)
    out.append(dict(d=d, batch_us_per_shot=tb*1e6, batch_us_per_round=tb*1e6/d,
                    single_us_per_shot=ts*1e6, single_us_per_round=ts*1e6/d))
    print(out[-1], flush=True)
json.dump(out, open(os.path.join(RESULTS, "match_latency.json"), "w"), indent=1)
