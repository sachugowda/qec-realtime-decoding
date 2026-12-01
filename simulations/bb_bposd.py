"""Gross / two-gross bivariate-bicycle codes, code-capacity Z noise.
Compare plain BP with BP-OSD (OSD-0, OSD-CS-4, OSD-CS-10) on identical error samples."""
import os, sys
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')
os.makedirs(RESULTS, exist_ok=True)

import sys, time, json
import numpy as np
from ldpc import BpDecoder, BpOsdDecoder

def shift(n):
    return np.roll(np.eye(n, dtype=np.uint8), 1, axis=1)

def bb_code(l, m, A_terms, B_terms):
    x = np.kron(shift(l), np.eye(m, dtype=np.uint8))
    y = np.kron(np.eye(l, dtype=np.uint8), shift(m))
    def poly(terms):
        M = np.zeros((l*m, l*m), dtype=np.uint8)
        for (a, b) in terms:
            M ^= (np.linalg.matrix_power(x, a) @ np.linalg.matrix_power(y, b)) % 2
        return M % 2
    A, B = poly(A_terms), poly(B_terms)
    HX = np.hstack([A, B]) % 2
    HZ = np.hstack([B.T, A.T]) % 2
    return HX.astype(np.uint8), HZ.astype(np.uint8)

def gf2_rref(M):
    M = M.copy() % 2; r = 0; piv = []
    for c in range(M.shape[1]):
        rows = np.nonzero(M[r:, c])[0]
        if len(rows) == 0: continue
        p = r + rows[0]; M[[r, p]] = M[[p, r]]
        for i in np.nonzero(M[:, c])[0]:
            if i != r: M[i] ^= M[r]
        piv.append(c); r += 1
        if r == M.shape[0]: break
    return M[:r], piv

def gf2_nullspace(M):
    R, piv = gf2_rref(M); n = M.shape[1]
    free = [c for c in range(n) if c not in piv]; N = []
    for f in free:
        v = np.zeros(n, dtype=np.uint8); v[f] = 1
        for i, pc in enumerate(piv):
            if R[i, f]: v[pc] = 1
        N.append(v)
    return np.array(N, dtype=np.uint8)

def logical_x(HX, HZ):
    # X logicals: in ker(HZ) and independent of rowspace(HX)
    K = gf2_nullspace(HZ)
    base, _ = gf2_rref(HX); rank0 = base.shape[0]; L = []
    cur = base
    for v in K:
        test, _ = gf2_rref(np.vstack([cur, v]))
        if test.shape[0] > cur.shape[0]:
            L.append(v); cur = test
    return np.array(L, dtype=np.uint8)

codes = {
    "gross_144_12_12": (12, 6, [(3, 0), (0, 1), (0, 2)], [(0, 3), (1, 0), (2, 0)]),
    "twogross_288_12_18": (12, 12, [(3, 0), (0, 2), (0, 7)], [(0, 3), (1, 0), (2, 0)]),
}
name = sys.argv[1]; ps = [float(v) for v in sys.argv[2].split(",")]; trials = int(sys.argv[3])
HX, HZ = bb_code(*codes[name])
LX = logical_x(HX, HZ)
n = HX.shape[1]; k = LX.shape[0]
print(name, "n", n, "k", k, flush=True)
rng = np.random.default_rng(12345)
results = []
for p in ps:
    decs = {
        "BP": BpDecoder(HX, error_rate=p, max_iter=n, bp_method="minimum_sum", ms_scaling_factor=0.625),
        "BP-OSD0": BpOsdDecoder(HX, error_rate=p, max_iter=n, bp_method="minimum_sum", ms_scaling_factor=0.625, osd_method="osd0"),
        "BP-OSD-CS4": BpOsdDecoder(HX, error_rate=p, max_iter=n, bp_method="minimum_sum", ms_scaling_factor=0.625, osd_method="osd_cs", osd_order=4),
        "BP-OSD-CS10": BpOsdDecoder(HX, error_rate=p, max_iter=n, bp_method="minimum_sum", ms_scaling_factor=0.625, osd_method="osd_cs", osd_order=10),
    }
    fails = {d: 0 for d in decs}; t = {d: 0.0 for d in decs}; nonconv = 0
    for _ in range(trials):
        e = (rng.random(n) < p).astype(np.uint8)
        s = (HX @ e) % 2
        for dname, dec in decs.items():
            t0 = time.perf_counter(); c = dec.decode(s); t[dname] += time.perf_counter() - t0
            r = (e + c) % 2
            if ((HX @ r) % 2).any() or ((LX @ r) % 2).any():
                fails[dname] += 1
            if dname == "BP" and not dec.converge: nonconv += 1
    for d in decs:
        pb = fails[d] / trials
        results.append(dict(code=name, p=p, decoder=d, trials=trials, block_fail=fails[d],
                            p_block=pb, p_logical=1 - (1 - pb) ** (1 / k),
                            us_per_decode=1e6 * t[d] / trials, bp_nonconverged=nonconv))
        print(json.dumps(results[-1]), flush=True)
json.dump(results, open(os.path.join(RESULTS, f"bb_{name}.json"), "w"), indent=1)
