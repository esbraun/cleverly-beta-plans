"""X171 p21: F5 acceptance A3 at R0 (n = 100,000, p = 100, law CT), from ``planned_fits`` only.

python <plans>/rows/X171/probes/p21_r0_plan.py [n] [extra]
Prints the plan (walk cells, predicted range, every phase term, the walk's predicted cache against
the ceiling), then calls ``fit`` with CostWarning raised as an error and every nuisance selection
patched to fail: A3 passes when the CostWarning stops the fit before any learner. Baseline columns
as p14 (97 extra AR(0.5) columns, 30% binarized). Run from a cleverly-tmle checkout with
OMP_NUM_THREADS=1.
"""
import os, sys, warnings
import numpy as np
sys.path.insert(0, os.getcwd())
from tests.studies import continuous_time_longitudinal as study
from tests.studies import continuous_time_longitudinal_law as laws
from cleverly.exceptions import CostWarning
from cleverly.survival import _longitudinal_nuisance as LN, engine as E

n = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
extra = int(sys.argv[2]) if len(sys.argv) > 2 else 97
frame = laws.sample_ct(n, 20261210)
cols = dict(laws.COLUMNS)
rng = np.random.default_rng(1)
ids = frame["id"].to_numpy()
z = np.empty((n, extra)); z[:, 0] = rng.normal(size=n)
for j in range(1, extra):
    z[:, j] = 0.5 * z[:, j - 1] + np.sqrt(0.75) * rng.normal(size=n)
nb = int(round(0.3 * extra)); z[:, :nb] = (z[:, :nb] > 0).astype(float)
for j in range(extra):
    frame[f"X{j}"] = z[ids, j]
cols["baseline"] = list(cols["baseline"]) + [f"X{j}" for j in range(extra)]
est = study.engine(("always", "never"))
from cleverly.survival import _memory as MEM

TERMS = ("nuisance", "standing", "continuation_fit", "prefix", "streamed_walk", "whole_walk",
         "streamed", "whole", "kept_block", "light", "unit_rows", "steps", "per_thread", "rungs")
captured = []

def profile(frame_, event, arg):
    # Every phase term of the guard, read from its locals as it returns.
    if event == "return" and frame_.f_code is MEM.longitudinal_memory.__code__:
        captured.append({k: frame_.f_locals.get(k) for k in TERMS})

sys.setprofile(profile)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    plan = est.planned_fits(frame, **cols)
sys.setprofile(None)
print(plan)
for terms in captured:
    print("phase terms (GB):", {k: round(v / 1e9, 3) for k, v in terms.items() if v is not None})
for name in ("walk", "serial_wall_hours", "predicted_peak_bytes", "phases", "resident_bytes", "ceiling_bytes"):
    if hasattr(plan, name):
        print(name, "=", getattr(plan, name))

class Learner(Exception):
    pass

def refuse(*a, **k):
    raise Learner("a learner ran before the CostWarning")

LN.select_hazard = refuse
E._fit_propensity_rows = refuse
with warnings.catch_warnings():
    warnings.simplefilter("error", CostWarning)
    try:
        est.fit(frame, **cols)
    except CostWarning as w:
        print("A3 PASS: CostWarning before any learner:\n", w)
    except Learner as e:
        print("A3 FAIL:", e)
