import sys,os; sys.path.insert(0,"/tmp/x237-review2")
import pilot2, warnings, time
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from cleverly.estimators import TMLE
from cleverly.learners import GLM
C={"whole-J100-p20":(100,20,"whole"),"onemixed-J100-p20":(100,20,"one"),"p95-J100-p20":(100,20,"p95"),"onemixed-J100-p30":(100,30,"one")}
def one(arg):
    name,i=arg; J,p,k=C[name]; rng=np.random.default_rng([20261222,981,i]); ids=np.repeat(np.arange(J),20); n=J*20
    x=rng.normal(size=(J,p))[ids]; z=rng.permutation(J)%2; a=z[ids].copy()
    if k=="one": a[:10]=1; a[10:20]=0
    if k=="p95": flip=rng.random(n)<.05; a=np.where(flip,1-a,a)
    y=(rng.random(n)<rng.uniform(.15,.65,J)[ids]+.10*a).astype(int)
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=a; f["Y"]=y; f["g"]=ids; r=dict(cell=name,i=i,n=J,p=p)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            e=TMLE(outcome_learner=GLM(),treatment_learner=GLM(),estimands=("ate",),reference=0,random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov,id="g").single()["ate"]
            r.update(err=e.psi-.10,se=e.std_error,lab=e.support.label,row=e.support.row,st=e.inference,hit=bool(e.ci[0]<=.10<=e.ci[1]) if e.supplies_inference else None)
        except Exception as q: r["fail"]=repr(q)[:200]
    return r
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for c in C:
            t=time.time(); rows=list(ex.map(one,[(c,i) for i in range(1500)],chunksize=8)); pilot2.summary(rows)
            d=pd.DataFrame(rows); s=d[d.lab=="supported"]; print("   among supported",round(s.hit.astype(float).mean(),3),len(s),f"{time.time()-t:.0f}s",flush=True)
