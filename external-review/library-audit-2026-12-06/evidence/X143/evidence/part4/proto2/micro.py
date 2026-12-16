"""Per-block cost of the pass-1 and pass-2 pieces at d = 356 (one thread)."""
import time, numpy as np
from blockstack2 import syrk_into, _kron_rows
from scipy.linalg.blas import dtrmm
rng = np.random.default_rng(0)
d = 356; B = 8 * 2**20 // (8 * d); n = 30000
cov = rng.normal(size=(n, d - 1))
rows = np.arange(0, B)
theta = rng.normal(size=(1, d)) * 0.05
def tm(f, reps=30):
    f(); t0 = time.perf_counter()
    for _ in range(reps): f()
    return (time.perf_counter() - t0) / reps * 1e3
x = np.column_stack([np.ones(B), cov[rows]])
g = 1 / (1 + np.exp(-(x @ theta[0])))
on = rng.random(B) < 0.9
w = np.ones(B)
out = np.zeros((d, d))
Q = np.cov(rng.normal(size=(2 * d, d)).T); V = Q @ Q
L = np.linalg.cholesky(Q)
print(f"B {B}")
print(f"design fancy+column_stack {tm(lambda: np.column_stack([np.ones(B), cov[rows]])):.2f} ms")
print(f"design slice+column_stack {tm(lambda: np.column_stack([np.ones(B), cov[0:B]])):.2f} ms")
print(f"x[on] copy                {tm(lambda: x[on]):.2f} ms")
print(f"softmax K=2               {tm(lambda: 1/(1+np.exp(-(x @ theta[0])))):.2f} ms")
xt = x[on]
print(f"syrk (B_tr x d)           {tm(lambda: syrk_into(out, xt * g[on, None])):.2f} ms")
print(f"gemm weighted gram        {tm(lambda: (xt * g[on, None]).T @ xt):.2f} ms")
print(f"x @ [Q|V|3]               {tm(lambda: xt @ np.concatenate([Q, V, Q[:, :3]], axis=1)):.2f} ms")
cat = np.concatenate([Q, V, Q[:, :3]], axis=1)
print(f"x @ cat (prebuilt)        {tm(lambda: xt @ cat):.2f} ms")
xm = xt @ cat
print(f"two rowsum einsums        {tm(lambda: (np.einsum('bj,bj->b', xm[:, :d], xt), np.einsum('bj,bj->b', xm[:, d:2*d], xt))):.2f} ms")
print(f"trmm X L                  {tm(lambda: dtrmm(1.0, L, xt, side=1, lower=1)):.2f} ms")
xf = np.asfortranarray(xt)
print(f"trmm X L (F-order x)      {tm(lambda: dtrmm(1.0, L, xf, side=1, lower=1)):.2f} ms")
print(f"x @ L (gemm)              {tm(lambda: xt @ L):.2f} ms")
