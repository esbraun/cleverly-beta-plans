"""Throwaway-seed calibration pilot: 4,000 draws for each calibration positive of X11 PR A."""
import os, sys, time
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import _learned_rule_compositions_law as law, _learned_rule_law as base
OUT = sys.argv[1]
CELLS = [("fold_targeted", 2000), ("weighted", 2000), ("clustered", 2000), ("clustered_few", 1020)]
LABEL = 20263099  # no declared stream reads this label
def one(cell, n, i):
    k = [c for c, _ in CELLS].index(cell)
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    frame = law.draw(cell, n, int(s))
    try:
        result, truth, warn = law.measured(frame, cell, base.outcome_learner(), int(f))
    except Exception as exc:  # recorded, not hidden
        return {"cell": cell, "i": i, "error": repr(exc)}
    e = result.estimates[law.ESTIMAND]
    row = {"cell": cell, "i": i, "truth": truth.truth, "estimate": float(e.psi), "se": float(e.std_error),
           "df": e.reference_df, "warn": warn, "error": ""}
    if cell == "clustered":
        row["row_se"] = law.row_variance_se(result)
    return row
for cell, n in CELLS:
    t = time.time()
    rows = Parallel(n_jobs=4, batch_size=8)(delayed(one)(cell, n, i) for i in range(4000))
    pd.DataFrame(rows).to_parquet(f"{OUT}/{cell}.parquet")
    print(cell, "done", round(time.time() - t), "s", flush=True)
