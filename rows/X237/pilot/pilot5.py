"""X237 pilot 5: the amended count, at its limit. Usage: pilot5.py OUT REPS CELL..."""
import os, sys, json, time, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.learners.parametric import ParametricOutcome
import pilot2
C={"clarm-J40-p2":("cl",40,2,0),"clarm-J100-p1":("cl",100,1,0),"clarm-J200-p3":("cl",200,3,0),"clarm-J200-p19":("cl",200,19,0),
   "prod-n4000-pa05-p3":("prod",4000,3,.05),"prod-n4000-pa10-p7":("prod",4000,7,.10),"prod-n2000-pa50-p19":("prod",2000,19,.5),
   "add-n4000-pa05-p79":("add",4000,79,.05),"het-n1000-p19":("het",1000,19,0),"het-n4000-p79":("het",4000,79,0),
   "mech-n4000-p200":("mech",4000,200,.5)}
def one(arg):
    name,i=arg; kind,n,p,pa=C[name]; rng=np.random.default_rng([20261222,2375,list(C).index(name),i]); fk={}; t=.10
    G=DummyClassifier(strategy="prior"); Q=GLM(); J=n
    if kind=="cl":
        ids=np.repeat(np.arange(J),20); n=J*20; x=rng.normal(size=(J,p))[ids]; a=(rng.permutation(J)%2)[ids]; G=GLM()
        y=(rng.random(n)<rng.uniform(.15,.65,J)[ids]+.10*a).astype(int)
    else:
        x=rng.normal(size=(n,p))
        if kind=="het":   # treatment and error variance both depend on the covariates; g is right
            pr=np.where(x[:,0]>1.,.2,.5); a=(rng.random(n)<pr).astype(int); G=GLM()
            x[:,1]=(x[:,0]>1.); y=.10*a+rng.normal(size=n)*np.exp(.5*x[:,0]); Q=LinearRegression()
        else:
            a=(rng.random(n)<pa).astype(int); y=(rng.random(n)<.35+.10*a).astype(int)
            if kind=="prod": Q=ParametricOutcome(features="arm_interactions")
            if kind=="mech": Q=DummyClassifier(strategy="prior"); G=GLM()
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=a; f["Y"]=y
    if kind=="cl": f["g"]=ids; fk["id"]="g"
    r=dict(cell=name,i=i,n=J,p=p)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            e=TMLE(outcome_learner=Q,treatment_learner=G,estimands=("ate",),reference=0,random_state=i,simultaneous=False,
                   cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov,**fk).single()["ate"]
            r.update(err=e.psi-t,se=e.std_error,lab=e.support.label,row=e.support.row,st=e.inference,
                     hit=bool(e.ci[0]<=t<=e.ci[1]) if e.supplies_inference else None)
        except Exception as z: r["fail"]=f"{type(z).__name__}: {z}"[:300]
    return r
if __name__=="__main__":
    out,m=sys.argv[1],int(sys.argv[2]); names=[c for c in C if not sys.argv[3:] or c in sys.argv[3:]]
    with open(out,"w") as fh, ProcessPoolExecutor(4) as ex:
        for c in names:
            t1=time.time(); rows=list(ex.map(one,[(c,i) for i in range(m)],chunksize=4))
            fh.writelines(json.dumps(r)+"\n" for r in rows); fh.flush(); pilot2.summary(rows); print(f"   {time.time()-t1:.0f}s",flush=True)
