"""X179 p01: cost of result.diagnostics.learners() on a point MTP, check by check (lead from X156).

Point MTP, two shifts, LogisticRegression nuisances (X156's law), classifier ratio route.
Times each default check alone, its planned refits, and the counted learner fits.

Run: python -I p01_learners_cost.py [n]
"""

import os, sys, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import _law as L
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, ModifiedTreatmentPolicy as MTP
from cleverly.interventions import Shift

n = int(sys.argv[1]) if len(sys.argv) > 1 else 500
s = CausalStudy(L.draw(n, 21), design=L.design())
t0 = time.time()
r = s.estimate(MTP([Shift(0.5, cap=None), Shift(0.5, cap=1.5, name="capped")]), **L.learners(), random_state=2)
print(f"n={n} fit {time.time()-t0:.1f}s")
plan = r.diagnostics.learners(plan_only=True)
for c in plan.checks:
    print(f"plan {c.name}: refits={c.refits} {c.reading[:120]}")

counts = {"n": 0}
orig = LogisticRegression.fit
def counting(self, *a, **k):
    counts["n"] += 1
    return orig(self, *a, **k)
LogisticRegression.fit = counting

for check in ("calibration", "overfit_gap", "drift", "swaps", "history"):
    counts["n"] = 0
    t0 = time.time()
    try:
        out = r.diagnostics.learners(checks=(check,), random_state=0)
        rec = [c for c in out.checks if c.name == check]
        refits = rec[0].refits if rec else None
        print(f"{check}: {time.time()-t0:.1f}s refits={refits} logistic fits={counts['n']}")
    except Exception as e:
        print(f"{check}: {type(e).__name__}: {str(e)[:200]} after {time.time()-t0:.1f}s")
