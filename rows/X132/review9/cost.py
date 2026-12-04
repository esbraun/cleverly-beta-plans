# Time one inverse-weight member's redraw reference (B draws) at size n, one thread.
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
n, B, G = int(sys.argv[1]), int(sys.argv[2]), 10
rng = np.random.default_rng(0); s = rng.uniform(0.01, 0.9, n); code = np.minimum((np.argsort(np.argsort(s)) * G) // n, G - 1)
batch = max(1, (2**28) // (8 * 4 * n))
oh = np.zeros((n, G)); oh[np.arange(n), code] = 1 / s
t = time.perf_counter(); done = 0
while done < B:
    bb = min(batch, B - done); U = rng.random((bb, n)); done += bb
t_rng = time.perf_counter() - t
t = time.perf_counter(); done = 0
while done < B:
    bb = min(batch, B - done); D = (rng.random((bb, n)) < s).astype(float); M = D @ oh; done += bb
t_dense = time.perf_counter() - t
order = np.argsort(code, kind="stable"); starts = np.searchsorted(code[order], np.arange(G)); so = s[order]; inv = 1 / so
t = time.perf_counter(); done = 0
while done < B:
    bb = min(batch, B - done); D = rng.random((bb, n)) < so; M = np.add.reduceat(D * inv, starts, axis=1); done += bb
t_seg = time.perf_counter() - t
print(f"n={n} B={B} batch={batch}: rng only {t_rng:.2f}s  dense one-hot {t_dense:.2f}s  sorted reduceat {t_seg:.2f}s  multiply-add claim 2Bn={2*B*n:.1e}")
