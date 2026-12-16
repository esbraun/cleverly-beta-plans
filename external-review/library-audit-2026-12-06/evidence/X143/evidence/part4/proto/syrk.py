"""Weighted Gram X' diag(f) X of a row block: GEMM (main's form) against BLAS dsyrk (half the flops)."""
import time
import numpy as np
from scipy.linalg.blas import dsyrk

rng = np.random.default_rng(0)
for d in (356, 1052):
    B = max(256, 8 * 2**20 // (8 * d))
    x = rng.normal(size=(B, d))
    f = rng.uniform(0.1, 1, B)
    reps = 40
    t0 = time.perf_counter()
    for _ in range(reps):
        g1 = (x * f[:, None]).T @ x
    t_gemm = (time.perf_counter() - t0) / reps
    t0 = time.perf_counter()
    for _ in range(reps):
        a = np.asfortranarray(x * np.sqrt(f)[:, None])
        g2 = dsyrk(1.0, a, trans=1, lower=0)
    t_syrk = (time.perf_counter() - t0) / reps
    g2 = np.triu(g2) + np.triu(g2, 1).T
    gf = 2 * B * d * d / 1e9
    print(f"d {d} block {B}: gemm {t_gemm*1e3:.1f} ms ({gf/t_gemm:.0f} GFLOP/s), syrk {t_syrk*1e3:.1f} ms, "
          f"ratio {t_syrk/t_gemm:.2f}, max rel diff {np.max(np.abs(g1-g2))/np.max(np.abs(g1)):.1e}")
