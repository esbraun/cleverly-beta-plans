"""X169 p01: what SurvivalCTMLE plans, what it runs, and how its time grows with p.

Study API, discrete_survival law (20 intervals, categorical="codes"), L0-like logistic outcome
learner, horizons and n from argv. Prints planned_fits, the selection counts and the wall time.
Run from external-review/library-audit-2026-12-06 so `harness` imports:
  $PY ../../rows/X169/probes/p01_cost.py N P HORIZONS(all|5,10) POOLED(0|1) CROSSFIT(0|1)
"""
import sys, time, json, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.methods import CollaborativeTMLEMethod
from harness.data import make

n, p = int(sys.argv[1]), int(sys.argv[2])
hz = sys.argv[3]
pooled = sys.argv[4] == "1"
crossfit = sys.argv[5] == "1"
frame, truth = make("discrete_survival", n=n, p=p, categorical="codes", n_truth=200_000)
grid = tuple(range(1, int(frame["T"].max()) + 1))
design = cleverly.TimeToEvent(time="T", event="E", treatment="A",
                              baseline=tuple(truth.design["baseline"]), grid=grid)
horizons = grid if hz == "all" else tuple(int(h) for h in hz.split(","))
est = cleverly.RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=horizons)
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), method=CollaborativeTMLEMethod(),
          random_state=0, cross_fit=crossfit)
if pooled:
    kw["hazard_pooling"] = "pooled"
study = cleverly.CausalStudy(frame, design=design)
t0 = time.perf_counter(); plan = study.planned_fits(est, **kw); tp = time.perf_counter() - t0
print("PLAN", repr(plan)[:2000])
t0 = time.perf_counter()
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    res = study.estimate(est, **kw)
wall = time.perf_counter() - t0
sel = getattr(res, "selection", None) or getattr(getattr(res, "result", None), "selection", None)
out = {"n": n, "p": p, "horizons": len(horizons), "pooled": pooled, "crossfit": crossfit,
       "plan_s": round(tp, 2), "wall_s": round(wall, 2), "warnings": sorted({str(x.message)[:160] for x in w})}
if sel:
    k0 = next(iter(sel))
    rec = sel[k0]
    out["n_records"] = len(sel)
    out["first_key"] = str(k0)
    out["target_solves"] = getattr(rec, "target_solves", None)
    out["candidate_pairs"] = getattr(rec, "candidate_pairs", None)
    out["sum_solves_all_records"] = int(sum(int(np.sum(getattr(r, "target_solves", 0))) for r in sel.values()))
print("OUT", json.dumps(out, default=str))
print(res.to_frame().head(8).to_string())
