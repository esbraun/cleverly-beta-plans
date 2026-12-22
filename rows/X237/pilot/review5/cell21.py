"""Cells 20 and 21 as rev 5 declares them: cluster-varying effect, and site treatment probabilities. cell21.py REPS"""
import os,sys,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
def one(a):
    how,i=a; J,m,p=100,20,19; r=np.random.default_rng([20261222,2379,how=="site",i]); ids=np.repeat(np.arange(J),m); n=J*m
    x=r.normal(size=(J,p))[ids]; pi=r.uniform(.38,.62,J)[ids] if how=="site" else np.full(n,.5)
    A=(r.random(n)<pi).astype(int); q0,q1=r.uniform(.1,.7,J)[ids],r.uniform(.2,.8,J)[ids]; Y=(r.random(n)<np.where(A==1,q1,q0)).astype(int)
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=A; f["Y"]=Y; f["g"]=ids
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        e=TMLE(outcome_learner=GLM(),treatment_learner=GLM(),estimands=("ate",),reference=0,random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov,id="g").single()["ate"]
    return dict(fire=bool(gate([A==0,A==1],ids,np.full(J,20.))),err=e.psi-.1,se=e.std_error,hit=e.ci[0]<=.1<=e.ci[1],lab=e.support.label)
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex:
        for how in ("row","site"):
            d=pd.DataFrame(list(ex.map(one,[(how,i) for i in range(int(sys.argv[1]))],chunksize=16))); g=d[~d.fire]
            h=g.hit.mean(); print(how,"fires %.3f"%d.fire.mean(),"silent m",len(g),"cover %.3f (%.3f) SE/SD %.3f bias/SD %+.2f supported %.4f"%(h,(h*(1-h)/len(g))**.5,np.sqrt((g.se**2).mean())/g.err.std(),g.err.mean()/g.err.std(),(g.lab=="supported").mean()),flush=True)
