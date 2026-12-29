"""Pilot of the several-node cells that plan rev 16 adds to the correlated-contrast study, through the package.

    python flag_cells.py run OUT.csv LAW N [START]       (from the root of a checkout of the build, one thread a process)
    python flag_cells.py read OUT.csv... [--F 1.3]

Two stochastic plans with known densities share the rows of a randomized trial with two or three treatment nodes. The
risk of each path is a table. The laws are laws of `flag_search.py fix`. Root seed 3340017, no study's stream. `se_wide`
is the SE when every reach is 1.25 times as large: the mutation that the limit on the share of flagged fits must catch."""
import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,".")
from itertools import product
from dataclasses import replace
from pathlib import Path
import numpy as np,pandas as pd
LAWS={ # chance of treatment, first plan, second plan, risk by path (first node varies slowest)
 "half_a":([.3,.2],[.3,.3],[.7,.5],[.007,.004,.001,.006]),
 "half_b":([.2,.2],[.4,.5],[.1,.3],[.001,.001,.007,.007]),
 "none_a":([.7,.7,.7],[.7,.6,.9],[.3,.7,.4],[.005,.164,.004,.018,.001,.031,.039,.03]),
 "none_b":([.7,.3,.2],[.1,.5,.7],[.2,.8,.6],[.011,.038,.027,.024,.022,.351,.004,.001])}
def truth(p,risk): return sum(r*np.prod([u if a else 1-u for a,u in zip(path,p)]) for path,r in zip(product((0,1),repeat=len(p)),risk))
def one(law,rep,n=3000):
    from sklearn.dummy import DummyClassifier
    from cleverly.interventions import Stochastic
    from cleverly.longitudinal import LTMLE,DynamicRegimen
    from sklearn.linear_model import LinearRegression,LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures
    g,p1,p0,risk=LAWS[law];k=len(g);rng=np.random.default_rng([3340017,sum(map(ord,law)),rep])
    a=rng.binomial(1,g,(n,k));q=np.array(risk)[a@(2**np.arange(k)[::-1])];cols=[f"A{j+1}" for j in range(k)]
    d=pd.DataFrame(a,columns=cols).assign(W=rng.normal(size=n),Y=rng.binomial(1,q))
    def plan(name,p): return DynamicRegimen(name,tuple(Stochastic(lambda h,u=u:np.tile([1-u,u],(len(h),1)),f"{name}{j}",density_kind="known") for j,u in enumerate(p)),rule_kind="known")
    poly=lambda m:make_pipeline(PolynomialFeatures(k,interaction_only=True,include_bias=False),m)
    fit=LTMLE({"one":plan("one",p1),"zero":plan("zero",p0)},reference="zero",n_folds=1,simultaneous=False,random_state=0,outcome_learner=poly(LogisticRegression(C=1e6,max_iter=500)),pseudo_learner=poly(LinearRegression()),treatment_learner=DummyClassifier()).fit(d,outcome="Y",treatment=cols,baseline=("W",),time_varying=((),)*k)
    e=next(v for key,v in fit.estimates.items() if key.startswith("ate"));t=truth(p1,risk)-truth(p0,risk)
    bare=replace(e);object.__setattr__(bare,"_added",0.0);x,y=bare.ci;lo,hi=e.ci
    from cleverly.inference import _hidden as h
    keep=h.hazard_bound;h.hazard_bound=lambda *a,**k:np.minimum(1.25*keep(*a,**k),1.0);wide=h.hidden_variance(*(c._record for c in e.components),e.alpha);h.hazard_bound=keep
    return [dict(cell=law,rep=rep,name="difference",estimate=e.psi,truth=t,se=bare.std_error,se_built=e.std_error,se_wide=float(np.sqrt(e.variance+wide)),scale=e.interval_scale,bare=int(x<=t<=y),built=int(lo<=t<=hi),low=int(t<x),high=int(t>y),length=y-x,length_built=hi-lo,label=e.support.label)]
if __name__=="__main__":
    a=sys.argv
    if a[1]=="read":
        sys.path.insert(0,str(Path(__file__).parent));from flag_probe import read
        read([p for p in a[2:] if p.endswith(".csv")],float(a[a.index("--F")+1]) if "--F" in a else 1.3)
    else:
        out,law,m=Path(a[2]),a[3],int(a[4]);start=int(a[5]) if len(a)>5 else 0
        for r in range(start,start+m): pd.DataFrame(one(law,r)).to_csv(out,mode="a",header=not out.exists(),index=False)
