"""X237 pilot 4: missing outcomes and LTMLE. Usage: pilot4.py OUT REPS CELL..."""
import os, sys, json, time, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE
import pilot2
Z,W_,LR=pilot2.Z,pilot2.W_,pilot2.LR
C={"mar-n1000-p20":("mar",1000,20),"mar-n1000-p100":("mar",1000,100),"lt-n1000-p5":("lt",1000,5),"lt-n1000-p25":("lt",1000,25),"lt-n1000-p100":("lt",1000,100)}
def one(arg):
    name,i=arg; kind,n,p=C[name]; rng=np.random.default_rng([20261222,2374,list(C).index(name),i])
    x=rng.normal(size=(n,p)); s=x.sum(1)/np.sqrt(p); a=rng.binomial(1,.5,n); prior=DummyClassifier(strategy="prior")
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); r=dict(cell=name,i=i,n=n,p=p)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            if kind=="mar":
                y=(rng.random(n)<expit(-.5+s+.6*a)).astype(float); t=float((W_*(expit(.1+Z)-expit(-.5+Z))).sum())
                o=(rng.random(n)<.6).astype(int); y[o==0]=np.nan; f["A"]=a; f["Y"]=y; f["D"]=o
                e=TMLE(outcome_learner=LR(),treatment_learner=prior,missingness_learner=prior,estimands=("ate",),reference=0,random_state=i,
                   simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov,delta="D").single()["ate"]
            else:
                a2=rng.binomial(1,.5,n); y=(rng.random(n)<expit(-.5+s+.4*(a+a2))).astype(int); t=float((W_*(expit(.3+Z)-expit(-.5+Z))).sum())
                f["A1"]=a; f["A2"]=a2; f["Y"]=y
                res=LTMLE({"always":(1,1),"never":(0,0)},reference="never",outcome_learner=LR(),pseudo_learner=__import__("cleverly.learners",fromlist=["GLM"]).GLM(),
                   treatment_learner=prior,n_folds=1,simultaneous=False,random_state=i).fit(f,outcome="Y",treatment=["A1","A2"],baseline=cov,time_varying=[[],[]])
                k=[q for q in res.estimates if q.startswith(("ate","diff","contrast"))]
                if not k: raise KeyError(str(list(res.estimates)))
                e=res.estimates[k[0]]
            r.update(err=e.psi-t,se=e.std_error,lab=e.support.label,row=e.support.row,st=e.inference,
                     hit=bool(e.ci[0]<=t<=e.ci[1]) if e.supplies_inference else None)
        except Exception as x_: r["fail"]=f"{type(x_).__name__}: {x_}"[:400]
    return r
if __name__=="__main__":
    out,m=sys.argv[1],int(sys.argv[2]); names=[c for c in C if not sys.argv[3:] or c in sys.argv[3:]]
    with open(out,"w") as fh, ProcessPoolExecutor(4) as ex:
        for c in names:
            t1=time.time(); rows=list(ex.map(one,[(c,i) for i in range(m)],chunksize=4))
            fh.writelines(json.dumps(r)+"\n" for r in rows); fh.flush(); pilot2.summary(rows); print(f"   {time.time()-t1:.0f}s",flush=True)
