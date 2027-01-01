"""Review probe: every point route that reports a static arm risk ratio, against my own formula and today's interval."""
import math, warnings, sys
from dataclasses import replace
import numpy as np, pandas as pd
from scipy.stats import norm, t as T
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
from cleverly.estimators.drtmle import DRTMLE
from cleverly.estimators.ctmle import CTMLE
from cleverly.estimators.iptw import AdaptiveIPTW
from cleverly.estimators.serialize import dumps, loads
warnings.filterwarnings("ignore")
rng = np.random.default_rng(777); n = 6000
W = rng.normal(size=n); A = rng.binomial(1, .03, n); Y = rng.binomial(1, np.where(A, .93, .99))
d = pd.DataFrame(dict(W=W, V=rng.binomial(1,.5,n), A=A, Y=Y.astype(float), R=(rng.random(n)<.9).astype(int), S=(np.arange(n)%2), i=np.arange(n), c=np.arange(n)//3, wt=rng.uniform(.5,2,n)))
d["P2"] = ((rng.random(n) < .5) | (Y == 0)).astype(int); d["pi"] = np.where(Y == 0, 1., .5); d["X"] = np.where(d.P2==1, W, np.nan)
L = lambda: LogisticRegression(C=1e6, max_iter=500)
def mine(e):
    z = norm.isf(e.alpha/2); s = math.sqrt(e.variance); a = e.acceleration
    t = z if e.effective_df is None else T.isf(e.alpha/2, e.effective_df)
    u = e.influence_curve
    on = 2*abs(a) > s; k = (2*z*z+1)*a if on else 0.; m = e.residual_margin or 0.
    return on, np.exp(np.array([e.log_psi - s*(t+max(0,-k)) - m, e.log_psi + s*(t+max(0,k)) + m]))
def look(tag, r, cl=False):
    for name, e in r.estimates.items():
        if e.scale != "ratio" or not name.startswith("rr"): continue
        old = replace(e, _static_rr=False)
        msg = [e.inference, e.support.label, "marked" if e._static_rr else "UNMARKED", e.interval_scale]
        if e.supplies_inference and e._static_rr:
            on, lim = mine(e); ok = np.allclose(lim, e.ci, rtol=1e-12)
            same = (e.ci[0]==old.ci[0], e.ci[1]==old.ci[1]) 
            msg += ["on" if on else "off", "formula ok" if ok else f"FORMULA {lim} {e.ci}", f"untouched sides {same}"]
        if e.acceleration is not None: msg.append(f"2|a|/s {2*abs(e.acceleration)/e.plugin_std_error:.2f}")
        print(f"{tag:26} {name:16}", *msg)
    try:
        q = r.ratio("ey[1]", "ey[0]"); b = r.estimates.get("rr")
        if b is not None: print(f"{tag:26} derived agrees", np.allclose(q.ci, b.ci, rtol=1e-10) if b.supplies_inference else q.inference==b.inference, q.support.label, b.support.label, q._static_rr==b._static_rr)
    except Exception as x: print(f"{tag:26} derived {type(x).__name__}: {str(x)[:90]}")
def run(tag, cls=TMLE, data=d, fit={}, cov=("W",), **k):
    k = dict(dict(outcome_learner=L(), treatment_learner=L(), estimands=("ey","rr"), random_state=1, n_folds=5, simultaneous=False), **k)
    try: r = cls(**k).fit(data, outcome="Y", treatment="A", covariates=list(cov), **fit)
    except Exception as x: print(f"{tag:26} {type(x).__name__}: {str(x)[:160]}"); return
    r = r.single(); look(tag, r); look(tag+" saved", loads(dumps(r))) if tag in ("plain",) else None
run("plain"); run("in sample", cross_fit=False); run("fold targeting", targeting_scheme="fold", n_folds=5)
run("weights", fit=dict(weights="wt")); run("fold weights", targeting_scheme="fold", n_folds=5, fit=dict(weights="wt"))
run("cluster", fit=dict(id="c")); run("fold cluster", targeting_scheme="fold", n_folds=5, fit=dict(id="i"))
m = d.copy(); m.loc[m.R==0,"Y"]=np.nan
run("missing", data=m, fit=dict(delta="R"), missingness_learner=L())
run("drtmle", DRTMLE, reduced_outcome_learner=LinearRegression(), reduced_treatment_learner=LinearRegression()); run("drtmle insample missing", DRTMLE, data=m, fit=dict(delta="R"), missingness_learner=L(), cross_fit=False, reduced_outcome_learner=LinearRegression(), reduced_treatment_learner=LinearRegression())
d["pr"]=np.where(d.A==1,.03,.97); run("ctmle", CTMLE, cov=("W","V"), selection_estimand="rr"); run("iptw", AdaptiveIPTW); run("iptw known", AdaptiveIPTW, treatment_learner=None, fit=dict(treatment_probabilities=pd.DataFrame({0:np.full(n,.97),1:np.full(n,.03)}))); run("iptw known strata", AdaptiveIPTW, treatment_learner=None, fit=dict(strata=["S"], treatment_probabilities=pd.DataFrame({0:np.full(n,.97),1:np.full(n,.03)})))
run("strata", fit=dict(strata=["S"])); run("strata fold", targeting_scheme="fold", n_folds=5, fit=dict(strata=["S"]))
run("two phase", fit=dict(phase_two="P2", phase_one=["V"], sampling_probability="pi"), cov=("V","X"))
run("policy weighted", variance="policy_weighted")
f = d.copy(); f["Y"] = np.clip(f.Y*.98+.01*f.S,0,1)
run("fractional Y", data=f); run("gaussian", data=d.assign(Y=5+d.Y*3+rng.normal(size=n)*.1), outcome_learner=LinearRegression())
run("repeats 3 strata", repeats=3, fit=dict(strata=["S"]))
