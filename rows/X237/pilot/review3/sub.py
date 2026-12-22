"""Treatment shares vary by site, but too little for the gate. Usage: sub.py REPS"""
import os,sys,json,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.inference.cluster import _arms_vary_by_cluster
# J, b, cluster-level covariates, half-width of site shares, mechanism
C={"J100-b20-p39-w.12-prior":(100,20,39,.12,0),"J100-b20-p39-w.12-glm":(100,20,39,.12,1),"J50-b20-p19-w.15-prior":(50,20,19,.15,0),"J100-b20-p39-w0-prior":(100,20,39,0,0)}
def one(a):
    nm,i=a; J,b,p,h,m=C[nm]; rng=np.random.default_rng([20261222,2373,list(C).index(nm),i]); ids=np.repeat(np.arange(J),b); n=J*b
    x=rng.normal(size=(J,p))[ids]; A=(rng.random(n)<rng.uniform(.5-h,.5+h,J)[ids]).astype(int)
    y=(rng.random(n)<rng.uniform(.05,.85,J)[ids]+.05*A).astype(int)
    fire=bool(_arms_vary_by_cluster([A==0,A==1],ids,np.full(J,float(b))))
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=A; f["Y"]=y; f["g"]=ids
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        e=TMLE(outcome_learner=GLM(),treatment_learner=GLM() if m else DummyClassifier(strategy="prior"),estimands=("ate",),reference=0,random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov,id="g").single()["ate"]
    return fire,e.psi-.05,e.std_error,bool(e.ci[0]<=.05<=e.ci[1]),e.support.label
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for c in C:
            r=pd.DataFrame(list(ex.map(one,[(c,i) for i in range(int(sys.argv[1]))],chunksize=8)),columns=["fire","err","se","hit","lab"])
            for t,d in (("all",r),("gate silent",r[~r.fire]),("gate silent & supported",r[(~r.fire)&(r.lab=="supported")])):
                if len(d)>20: print(c,"d/n",(C[c][2]+1)/(C[c][0]*C[c][1]),t,len(d),"fire",r.fire.mean().round(3),"cover",d.hit.mean().round(3),"mcse",np.sqrt(d.hit.mean()*(1-d.hit.mean())/len(d)).round(4),"SE/SD",(d.se.mean()/d.err.std()).round(3),flush=True)
