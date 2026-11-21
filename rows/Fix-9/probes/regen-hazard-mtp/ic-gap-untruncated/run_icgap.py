"""Rerun the untruncated_density jobs of the hazard-mtp ic_gap pilot label to a scratch file."""
import sys
import pandas as pd
from cleverly.utils.parallel import map_parallel
from tests.studies import hazard_mtp_pilot as p

out = sys.argv[1]
idx = [i for i, j in enumerate(p.IC_GAP_JOBS) if j[0] == "untruncated_density"]
outcomes = map_parallel(p._one, [(("ic_gap", r),) for r in idx], n_jobs=3)
frame = pd.DataFrame([row for rows in outcomes for row in rows], columns=list(p.COLUMNS))
frame.to_csv(out, index=False)
print(frame[["replicate", "n", "estimand", "estimate", "std_error", "converged", "final_score", "refusal"]].to_string())
