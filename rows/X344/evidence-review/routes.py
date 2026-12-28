"""Findings 1, 6, 7 (direction), 8, 9, 10 of the X344 plan challenge.

PYTHONPATH=<cleverly-tmle>/src:<cleverly-tmle> python routes.py
"""
import os, warnings
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
warnings.filterwarnings("ignore")
import math
from dataclasses import replace
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression as LR, LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures as PF
from cleverly import _design_width as width
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.learners import density
from cleverly.sensitivity.omitted_variable import omitted_variable_bounds
from cleverly.validation import _interpretation as I
from tests.studies import sensitivity_limit_laws as laws

log, tables = [], []
fit, expand = LR.fit, density._long_expansion
def spy(self, X, y, *a, **k):
    out = fit(self, X, y, *a, **k)
    log.append((X.shape, int(np.linalg.matrix_rank(np.c_[np.ones(len(X)), X])) - 1, len(np.unique(y)), self.coef_.shape))
    return out
def table(*a, **k):
    tables.append(1); return expand(*a, **k)
LR.fit, density._long_expansion = spy, table
pairs = lambda: make_pipeline(PF(2, interaction_only=True, include_bias=False), LR(C=1e8, max_iter=3000, solver="newton-cholesky"))

def dose(f, atoms, bins=4):
    log.clear(); tables.clear()
    cov = [c for c in f if c not in "AY"]
    est = TMLE(outcome_learner=pairs(), treatment_learner=pairs(), cross_fit=False, simultaneous=False, g_bounds=(.01, .99),
               random_state=0, density_bins=bins, policies=[Shift(0., cap=3., name="natural course"), Shift(1., cap=3., name="+1")])
    r = est.fit(f, outcome="Y", treatment="A", covariates=cov, **({"dose_atoms": tuple(atoms)} if atoms is not None else {})).single()
    d = r.data
    k = len(atoms) if atoms is not None else 0
    print("  design, rank, classes, coef:", log, "| hazard tables:", len(tables))
    if k:
        c, t = width._input_columns(d, by_arm=False)
        q = width._mechanism_columns(d)
        print("  treatment block", t, "| structural count: outcome", width._countable(pairs(), q + k - 1, k - 1, indicators=True),
              "mechanism, covariates alone", width._countable(pairs(), q, 0), "| rank count: outcome", log[-1][1] - (k - 1))
    try:
        b = omitted_variable_bounds(r, "ey_policy[+1]", cf_y=.3, cf_d=.2, level=.95)
        print("  limits", b.ci_lower, b.ci_upper, "licensed", b.limit_reading.licensed)
    except Exception as e:
        print("  bound:", type(e).__name__, str(e)[:160])

g = np.random.default_rng(7)
o5 = laws.sample(laws.shift_exact_frame(), 2000, g)
for bins in (4, 25):
    print("O5, density_bins", bins); dose(o5, range(4), bins)
n = 2000
f = pd.DataFrame(dict(W1=g.integers(2, size=n), W2=g.integers(2, size=n), Y=g.integers(2, size=n), A=g.integers(4, size=n))).astype(float)
print("two independent binary covariates, 4 atoms"); dose(f, range(4))
f["A"] = g.choice(np.linspace(0, 3, 13), n)
print("13 atoms"); dose(f, np.linspace(0, 3, 13))
f["A"] = g.uniform(0, 3, n); print("continuous dose"); dose(f, None)
f.loc[f.index[:1000], "A"] = g.integers(4, size=1000).astype(float); print("atoms and a continuous part"); dose(f, range(4))
LR.fit, density._long_expansion = fit, expand

print("panel with repeats=2, censoring learner unset")
from cleverly.longitudinal import LTMLE
from cleverly.survival import diagnostics
from tests.studies import _longitudinal_calibration_laws as L
d = L.draw_ld(L.LD(), 2000, 532); lr = LR(C=np.inf, max_iter=2000)
r = LTMLE({"never": 0, "always": 1}, survival_model="hazard", targeting="one_step", outcome_learner=lr, treatment_learner=lr,
          pseudo_learner=LinearRegression(), n_folds=10, repeats=2, random_state=53).fit(d.frame, **d.columns)
for name, clock in diagnostics._path_clocks(r).items():
    a = I.path_calibration_configuration(r, clock, step=False)
    print(" ", name, a.cross_fitting, a.replicates, round(a.observed_share, 4), I.resolve("path_pit", name, a).licensed)

print("rows of the continuous-time path tests:", [(r.instrument, r.rule) for r in I._path_calibration_rows() if "ContinuousLongitudinalTMLE" in r.scope.methods])
for cap in (.128, .049, .0245, .0405):
    pairs_ = [(d, round(d * d / cap)) for d in range(1, 2000) if round(d * d / cap) <= 100000 and math.isclose(d * d / round(d * d / cap), cap, rel_tol=1e-12)]
    print("cap", cap, "exact boundaries", len(pairs_), "above without slack:", sum(d * d / n > cap for d, n in pairs_),
          "| cap written d0**2/n0:", [sum(float(d) ** 2 / n > c for d, n in pairs_) for c in {.128: [16**2/2000], .049: [14**2/4000], .0245: [14**2/8000, 7**2/2000], .0405: [9**2/2000]}[cap]])
