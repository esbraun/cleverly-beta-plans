"""G5c and G5g unprofiled pilots: baseline vs candidate emulated by turning the band off on the
refit/control estimator (monkeypatch), alternating order, fresh process per run.
usage: pilot_band.py {g5c|g5g_point|g5g_long} {base|cand} n
"""
import sys, time, warnings, json, copy, resource
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
warnings.simplefilter("ignore")
case, arm, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
from cleverly import validation as val
import cleverly.validation.refute as R
rng = np.random.default_rng(4715)
if case == "g5c":
    from cleverly.longitudinal import LTMLE
    w=rng.normal(size=(n,2)); a=rng.binomial(1,expit(0.3*w[:,0])); y=rng.binomial(1,expit(-.5+.4*a+.3*w[:,0]))
    l2=rng.normal(size=n)+.3*w[:,0]+.3*a; a2=rng.binomial(1,expit(.4*l2)); y2=rng.binomial(1,expit(-.5+.4*a2+.3*l2+.2*y))
    panel=pd.DataFrame(dict(W=w[:,0],A1=a,Y1=y,L2=l2,A2=a2,Y2=y2))
    fitted=LTMLE({"always":1,"never":0}, outcome_learner=LogisticRegression(max_iter=200), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=200), n_folds=2, simultaneous=False, random_state=4715).fit(panel, outcome="Y2", treatment=["A1","A2"], baseline=["W"], time_varying=[[],["Y1","L2"]])
    ctl=.3*w[:,0]+rng.normal(size=n)
    if arm == "cand":
        Orig = R.TMLE if hasattr(R, "TMLE") else None
        import cleverly.estimators as E
        base_init = E.TMLE.__init__
        def init(self, *a, **k):
            k["simultaneous"] = False; base_init(self, *a, **k)
        E.TMLE.__init__ = init
    kw = dict(estimand=list(fitted.estimates)[0], tests=["future_treatment"], future_treatment_control=ctl)
elif case == "g5g_long":
    from tests.unit import test_longitudinal_generated_outcomes as go
    fitted = go._ltmle(simultaneous=True, n_folds=1).fit(go._panel(n=n, seed=0), outcome="Y2", treatment=["A1","A2"], baseline=["W"], time_varying=[[],["Y1","L2"]], censoring=["C1","C2"])
    if arm == "cand":
        est = fitted.estimator
        orig_refit = type(est).refit
        def refit(self, data, **k):
            c = copy.copy(self); c.simultaneous = False
            return orig_refit(c, data, **k)
        type(est).refit = refit
    kw = dict(estimand=[e for e in fitted.estimates if e.startswith("ate")][0], tests=["random_common_cause", "subset"], n_replicates=5)
else:
    from cleverly.estimators import TMLE
    w=rng.normal(size=(n,3)); a=rng.binomial(1,expit(.3*w[:,0])); y=rng.binomial(1,expit(-.5+.4*a+.3*w[:,0]))
    f=pd.DataFrame(dict(Y=y,A=a,W0=w[:,0],W1=w[:,1],W2=w[:,2]))
    fitted=TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200), n_folds=2, random_state=4715, estimands=("ate","rr","or")).fit(f, outcome="Y", treatment="A", covariates=["W0","W1","W2"]).single()
    if arm == "cand":
        est = fitted.estimator
        orig_refit = type(est).refit
        def refit(self, data, **k):
            c = copy.copy(self); c.simultaneous = False
            return orig_refit(c, data, **k)
        type(est).refit = refit
    kw = dict(estimand="ate")
print(json.dumps({"band_on_fit": getattr(fitted, "simultaneous", None) is not None}), flush=True)
t=time.perf_counter(); out=val.refute(fitted, **kw); dt=time.perf_counter()-t
vals=[(x.name, [float(v).hex() for v in x.values]) for x in out.tests]
print(json.dumps({"case":case,"arm":arm,"n":n,"refute_s":dt,"rss_mib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,"values":vals}), flush=True)
