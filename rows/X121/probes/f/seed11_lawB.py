import contextlib, io, json, sys, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm
repo = Path("/home/user/cleverly-tmle")
nb = json.loads((repo / "docs/examples/trial-with-external-data.ipynb").read_text())
code = "\n\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(code.replace("records_shift = 3 + 2 * prior_utilization", "records_shift = 3"), ns)
globals().update(ns)
from cleverly import *
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.preprocessing import SplineTransformer, PolynomialFeatures, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression, LinearRegression
T = truth["pilot patients"]
def show(label, fit, t=T):
    lo, hi = fit.estimate.ci
    print(f"{label:28s} {fit.estimate.psi:6.3f} se {fit.estimate.std_error:.3f} [{lo:.3f},{hi:.3f}] covers={lo<=t<=hi} truth {t:.3f}")
def m(**kw): return AdaptiveTMLEMethod(models=kw.pop("models", fast), runtime=Runtime(random_state=1), **kw)
t0=time.time(); show("default", borrowed)
for lab, meth in [("pooled", m(form="pooled")), ("force_arm", m(force_arm=True)),
                  ("basis poly2", m(working_basis=make_pipeline(StandardScaler(), PolynomialFeatures(2, include_bias=False)))),
                  ("basis spline", m(working_basis=SplineTransformer(n_knots=4, degree=1))),
                  ("hgb", m(models=ModelSpec(outcome_learner=HistGradientBoostingRegressor(max_depth=3, max_iter=100, learning_rate=0.05, early_stopping=True, random_state=0), treatment_learner=LogisticRegression(max_iter=1000))))]:
    t=time.time(); f=effect.estimate(method=meth); show(lab,f); print("   %.1fs"%(time.time()-t))
    if lab.startswith("basis"): print("   bias cols fold0", f.working_models[0].bias_columns[:8])
# controls only
co = frame[(frame.in_pilot==1)|(frame.transition_navigation==0)]
t=time.time(); f = CausalStudy(co, design=design).identify(TrialATE(population="trial")).estimate(method=m()); show("controls only", f); print("   %.1fs"%(time.time()-t), f.support_report().controls_only)
# missing
rng = np.random.default_rng(12)
from scipy.special import expit
answered = rng.binomial(1, expit(1.8 + 0.5*frame.age - 0.4*frame.transition_navigation))
mf = frame.assign(answered=answered, transition_score=frame.transition_score.where(answered==1))
print("missing share", 1-answered.mean(), "pilot", 1-answered[frame.in_pilot==1].mean())
d2 = TrialWithExternalData(outcome="transition_score", treatment="transition_navigation", adjustment=covariates, source="in_pilot", missingness="answered")
t=time.time(); f = CausalStudy(mf, design=d2).identify(TrialATE(population="trial")).estimate(method=m(models=ModelSpec(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), missingness_learner=LogisticRegression(max_iter=1000)))); show("missing", f); print("   %.1fs"%(time.time()-t))
# binary
c = 55
bf = frame.assign(good_transition=(frame.transition_score > c).astype(int))
lp = large[large.in_pilot==1]
mu0 = 50 + 3*lp.discharge_risk + 2*lp.age; mu1 = mu0 + 5 + 2*lp.discharge_risk
Tb = float((norm.sf((c-mu1)/8) - norm.sf((c-mu0)/8)).mean())
d3 = TrialWithExternalData(outcome="good_transition", treatment="transition_navigation", adjustment=covariates, source="in_pilot")
mb = ModelSpec(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000))
t=time.time(); f = CausalStudy(bf, design=d3).identify(TrialATE(population="trial")).estimate(method=m(models=mb)); show("binary", f, Tb); print("   %.1fs"%(time.time()-t))
print(f.summary())
