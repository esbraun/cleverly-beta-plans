"""Does the parent's excess at j > 1 (m - 1) persist in the result? SDR/IPSI T8 R2 F10."""
import gc, sys, tracemalloc, warnings
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9")
from cases import build
n = int(sys.argv[1]); est = sys.argv[2]
M = 2**20
for jobs in (1, 2, 1, 2):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        build(dict(est=est, T=2, R=2, folds=10, H=1, n_jobs=jobs), 2000)[1]()
        call = build(dict(est=est, T=8, R=2, folds=10, H=1, n_jobs=jobs), n)[1]
        gc.collect()
        tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
        res = call()
        gc.collect()
        cur, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    print(est, "j", jobs, "peak MiB", round((peak - base)/M, 1), "retained after fit MiB", round((cur - base)/M, 1), flush=True)
    del res, call; gc.collect()
