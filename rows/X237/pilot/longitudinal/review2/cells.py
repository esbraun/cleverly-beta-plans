"""Largest d/m and d/(4E) of the named gated cells that section 4 of plan-b.md does not list, over 20 draws at their own n."""
import importlib, warnings, sys
import numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
import cleverly.longitudinal.sequential as S
warnings.simplefilter("ignore"); log = []; orig = S.cross_fit_predictions
def spy(learner, design, target, weights, folds, *a, fit_mask=None, **k):
    w = np.asarray(weights, float)[fit_mask]; y = np.asarray(target, float)[fit_mask]
    E = min((w*y).sum(), (w*(1-y)).sum()) * w.sum() / (w**2).sum() if 0 <= y.min() and y.max() <= 1 else np.inf
    log.append((design.shape[1], w.sum()**2/(w**2).sum(), E, type(learner).__name__)); return orig(learner, design, target, weights, folds, *a, fit_mask=fit_mask, **k)
S.cross_fit_predictions = spy
import tests.studies.sequential_baselines_properties as B, tests.studies.full_refit_bootstrap_properties as F
def report(name, fits):
    rm, re = [], []
    for f in fits:
        log.clear(); f(); L = [x for x in log if x[3] != "DummyClassifier"]
        a = max(L, key=lambda x: x[0]/x[1]); b = max(L, key=lambda x: x[0]/max(x[2], 1e-9)); rm.append((a[0]/a[1], a)); re.append((b[0]/4/max(b[2], 1e-9), b))
    for u, r in (("rows", rm), ("events", re)):
        v = np.array([x[0] for x in r]); q = r[int(np.argsort(v)[len(v)//2])][1]
        print(f"{name} {u}: median {np.median(v):.4f} max {v.max():.4f} share past .02 {np.mean(v>.02):.2f}; median draw d={q[0]} m={q[1]:.0f} E={q[2]:.1f} {q[3]}", flush=True)
R = range(20)
for s in ("calibration_d2", "calibration_g", "calibration_d2s", "calibration_gm"):
    law, n, _ = B.FIT_SETS[s]; report(f"{s} n={n}", [lambda i=i: B.fit_set_rows(s, i, B.draw(law, n, B.sample_seed(s, i))) for i in R])
import tests.studies.canonical_full_refit_bootstrap as C
for g in ("boot_survival", "derived_survival", "boot_end_of_study", "boot_clustered"):
    spec = dict(next(c for c in C.CELLS if c["group"] == g)); spec["bootstrap"] = 0
    try: report(f"{g} n={spec['n']}", [lambda i=i: F._fit(g, spec, i, F._sample(g, spec, i)) for i in R])
    except Exception as x: print(g, type(x).__name__, x)
