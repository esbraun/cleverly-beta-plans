import time, numpy as np
from concurrent.futures import ThreadPoolExecutor
from cleverly.survival._targeting import curves, tilt_jumps
rng = np.random.default_rng(0)
MK = 8000; c = 2**18 // MK
chunks = [rng.random((2, 1, c, MK)) * 1e-4 for _ in range(32)]
incs = [rng.normal(size=x.shape) * 0.01 for x in chunks]
def work(i):
    t = tilt_jumps(chunks[i], incs[i]); s, f = curves(t); return float(s[0, 0, -1])
for nj in (1, 2, 4):
    with ThreadPoolExecutor(nj) as ex:
        list(ex.map(work, range(32)))
        t0 = time.perf_counter()
        for _ in range(3): list(ex.map(work, range(32)))
        print(f"n_jobs={nj}: {(time.perf_counter()-t0)/3:.3f} s per 32 chunks")
