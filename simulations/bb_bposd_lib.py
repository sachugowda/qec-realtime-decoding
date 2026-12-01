"""Gross / two-gross bivariate-bicycle codes, code-capacity Z noise.
Compare plain BP with BP-OSD (OSD-0, OSD-CS-4, OSD-CS-10) on identical error samples."""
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

