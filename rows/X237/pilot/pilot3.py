"""X237 pilot 3: scope of the width rule. Usage: pilot3.py OUT REPS CELL..."""
import os, sys, json, time, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
import pilot2
Z,W_=pilot2.Z,pilot2.W_; LR=pilot2.LR
C={"cf-n1000-p100":("cf",1000,100),"cf-n1000-p250":("cf",1000,250),
   "mis-n2000-p40":("mis",2000,40),"mis-n8000-p160":("mis",8000,160),"mis-n2000-p200":("mis",2000,200),
   "wt-n1000-p20":("wt",1000,20),"wt-n1000-p50":("wt",1000,50),"wt-n1000-p100":("wt",1000,100),
   "ols-n1000-p20":("ols",1000,20),"ols-n400-p7":("ols",400,7),
   "bin-n1000-p20":("bin",1000,20),"mar-n1000-p100":("mar",1000,100)}
def one(arg):
    name,i=arg; kind,n,p=C[name]; rng=np.random.default_rng([20261222,2373,list(C).index(name),i])
    x=rng.normal(size=(n,p)); s=x.sum(1)/np.sqrt(p); a=rng.binomial(1,.5,n); w=None
    Q,G=LR(),DummyClassifier(strategy="prior"); kw=dict(cross_fit=False); bt=float((W_*(expit(.1+Z)-expit(-.5+Z))).sum())
    if kind=="mis":   # Q omits a square, g is right and confounds
        a=(rng.random(n)<expit(.5*s)).astype(int); G=LR(); e=lambda A,v: expit(-.8+v+.4*(v*v-1)+.6*A)
        y=(rng.random(n)<e(a,s)).astype(int); t=float((W_*(e(1,Z)-e(0,Z))).sum())
    elif kind=="ols": Q=LinearRegression(); y=s+.25*a+rng.normal(size=n); t=.25
    else: y=(rng.random(n)<expit(-.5+s+.6*a)).astype(int); t=bt
    if kind=="cf": kw=dict(cross_fit=True,n_folds=10)
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=a; f["Y"]=y; fk={}
    if kind=="wt": w=np.exp(.8*rng.normal(size=n)); f["w"]=w/w.mean(); fk["weights"]="w"   # Kish n about .53 n
    if kind=="mar":
        o=rng.random(n)<.7; f["Y"]=f["Y"].astype(float); f.loc[~o,"Y"]=np.nan
    r=dict(cell=name,i=i,n=n,p=p)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            e_=TMLE(outcome_learner=Q,treatment_learner=G,estimands=("ate",),reference=0,random_state=i,
                   simultaneous=False,n_jobs=1,**kw).fit(f,outcome="Y",treatment="A",covariates=cov,**fk).single()["ate"]
            r.update(err=e_.psi-t,se=e_.std_error,lab=e_.support.label,row=e_.support.row,st=e_.inference,
                     hit=bool(e_.ci[0]<=t<=e_.ci[1]) if e_.supplies_inference else None)
        except Exception as x_: r["fail"]=f"{type(x_).__name__}: {x_}"[:300]
    return r
if __name__=="__main__":
    out,m=sys.argv[1],int(sys.argv[2]); names=[c for c in C if not sys.argv[3:] or c in sys.argv[3:]]
    with open(out,"w") as fh, ProcessPoolExecutor(4) as ex:
        for c in names:
            t1=time.time(); rows=list(ex.map(one,[(c,i) for i in range(m)],chunksize=4))
            fh.writelines(json.dumps(r)+"\n" for r in rows); fh.flush(); pilot2.summary(rows); print(f"   {time.time()-t1:.0f}s",flush=True)
