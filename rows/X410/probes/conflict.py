"""A common weight conversion can produce the exact genuine-tie input."""
from itertools import product
import warnings
import numpy as np
import pandas as pd
from cleverly.longitudinal import LTMLE
from tests.discrete_law_longitudinal import CellMeans
import cleverly.inference.node_variance as nv

def cohort():
    rows = []
    for x,t in product(range(2),repeat=2):
        for i in range(128 if t else 120):
            event = i >= 98
            follow = i < 64
            rows.append((x,t,np.nan if event else int(follow),float(event),
                         float(event or (not t and i<8)), .3 if follow else .1+.2))
    return pd.DataFrame(rows,columns="W A B Y1 Y2 wt".split())

def risk(d, model):
    kw = dict(pseudo_learner=CellMeans()) if model=="iterated_mean" else {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = LTMLE({"a":1,"b":0}, reference="b", horizons=[2], n_folds=1,
                  random_state=31, simultaneous=False, survival_model=model,
                  outcome_learner=CellMeans(), treatment_learner=CellMeans(), **kw
                  ).fit(d, outcome=["Y1","Y2"], treatment=["A","B"],
                        baseline=["W"], weights="wt")
    return r["risk_regimen[a @ t=2]"]

from cleverly.interventions import Stochastic
from cleverly.longitudinal import DynamicRegimen

def propensity(w):
    return np.where(np.asarray(w)==1,105/1024,1/4)

def policy(history):
    q = (1301/512)*propensity(history["W"])
    return np.column_stack((1-q,q))

def exact(scale):
    i = np.arange(896)
    w = (i>=768).astype(float)
    a = (i<192).astype(float)
    d = pd.DataFrame(dict(W=w,A=a,Y=((a==0)&(i%5==0)).astype(float),wt=scale))
    plan = DynamicRegimen("a",(Stochastic(policy,"draw",density_kind="known"),))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = LTMLE({"a":plan,"b":0},reference="b",horizons=[1],n_folds=1,
                  random_state=10410779,simultaneous=False,survival_model="hazard",
                  outcome_learner=CellMeans()).fit(
            d,outcome=["Y"],treatment=["A"],baseline=["W"],weights="wt",
            treatment_probabilities=propensity(w)[:,None])
    return r["risk_regimen[a @ t=1]"]

base = nv.cell_reach
def trace(u,o,m,c,**kw):
    read = (m>0)|(c>0)
    x = np.unique(o[read])
    value = base(u,o,m,c,**kw)
    calls.append((len(x),len(np.unique(nv._significant(x))),round(value,8)))
    return value

if __name__ == "__main__":
    nv.cell_reach = trace
    for s in (1.,.1,.3):
        calls = []
        e = exact(s)
        print("dyadic",s,e.psi,e.std_error,e.ci,calls)
    for model in ("iterated_mean","hazard"):
        for s in (1.,3.,.21):
            d = cohort()
            d.wt *= s
            if s == .21:
                assert np.array_equal(d.wt,np.full(len(d),.063))
            for seed in (None,1041002,1041003):
                calls = []
                frame = d if seed is None else d.sample(frac=1,random_state=seed).reset_index(drop=True)
                e = risk(frame,model)
                print(model,s,seed,d.wt.nunique(),round(e.psi,9),round(e.std_error,9),calls)
