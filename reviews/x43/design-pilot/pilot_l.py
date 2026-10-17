"""X43 design pilot, family L (IPSI with three-level tilt nodes on laws L and L0, 5 folds).

Usage: PYTHONPATH=src:. python pilot_l.py OUT.csv.gz DRAWS FIRST n1 [n2 ...]
Seeds: SeedSequence([4343, 5 (L) or 6 (L0), n, draw]); no declared stream reads them.
"""
from __future__ import annotations
import os, sys, time, warnings
from multiprocessing import Pool
import numpy as np, pandas as pd
from tests import discrete_law_categorical_ipsi_longitudinal as LL
from tests.studies import categorical_incremental_common as C

TAGS = {"L": 5, "L0": 6}
LAWS = {"L": LL.LAW_L, "L0": LL.LAW_L0}

def seed(tag, n, i):
    return int(np.random.SeedSequence([4343, tag, n, i]).generate_state(1)[0])

TRUTHS = {}
for label, plan in LL.PLANS.items():
    TRUTHS[f"ey_regimen[{label}]"] = LL.truth(LL.LAW_L0, plan)
for label in ("T_a", "T_b"):
    TRUTHS[f"ate_regimen[{label} vs natural course]"] = (
        TRUTHS[f"ey_regimen[{label}]"] - TRUTHS["ey_regimen[natural course]"])

def one(job):
    name, n, i = job
    target = LAWS[name]
    frame = LL.sample(target, n, seed(TAGS[name], n, i))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        t = time.perf_counter()
        r = C.fit_longitudinal(frame, target, n_folds=C.N_FOLDS)
        s = time.perf_counter() - t
    out = []
    for est, truth in TRUTHS.items():
        e = r[est]
        psi, se = float(e.psi), float(e.std_error)
        out.append(dict(config=f"crossfit_{name}", n=n, draw=i, estimand=est, truth=truth,
                        estimate=psi, std_error=se, covered=int(abs(psi - truth) <= 1.959964 * se),
                        seconds=s))
    return out

if __name__ == "__main__":
    out_path, draws, first = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    rungs = [int(x) for x in sys.argv[4:]]
    jobs = [(name, n, i) for n in rungs for i in range(first, first + draws) for name in os.environ.get("X43_LAWS", "L,L0").split(",")]
    t0 = time.time()
    with Pool(2) as pool:
        results = pool.map(one, jobs, chunksize=2)
    pd.DataFrame([r for rows in results for r in rows]).to_csv(out_path, index=False)
    print(f"done {len(jobs)} fits in {time.time()-t0:.0f} s wall", flush=True)
