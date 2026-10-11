"""X17: 20-replicate smoke of every property cell, with the time per fit (single process).

Disposable: prints coverage and SE ratios but those are not read as results.
"""

import sys
import time
import warnings

warnings.simplefilter("ignore")
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17")
import cleverly  # noqa: E402

assert "beta-x17" in cleverly.__file__
import pandas as pd  # noqa: E402

from tests.studies import ctmle_oat_per_arm_properties as props  # noqa: E402
from tests.studies.evidence.properties import PropertyCell, run_cells  # noqa: E402

REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
timing = []
frames = []
for cell in props.cells():
    smoke = PropertyCell(
        cell.property, cell.cell, cell.dgp, cell.outcome_learner, cell.treatment_learner,
        cell.n, min(REPS, cell.replicates), cell.seed, role=cell.role, estimand=cell.estimand,
        fit_kwargs=cell.fit_kwargs,
    )
    t = time.time()
    rows = run_cells((smoke,), props._estimator, n_jobs=1)
    seconds = (time.time() - t) / smoke.replicates
    failed = int(rows["failed_replicates"].iloc[0])
    timing.append((cell.property, cell.cell, cell.n, cell.replicates, round(seconds, 3), failed))
    print(timing[-1], flush=True)
    frames.append(rows)
t = time.time()
joint = props.joint_rows(n_jobs=1, replicates=REPS)
timing.append(("simultaneous_coverage", "joint", props.JOINT_N, props.JOINT_REPLICATES,
               round((time.time() - t) / REPS, 3), 0))
print(timing[-1], flush=True)
table = pd.DataFrame(timing, columns=["property", "cell", "n", "replicates", "s_per_fit", "failed"])
table["cpu_hours"] = table["replicates"] * table["s_per_fit"] / 3600
print(table.to_string(index=False))
print("total CPU hours (single process timing):", round(table["cpu_hours"].sum(), 2))
rows = pd.concat(frames, ignore_index=True)
rows.to_csv("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x17_smoke_props.csv", index=False)
joint.to_csv("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x17_smoke_joint.csv", index=False)
