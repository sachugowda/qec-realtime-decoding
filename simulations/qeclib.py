import stim, pymatching, numpy as np
def memory_circuit(d, p, scale=None):
    kw = dict(after_clifford_depolarization=p, before_round_data_depolarization=p,
              before_measure_flip_probability=p, after_reset_flip_probability=p)
    if scale:
        for k, v in scale.items(): kw[k] = kw[k] * v
    return stim.Circuit.generated("surface_code:rotated_memory_z", distance=d, rounds=d, **kw)
def collect(c, max_shots, max_errors, batch=20000, seed=0):
    m = pymatching.Matching.from_detector_error_model(c.detector_error_model(decompose_errors=True))
    s = c.compile_detector_sampler(seed=seed); shots = errs = 0
    while shots < max_shots and errs < max_errors:
        det, obs = s.sample(batch, separate_observables=True)
        pred = m.decode_batch(det)
        errs += int(np.any(pred != obs, axis=1).sum()); shots += batch
    return shots, errs
