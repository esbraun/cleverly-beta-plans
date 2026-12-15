import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd, warnings
from dataclasses import replace
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.validation import refute, ReassignmentLaw, EquivalenceBands
from cleverly.datasets import make_binary_outcome
from tests.unit import test_reassignment as t
from tests.unit._capability_sweep_support import KINDS

def kind(name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return KINDS[name].build()

def run(res, estimand=None, **opts):
    est = estimand or next(iter(res.estimates))
    return lambda: refute(res, estimand=est, tests=("reassignment",), **opts)

print("=== 1136: implementation_gap (X130 unless named)")
for k, expect in (("ltmle","X130"),("shift","X130"),("missing","X130"),("missing_treatment","X130"),("cde","X130"),("clustered","X130"),("multi_arm","X130"),("weighted","X82"),("tmle_case_control","X7"),("tmle_two_phase","X7")):
    try:
        res = kind(k)
    except Exception as e:
        print("   cannot build kind", k, type(e).__name__, e); continue
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            refute(res, estimand=next(iter(res.estimates)), tests=("reassignment",))
        print(f"[MISMATCH] 1136 {k}: NO EXCEPTION")
    except Exception as e:
        rf = getattr(e,'refusal',None)
        print(f"[{'TIED' if type(e).__name__=='CapabilityError' and str(rf.reason)=='implementation_gap' and rf.roadmap==expect else 'CHECK'}] 1136 {k}: {type(e).__name__} {rf and rf.reason} roadmap={rf and rf.roadmap} | {str(e)[:140]!r}")

frame = t._frame()
cont = t._fit(frame)
bin_ = t._fit(make_binary_outcome(n=300, seed=2)[0], outcome_learner=LogisticRegression(max_iter=1000))
from tests.unit.test_reassignment import CHEAP, CHEAP_BINARY
def ref(res, law=CHEAP, **kw):
    kw.setdefault("n_replicates", 12)
    return lambda: refute(res, estimand=next(iter(res.estimates)), tests=("reassignment",), reassignment=law, **kw)
def show(label, fn, cls, code, rm=None):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); fn()
        print(f"[MISMATCH] {label}: NO EXCEPTION"); return
    except Exception as e:
        rf = getattr(e,'refusal',None)
        ok = type(e).__name__==cls and rf is not None and str(rf.reason)==code and (rm is None or rf.roadmap==rm)
        print(f"[{'TIED' if ok else 'MISMATCH'}] {label}: {type(e).__name__} {rf and rf.reason} roadmap={rf and rf.roadmap} | {str(e)[:150]!r}")
show("1136 cate on binary", ref(bin_, replace(CHEAP_BINARY, effect="cate")), "CapabilityError","implementation_gap","X130")
# target outside arm means (ey_obs / stratum) - use a missing-outcome natural-course? use proxy as in test
from types import SimpleNamespace
from cleverly.study import ParameterKey
from cleverly.validation._reassignment import reassignment_target, reassignment_refusal
for estimand, stratum in (("ey_obs",None),("ate",("high",))):
    key = ParameterKey(alias="target", estimand=estimand, stratum=stratum)
    proxy = SimpleNamespace(parameter_keys={"target": key}, data=cont.data)
    r = reassignment_target(proxy, "target")
    print("   static (reassignment_target):", estimand, stratum, r.reason, r.roadmap)
# a real fit with ey_obs?
print("--- 1137")
for label, law in (("effect=0.5", replace(CHEAP, effect=0.5)), ("effect=linear", replace(CHEAP, effect="linear")), ("folds=1", replace(CHEAP, folds=1)), ("propensity+library", replace(CHEAP, propensity=LogisticRegression())), ("library 'yours'", replace(CHEAP, library=(("yours", LogisticRegression()),))), ("library no predict_proba", replace(CHEAP, library=(("ols", LinearRegression()),)))):
    show("1137 "+label, ref(cont, law), "CapabilityError","invalid_declaration")
show("1137 draws<10", ref(cont, CHEAP, n_replicates=5), "CapabilityError","invalid_declaration")
class Bands(EquivalenceBands): pass
show("1137 bands subclass", ref(cont, CHEAP, outcome_bands=Bands()), "CapabilityError","invalid_declaration")
show("1137 bands not EquivalenceBands", ref(cont, CHEAP, outcome_bands="x"), "CapabilityError","invalid_declaration")
fb = make_binary_outcome(n=200, seed=2)[0]; fb.loc[fb["A"]==1,"Y"]=1
fbit = t._fit(fb, outcome_learner=LogisticRegression(max_iter=1000))
show("1137 binary ref arm mean 1", lambda: CHEAP_BINARY.fit(fbit, seed=1), "CapabilityError","invalid_declaration")
show("1137 binary ref arm mean 1 via refute", ref(fbit, CHEAP_BINARY), "CapabilityError","invalid_declaration")
bare = replace(cont, parameter_keys={})
show("1137 no identification metadata", ref(bare), "CapabilityError","invalid_declaration")
f2 = t._frame(n=60); f2.loc[:,"A"]=0; f2.loc[:3,"A"]=1
fit2 = t._fit(f2)
show("1137 folds > smaller arm rows", ref(fit2), "CapabilityError","invalid_declaration")
show("1137 folds(10) > smaller arm rows (4)", ref(fit2, replace(CHEAP, folds=10)), "CapabilityError","invalid_declaration")
# count family, outcome neither continuous nor binary: try a real poisson TMLE fit
try:
    from cleverly.estimators import TMLE
    rng = np.random.default_rng(0); n=300
    w = rng.normal(size=n); a = (rng.random(n) < 1/(1+np.exp(-0.5*w))).astype(int); y = rng.poisson(np.exp(0.2+0.3*a+0.2*w))
    from cleverly.data import CausalData
    import inspect
    from cleverly.learners import GLM
    res = TMLE(outcome_learner=GLM(family="poisson") if True else None, treatment_learner=LogisticRegression(), cross_fit=False, simultaneous=False, random_state=0).fit(pd.DataFrame({"W":w,"A":a,"Y":y}), outcome="Y", treatment="A", covariates=["W"], family="poisson").single() if False else None
except Exception as e:
    print("count fit build failed", type(e).__name__, str(e)[:200])
cnt = replace(cont, data=replace(cont.data, family="poisson"))
show("1136 count family (state-edited family='poisson')", ref(cnt), "CapabilityError","implementation_gap","X130")
from cleverly.estimators import TMLE
from cleverly.datasets import make_linear_ate
try:
    fr,_ = make_linear_ate(n=300, seed=1)
    r = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, estimands=("ate","ey_obs"), simultaneous=False, random_state=0).fit(fr, outcome="Y", treatment="A").single()
    show("1136 target ey_obs (real fit)", lambda: refute(r, estimand="ey_obs", tests=("reassignment",), reassignment=CHEAP, n_replicates=12), "CapabilityError","implementation_gap","X130")
except Exception as e: print("ey_obs fit failed", type(e).__name__, str(e)[:200])
