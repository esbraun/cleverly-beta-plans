"""Per-block BLAS calls of rev 2b at the thread count the environment sets."""
import time, numpy as np
from scipy.linalg.blas import dsyrk
from threadpoolctl import threadpool_info
rng = np.random.default_rng(0)
def tm(f, reps=20):
    f(); t0 = time.perf_counter()
    for _ in range(reps): f()
    return (time.perf_counter() - t0) / reps * 1e3
print([(i["internal_api"], i["num_threads"]) for i in threadpool_info()])
for d, r in ((356, 356), (356, 712), (1052, 1052)):
    B = 8 * 2**20 // (8 * r)
    x = rng.normal(size=(B, d)); z = rng.normal(size=(B, r))
    c = np.zeros((r, r), order="F")
    W = rng.normal(size=(d, r * (r // d)))
    def syrk_acc():
        global c
        c = dsyrk(1.0, z.T, beta=1.0, c=c, trans=0, lower=0, overwrite_c=1)
    print(f"d {d} r {r} B {B}: syrk-acc {tm(syrk_acc):.2f} ms  syrk-new {tm(lambda: dsyrk(1.0, z.T, trans=0, lower=0)):.2f} ms  "
          f"gemm-gram {tm(lambda: z.T @ z):.2f} ms  x@W {tm(lambda: x @ W):.2f} ms  x.T@x {tm(lambda: x.T @ x):.2f} ms")
