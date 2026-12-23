"""X237 pilot 2: which scale of width governs. Usage: pilot2.py OUT REPS CELL..."""
import os, sys, json, time, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LassoCV, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
Z,W_=np.polynomial.hermite_e.hermegauss(80); W_=W_/W_.sum()
LR=lambda: LogisticRegression(max_iter=3000)
PR=lambda: DummyClassifier(strategy="prior")
C={}
for n,p in ((400,10),(1000,25),(4000,100),(8000,200),(1000,50),(4000,200),(2000,25),(8000,100)): C[f"conf-n{n}-p{p}"]=("conf",n,p)
for n,p in ((1000,25),(4000,100),(1000,50),(4000,200),(1000,100)): C[f"rct-n{n}-p{p}"]=("rct",n,p)
for n,p in ((2000,10),(2000,25),(2000,50),(4000,50)): C[f"rare-n{n}-p{p}"]=("rare",n,p)
for n,p in ((1000,25),(1000,50)): C[f"byarm-n{n}-p{p}"]=("byarm",n,p)
C["poly-n500-p9"]=("poly",500,9); C["poly-n2000-p9"]=("poly",2000,9)
C["lasso-n500-p250"]=("lasso",500,250)
for J,p in ((50,25),(50,50)): C[f"clrow-J{J}-p{p}"]=("clrow",J,p)      # row-level covariates, row-randomized
for J,p in ((50,2),(50,5),(50,10),(50,25),(100,5)): C[f"clcov-J{J}-p{p}"]=("clcov",J,p)  # cluster-level covariates, row-randomized
for J,p in ((60,2),(60,5),(60,10)): C[f"clarm-J{J}-p{p}"]=("clarm",J,p)  # cluster-level covariates, cluster-randomized
def one(arg):
    name,i=arg; kind,n,p=C[name]
    rng=np.random.default_rng([20261222,2372,list(C).index(name),i])
    ids=None; kw={}; Q,G=LR(),PR()
    if kind.startswith("cl"):
        J,m=n,20; ids=np.repeat(np.arange(J),m); n=J*m
        x=rng.normal(size=(n,p)) if kind=="clrow" else rng.normal(size=(J,p))[ids]
        a=(rng.permutation(J)%2)[ids] if kind=="clarm" else rng.binomial(1,.5,n)
        # beta-binomial cluster risk, no covariate signal; effect .10 on the risk scale
        u=rng.uniform(.15,.65,J)[ids]; y=(rng.random(n)<u+.10*a).astype(int); t=.10
    else:
        x=rng.normal(size=(n,p)); s=x.sum(1)/np.sqrt(p)
        if kind=="conf":
            a=(rng.random(n)<expit(.7*s)).astype(int); y=(rng.random(n)<expit(-.5+s+.6*a)).astype(int); G=LR()
            t=float((W_*(expit(.1+Z)-expit(-.5+Z))).sum())
        elif kind=="rare":
            a=rng.binomial(1,.5,n); y=(rng.random(n)<expit(-3.3+.5*s+.6*a)).astype(int)
            t=float((W_*(expit(-2.7+.5*Z)-expit(-3.3+.5*Z))).sum())
        elif kind=="lasso":
            a=rng.binomial(1,.5,n); y=x[:,0]+.25*a+rng.normal(size=n); t=.25; Q=LassoCV(cv=5)
        else:
            a=rng.binomial(1,.5,n); y=(rng.random(n)<expit(-.5+s+.6*a)).astype(int)
            t=float((W_*(expit(.1+Z)-expit(-.5+Z))).sum())
            if kind=="byarm": kw["outcome_by_arm"]=True
            if kind=="poly": Q=make_pipeline(PolynomialFeatures(2,include_bias=False),LR())
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=a; f["Y"]=y
    fk={}
    if ids is not None: f["g"]=ids; fk["id"]="g"
    r=dict(cell=name,i=i,n=n,p=p)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            e=TMLE(outcome_learner=Q,treatment_learner=G,estimands=("ate",),reference=0,random_state=i,
                   simultaneous=False,cross_fit=False,n_jobs=1,**kw).fit(f,outcome="Y",treatment="A",covariates=cov,**fk).single()["ate"]
            r.update(err=e.psi-t,se=e.std_error,lab=e.support.label,row=e.support.row,st=e.inference,
                     hit=bool(e.ci[0]<=t<=e.ci[1]) if e.supplies_inference else None)
        except Exception as x_: r["fail"]=f"{type(x_).__name__}: {x_}"[:300]
    return r
def summary(rows):
    d=pd.DataFrame(rows)
    for c,g in d.groupby("cell",sort=False):
        ok=g[g.err.notna()] if "err" in g else g.iloc[:0]
        if not len(ok): print(c,"ALL FAILED",g.iloc[0].get("fail")); continue
        h=ok.hit.dropna().astype(float)
        print(f"{c:18s} m={len(ok)} p/n={g.p.iloc[0]/g.n.iloc[0]:.4f} cover={h.mean():.3f}({np.sqrt(h.mean()*(1-h.mean())/max(len(h),1)):.3f}) "
              f"SE/SD={np.sqrt((ok.se**2).mean())/ok.err.std():.3f} bias/SD={ok.err.mean()/ok.err.std():+.2f} "
              f"supported={(ok.lab=='supported').mean():.2f} {ok.row.iloc[0]} {dict((k,int(v)) for k,v in ok.st.value_counts().items())} fail={len(g)-len(ok)}",flush=True)
if __name__=="__main__":
    out,m=sys.argv[1],int(sys.argv[2]); names=[c for c in C if not sys.argv[3:] or c in sys.argv[3:]]; t0=time.time()
    with open(out,"w") as fh, ProcessPoolExecutor(4) as ex:
        for c in names:
            t1=time.time(); rows=list(ex.map(one,[(c,i) for i in range(m)],chunksize=4))
            fh.writelines(json.dumps(r)+"\n" for r in rows); fh.flush(); summary(rows); print(f"   {time.time()-t1:.0f}s",flush=True)
