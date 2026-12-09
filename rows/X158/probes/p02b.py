"""C2 invariances and path agreement for DoseResponseTMLE (in-sample deterministic learners where exact)."""
import warnings, tempfile, os, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from common import *
import cleverly
def run(frame, cov=("W1","W2"), y="Y", a="A", fitkw=None, **kw):
    e = est(**kw); return e.fit(frame, outcome=y, treatment=a, covariates=list(cov), **(fitkw or {}))
def cmp(name, r1, r2, tol=1e-10):
    v1, v2 = vec(r1), vec(r2); d = np.max(np.abs(v1 - v2))
    b = max(abs(r1.band.lower - r2.band.lower).max() if hasattr(r1.band,'lower') else 0, 0)
    print(f"{name:45s} maxdiff={d:.3g} {'PASS' if d <= tol else 'FAIL'}")
f = law(1500, 1)
base = run(f, cross_fit=False)
perm = np.random.default_rng(5).permutation(len(f))
# (in-sample)", base, run(f.iloc[perm], cross_fit=False), 1e-8)
# order", base, run(f[["Y","W2","A","W1"]], cross_fit=False))
#ault index", base, run(f.set_index(pd.Index(np.arange(len(f))*7+3)), cross_fit=False))
#ariate order", base, run(f, cov=("W2","W1"), cross_fit=False), 1e-8)
g = f.rename(columns={"W1": "w.1", "W2": "w 2", "A": "dose a", "Y": "y.out"})
# / int / spaced names", base, run(g, cov=("w.1", "w 2"), y="y.out", a="dose a", cross_fit=False))
h = f.copy(); h["W2"] = h["W2"].astype(int); # covariate", base, run(h, cross_fit=False))
h = f.copy(); h["W2"] = h["W2"].astype(bool); # covariate", base, run(h, cross_fit=False))
h = f.copy(); h["Y"] = h["Y"].astype(int); # outcome", base, run(h, cross_fit=False))
# = h["A"].astype(np.float32); r32 = run(h, cross_fit=False); cmp("float32 dose (approx)", base, r32, 1e-5)
#; cmp("nullable Int64 outcome", base, run(h, cross_fit=False))
cf = run(f)
# study route
study = cleverly.CausalStudy(f, design=cleverly.PointTreatment(treatment="A", outcome="Y", adjustment=["W1","W2"], treatment_kind="continuous"))
eff = study.identify(cleverly.DoseResponseCurve(CURVE))
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LogisticRegression
rs = eff.estimate(method="tmle", outcome_learner=make_pipeline(PolynomialFeatures(3), LogisticRegression(max_iter=20000, tol=1e-12)),
                  treatment_learner=LogisticRegression(max_iter=20000, tol=1e-12), density_bins=10, random_state=0, n_folds=5)
cmp("study route vs direct", cf, rs, 0)
print("study pf", eff.planned_fits(method="tmle", outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), density_bins=10, n_folds=5))
# band
b = cf.band; print("band", type(b).__name__, [x for x in dir(b) if not x.startswith("_")][:30])
