import tracemalloc, time, numpy as np
from cleverly.survival.cox import CoxHazard, _design
rng = np.random.default_rng(0)
for n in (50_000, 100_000):
    X = np.column_stack([rng.binomial(1, .5, n), rng.normal(size=(n, 4))]).astype(float)
    t = rng.exponential(size=n); e = rng.binomial(1, .7, n).astype(float)
    p = _design(X, "interaction").shape[1]
    tracemalloc.start(); t0 = time.perf_counter()
    CoxHazard("interaction").fit(X, t, e)
    cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
    print(f"n={n} p={p} cox interaction fit traced peak {peak/2**20:.0f} MiB = {peak/n:.0f} B/row, {time.perf_counter()-t0:.1f}s")
