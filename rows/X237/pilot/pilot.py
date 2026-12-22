"""X237 pilot: in-sample ATE by design width. Usage: pilot.py OUT REPS CELL..."""
import os, sys, json, time, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.special import expit
from scipy.stats import norm
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import Ridge, LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
# law, n, p, outcome learner, g learner
CELLS={}
def cell(law,n,p,q,g): CELLS[f"{law}-n{n}-p{p}-{q}-{g}"]=(law,n,p,q,g)
for p in (5,25,125,250): cell("bounded",500,p,"ols","prior")
for p in (25,125,250): cell("bounded",500,p,"ridge","prior")
for p in (5,25,125): cell("bounded",500,p,"ols","logit")
for p in (5,25,50,125): cell("binary",500,p,"logit","prior")
for p in (5,25,50): cell("binary",500,p,"logit","logit")
for n,p in ((1000,25),(2000,25),(2000,100),(2000,500)): cell("bounded",n,p,"ols","logit")
for n,p in ((1000,25),(2000,25),(2000,100)): cell("binary",n,p,"logit","logit")
cell("gauss",500,250,"ridge","prior"); cell("gauss",500,25,"ridge","prior")
_z,_w=np.polynomial.hermite_e.hermegauss(80); _w=_w/_w.sum()
TB=float((_w*(expit(-.5+_z+.6)-expit(-.5+_z))).sum())
def draw(name,i):
    law,n,p,q,g=CELLS[name]
    rng=np.random.default_rng([20261222,237,sorted(CELLS).index(name),i])
    a=rng.binomial(1,.5,n)
    if law=="gauss":
        x=rng.normal(size=(n,p))*(25/(25+np.arange(p))); y=x[:,0]+.25*a+rng.normal(size=n); t=.25; b=None
    elif law=="bounded":   # isotropic uniform design, uniform error, true bounds declared
        x=rng.uniform(-1,1,(n,p)); y=x[:,0]+.25*a+rng.uniform(-1.5,1.5,n); t=.25; b=(-2.5,2.75)
    else:
        x=rng.normal(size=(n,p)); y=(rng.random(n)<expit(-.5+x[:,0]+.6*a)).astype(int); t=TB; b=None
    Q={"ols":LinearRegression(),"ridge":Ridge(alpha=(n/500)**.75),"logit":LogisticRegression(max_iter=2000)}[q]
    G=DummyClassifier(strategy="prior") if g=="prior" else LogisticRegression(max_iter=2000)
    return x,a,y,t,b,Q,G
def one(arg):
    name,i=arg; x,a,y,t,b,Q,G=draw(name,i)
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(x.shape[1])]); cov=list(f); f["A"]=a; f["Y"]=y
    r=dict(cell=name,i=i)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            e=TMLE(outcome_learner=Q,treatment_learner=G,estimands=("ate",),reference=0,random_state=i,
                   simultaneous=False,cross_fit=False,n_jobs=1,**({"q_bounds":b} if b else {})).fit(
                   f,outcome="Y",treatment="A",covariates=cov).single()["ate"]
            r.update(err=e.psi-t,se=e.std_error,lab=e.support.label,row=e.support.row,st=e.inference,
                     hit=bool(e.ci[0]<=t<=e.ci[1]) if e.supplies_inference else None)
            if i==0: r["reason"]=e.support.reason
        except Exception as x_: r["fail"]=f"{type(x_).__name__}: {x_}"[:300]
    return r
def summary(rows):
    d=pd.DataFrame(rows)
    for c,g in d.groupby("cell",sort=False):
        ok=g[g.err.notna()] if "err" in g else g.iloc[:0]
        if not len(ok): print(c,"ALL FAILED",g.iloc[0].get("fail")); continue
        h=ok.hit.dropna().astype(float); law,n,p,*_=CELLS[c]
        print(f"{c:34s} m={len(ok)} p/n={p/n:.3f} cover={h.mean():.3f}({np.sqrt(h.mean()*(1-h.mean())/max(len(h),1)):.3f}) "
              f"SE/SD={np.sqrt((ok.se**2).mean())/ok.err.std():.3f} bias/SD={ok.err.mean()/ok.err.std():+.2f} "
              f"supported={(ok.lab=='supported').mean():.2f} {ok.row.iloc[0]} {dict(ok.st.value_counts())} fail={len(g)-len(ok)}")
if __name__=="__main__":
    out,m=sys.argv[1],int(sys.argv[2]); names=[c for c in CELLS if not sys.argv[3:] or c in sys.argv[3:]]
    t0=time.time()
    with ProcessPoolExecutor(4) as ex: rows=list(ex.map(one,[(c,i) for c in names for i in range(m)],chunksize=5))
    with open(out,"w") as fh: fh.writelines(json.dumps(r)+"\n" for r in rows)
    summary(rows); print("seconds",time.time()-t0)
