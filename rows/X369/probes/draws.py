"""Refits given several splits, on main and with note.patch. python draws.py"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.learners.crossfit import Folds
calls=[0]
def step(f):
    calls[0]+=1; k=int(f.Y[f.A==1].mean()>f.Y[f.A==0].mean())
    return ModifiedPolicy(str(k),apply=lambda a,h:np.full(len(a),float(k)),policy_kind="known")
rng=np.random.default_rng(1); J=20; n=J*8
d=pd.DataFrame(dict(id=np.repeat(np.arange(J),8),W=rng.normal(size=n),A=rng.integers(2,size=n),Y=rng.normal(size=n)))
f=lambda s: Folds(np.random.default_rng(s).permutation(np.arange(J)%4).repeat(8),4)
for tag,node in (("fitted",FittedPolicy("p",fit=step,target="fold_average")),("static",1)):
  for v in ("jackknife","influence_curve"):
    m=LTMLE([DynamicRegimen("q",(node,))],outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=4,q_bounds=(-9.,9.),random_state=0,simultaneous=False,cluster_variance=v)
    r=m.fit(d,outcome="Y",baseline=["W"],treatment=["A"],id="id")
    for what,kw in (("one a",dict(frozen_folds=(f(1),))),("one b",dict(frozen_folds=(f(2),))),("one c",dict(frozen_folds=(f(3),))),("three folds",dict(frozen_folds=(f(1),f(2),f(3)))),("two seeds",dict(frozen_seeds=(1,2)))):
        try:
            x=m.refit(r.data,**kw); e=next(iter(x.estimates.values())); print(tag,v,what,len(x.repeats),round(e.psi,5),round(e.std_error,5),str(e.support)[:90] if what=="one a" else "")
        except Exception as err: print(tag,v,what,type(err).__name__,str(err)[:120])
