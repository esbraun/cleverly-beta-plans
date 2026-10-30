"""Throwaway-seed calibration pilot for X11 PR B: the two calibration positives at n = 2,000.

Usage: python X11-B-calibration-pilot.py OUT DRAWS  (run from the cleverly-tmle root with
PYTHONPATH=.:src and one thread per numerical library).
"""
import sys, time
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import _learned_rule_split_mean_law as law, _learned_rule_law as base
OUT, DRAWS = sys.argv[1], int(sys.argv[2])
N = 2000
LABEL = 20263199  # no declared stream reads this label
def one(cell, i):
    k = law.LAWS.index(cell)
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    frame = base.draw(cell, N, int(s))
    t = time.perf_counter()
    try:
        result, truth, warn = law.measured(frame, cell, base.outcome_learner(), int(f))
    except Exception as exc:  # recorded, not hidden
        return {"cell": cell, "i": i, "error": repr(exc)}
    e = result.estimates[law.ESTIMAND]
    psis = law.split_estimates(result)
    return {"cell": cell, "i": i, "truth": truth.truth, "estimate": float(e.psi),
            "se": float(e.std_error), "independent_se": law.independent_splits_se(result),
            "median": float(np.median(psis)), "split_sd": float(np.std(psis, ddof=1)),
            "first_split": float(psis[0]), "first_split_truth": truth.split_values[0],
            "first_split_se": float(law.split_std_errors(result)[0]),
            "rows_checked": truth.rows_checked, "warn": warn,
            "seconds": time.perf_counter() - t, "error": ""}
for cell in law.LAWS:
    t = time.time()
    rows = Parallel(n_jobs=4, batch_size=4)(delayed(one)(cell, i) for i in range(DRAWS))
    pd.DataFrame(rows).to_parquet(f"{OUT}/{cell}.parquet")
    print(cell, DRAWS, "draws done", round(time.time() - t), "s", flush=True)
