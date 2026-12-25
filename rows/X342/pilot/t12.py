import sys,warnings; warnings.simplefilter('ignore')
sys.path.insert(0,'.')
import numpy as np, collections
from tests.studies import _design_width_law as L
from cleverly.estimators import TMLE
from cleverly.learners import GLM
def draw(J,share,s,m=20,p=2):
    r=np.random.default_rng(s); c=np.repeat(np.arange(J),m); n=c.size
    w=r.normal(size=(J,p))[c]
    ps=(r.uniform(*share,J))[c]; a=(r.random(n)<ps).astype(int)
    u0=r.uniform(.1,.7,J)[c];u1=r.uniform(.2,.8,J)[c]
    f=L._covariate_frame(w);f["A"]=a;f["Y"]=(r.random(n)<np.where(a==1,u1,u0)).astype(float);f["cluster"]=c
    return f
def fit(f,p=2,est=("ate","ey1","ey0","rr","or")):
    d=L.Design("whole",1,p,p+1,"logistic","logit")
    return TMLE(outcome_learner=L.outcome_learner(d),treatment_learner=GLM(),cross_fit=False,simultaneous=False,random_state=0,n_jobs=1,estimands=est,reference=0).fit(f,outcome="Y",treatment="A",covariates=[f"W{i}" for i in range(p)],id="cluster").single()
if __name__=="__main__":
  for share in ((.1,.9),(.25,.75)):
    for J in (40,44,48,50,55,60,70,78,80):
        c=collections.Counter()
        for s in range(6):
            r=fit(draw(J,share,s)); a=r["ate"]
            row=a.support.row
            c[(row,a.support.label[:3],r["rr"].support.label[:3],r["or"].support.label[:3],r["ey0"].support.label[:3])]+=1
        print(share,J,dict(c), '' if row else a.support.reason[:260],flush=True)
