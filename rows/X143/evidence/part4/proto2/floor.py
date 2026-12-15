"""p = 300 floor: single-thread rates of the per-fold products and the dense work at r = d = 1,052."""
import time, numpy as np
rng = np.random.default_rng(0); d = 1052; B = 997; nt = 90000
x = rng.standard_normal((B, d)); W = rng.standard_normal((d, d))
def best(f, k=3):
    t = []
    for _ in range(k):
        t0 = time.perf_counter(); f(); t.append(time.perf_counter() - t0)
    return min(t)
ts = best(lambda: x.T @ x); tg = best(lambda: x @ W)
print(f"syrk block {ts*1e3:.1f} ms = {B*d*d/ts/1e9:.1f} GFLOP/s; gemm block {tg*1e3:.1f} ms = {2*B*d*d/tg/1e9:.1f} GFLOP/s")
blocks = nt / B
print(f"per fold: two syrk {2*blocks*ts:.2f} s, pass-2 gemm {blocks*tg:.2f} s, test gemm {(10000/B)*tg:.2f} s")
a = rng.standard_normal((d, 3 * d)); J = a @ a.T / d + np.eye(d); S = J.copy()
def dense():
    v = np.linalg.eigvalsh(J); C = np.linalg.cholesky(J); Ci = np.linalg.solve(C, np.eye(d))
    G = Ci @ S @ Ci.T; lam, U = np.linalg.eigh(G); Wk = Ci.T @ U
print(f"dense per fold {best(dense):.2f} s")
