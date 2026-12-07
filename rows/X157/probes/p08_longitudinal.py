"""X157 L1-L10: longitudinal IPSI through CausalStudy at 5 nodes."""
import sys, os, warnings, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
import cleverly as cv
from cleverly.interventions import Incremental
import _longlaw as law

def run(label, fn):
    try:
        v = fn(); print(f"OK     {label}: {v}"); return v
    except Exception as x:
        print(f"RAISES {label}: {type(x).__name__}: {str(x)[:260]}")

T = 5
f = law.sample(4000, T, seed=1)
study = cv.CausalStudy(f, design=cv.LongitudinalTreatment(**law.design(T)))
LR = dict(treatment_learner=LogisticRegression(C=1e6, max_iter=1000), outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
          pseudo_learner=LinearRegression(), random_state=0)
tilts = [Incremental(1.0), Incremental(2.0), Incremental(0.5)]
eff = study.identify(cv.IncrementalEffect(tilts))
run("available methods", lambda: [(r.name, r.available, (str(r.refusal)[:90] if r.refusal else None)) for r in eff.available_methods()])
run("planned_fits ipsi", lambda: eff.planned_fits(method="ipsi", **LR))
t0 = time.time()
res = run("estimate ipsi (default folds)", lambda: eff.estimate(method="ipsi", **LR))
print("wall", round(time.time() - t0, 1))
if res is not None:
    for k, v in res.estimates.items():
        print(f"  {k}: psi={float(v.psi):.4f} se={float(v.std_error):.4f} label={v.support.label} row={v.support.row}")
    run("summary", lambda: str(res.summary())[:200])
    run("to_frame", lambda: res.to_frame().shape)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    run("plot", lambda: type(res.plot()).__name__); run("open figs", lambda: plt.get_fignums())
    run("support", lambda: str(res.diagnostics.support())[:400])
    run("score_equations", lambda: str(res.diagnostics.score_equations())[:200])
mres = run("IncrementalMean ipsi in-sample", lambda: study.estimate(cv.IncrementalMean(tilts), method="ipsi", cross_fit=False, **LR))
if mres is not None:
    for k, v in mres.estimates.items():
        print(f"  {k}: psi={float(v.psi):.5f} se={float(v.std_error):.4f} label={v.support.label}")
    print("  mean(Y) =", f.Y.mean(), " sd/sqrt(n) =", f.Y.std() / np.sqrt(len(f)))
for d in (2.0, 0.5):
    print(f"truth delta={d}:", law.tilt_truth(d, T))
# One-intervention effect (X157-F1 longitudinal half)
r1 = run("IncrementalEffect one intervention, longitudinal", lambda: study.estimate(cv.IncrementalEffect([Incremental(2.0)]), method="ipsi", cross_fit=False, **LR))
if r1 is not None:
    run("  its estimates", lambda: list(r1.estimates)); run("  its summary", lambda: str(r1.summary())[:120])
# Refusals
for m in ("tmle", "sdr", "ltmle"):
    run(f"method={m}", lambda m=m: eff.estimate(method=m, **LR).estimates)
for kw in ({"max_iter": 5}, {"tol": 1e-3}, {"ratio_trim": 0.01}, {"ratio": "classifier"}, {"density_bins": 10}, {"fluctuation": "linear"}, {"cluster_jackknife": True}):
    run(f"ipsi with {kw}", lambda kw=kw: eff.planned_fits(method="ipsi", **LR, **kw))
run("ipsi horizons on point design", lambda: cv.CausalStudy(f.assign(A=f.A0), design=cv.PointTreatment(outcome="Y", treatment="A", adjustment=("W",))).identify(cv.IncrementalMean(tilts, horizons=[1])))
run("scalar on 3-level node", lambda: cv.CausalStudy(f.assign(A2=f.A2 + f.L2), design=cv.LongitudinalTreatment(**law.design(T))).estimate(cv.IncrementalMean(tilts), method="ipsi", **LR))
run("key not a level", lambda: study.estimate(cv.IncrementalMean([Incremental({7: 2.0})]), method="ipsi", **LR))
# string-coded binary nodes
fs = f.copy()
for t in range(T):
    fs[f"A{t}"] = np.where(f[f"A{t}"] == 1, "on", "off")
rs = run("string node labels on/off", lambda: {k: round(float(v.psi), 6) for k, v in cv.CausalStudy(fs, design=cv.LongitudinalTreatment(**law.design(T))).estimate(cv.IncrementalMean(tilts), method="ipsi", cross_fit=False, **LR).estimates.items()})
if mres is not None:
    print("  numeric:", {k: round(float(v.psi), 6) for k, v in mres.estimates.items()})
# row permutation in sample
perm = np.random.default_rng(3).permutation(len(f))
fp = f.iloc[perm].reset_index(drop=True)
rp = run("row permutation in sample", lambda: {k: round(float(v.psi), 10) for k, v in cv.CausalStudy(fp, design=cv.LongitudinalTreatment(**law.design(T))).estimate(cv.IncrementalMean(tilts), method="ipsi", cross_fit=False, **LR).estimates.items()})
