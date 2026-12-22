"""Products of A and one cluster-level covariate, clusters of 20 treated whole. products.py REPS"""
import os,sys,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from cleverly.estimators import TMLE
from cleverly.learners import GLM
def one(a):
    J,q,i=a; g=np.random.default_rng([20261222,2380,J,i]); ids=np.repeat(np.arange(J),20); x=g.normal(size=J)[ids]; A=(g.permutation(J)%2)[ids]
    Y=(g.random(len(ids))<g.uniform(.15,.65,J)[ids]+.1*A).astype(int); f=pd.DataFrame(dict(W=x,A=A,Y=Y,g=ids))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        e=TMLE(outcome_learner=GLM(interactions=q),treatment_learner=GLM(),estimands=("ate",),reference=0,random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=["W"],id="g").single()["ate"]
    return dict(err=e.psi-.1,se=e.std_error,hit=e.ci[0]<=.1<=e.ci[1],lab=e.support.label)
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex:
        for J in (40,):
            for q in (1,2):
                d=pd.DataFrame(list(ex.map(one,[(J,q,i) for i in range(int(sys.argv[1]))],chunksize=16))); h=d.hit.mean()
                print(J,"clusters, interactions",q,"cover %.3f (%.3f) SE/SD %.3f supported %.3f"%(h,(h*(1-h)/len(d))**.5,np.sqrt((d.se**2).mean())/d.err.std(),(d.lab=="supported").mean()),flush=True)
