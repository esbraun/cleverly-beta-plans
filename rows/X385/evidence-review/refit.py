import numpy as np, pandas as pd, warnings
from dataclasses import replace
from cleverly.estimators import TMLE
from cleverly.interventions import Rule, Static
from cleverly.learners import GLM
warnings.filterwarnings("ignore")
g=np.random.default_rng(387)
n=800
w=g.random(n)
a=g.integers(2,size=n)
on=(a==1)&(w>.6)
y=np.where(on,0.,g.normal(size=n))
y[np.flatnonzero(on)[0]]=2
f=pd.DataFrame(dict(A=a,W=w,Y=y,id=np.arange(n)%16))
old=TMLE._estimates_for
def check(self,data,*args,**kw):
    out=old(self,data,*args,**kw)
    if mode and (mode==1 or data.n==n):
        hot=(data.treatment==1)&(np.asarray(data.covariates)[:,0]>.6)
        if np.ptp(data.outcome[hot])==0:
            k="ey_regime[r]"
            print("flat",data.n,hot.sum())
            out[k]=replace(out[k],inference="constant_arm_cell_plugin")
    return out
TMLE._estimates_for=check
for mode in range(3):
    r=TMLE(interventions=[Rule(lambda h:1.*(h["W"]>.6),name="r",rule_kind="known"),Static(0)],
        cluster_variance="jackknife",cross_fit=True,n_folds=4,outcome_learner=GLM(),
        treatment_learner=GLM(),q_bounds=(-6,6),random_state=0).fit(
        f,outcome="Y",treatment="A",covariates=["W"],id="id").single()
    e=r.estimates["ey_regime[r]"]
    print(mode,e.inference,e.supplies_inference,round(e.psi,5),round(e.plugin_std_error,5),e.jackknife.failed_refits)
