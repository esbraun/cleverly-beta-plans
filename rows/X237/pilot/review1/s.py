import os, sys, warnings, time
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly._support import point_key
C={}
# cluster-randomised, cluster-level covariates, 20 rows a cluster; mechanism prior or GLM
for J,p,g in ((60,10,"prior"),(60,10,"glm"),(60,5,"glm"),(100,10,"glm"),(100,20,"glm"),(30,5,"glm")): C[f"clarm-J{J}-p{p}-{g}"]=("clarm",J,p,g)
# rare arm, treatment-by-covariate products in one pooled model
for n,p,pa in ((2000,7,.05),(2000,7,.10),(4000,10,.05),(4000,10,.10)): C[f"inter-n{n}-p{p}-pa{pa}"]=("inter",n,p,pa)
# additive, rare arm control
C["add-n2000-p35-pa0.05"]=("add",2000,35,.05)
# heteroskedastic / sparse dummies OLS and logistic with rare binary columns
C["het-n1000-p19"]=("het",1000,19,.5)
C["het-n4000-p79"]=("het",4000,79,.5)
def one(arg):
    name,i=arg; kind,n,p,o=C[name]; rng=np.random.default_rng([99,list(C).index(name),i]); ids=None; kw={}; fk={}
    Q=GLM(); G=DummyClassifier(strategy="prior"); t=.10
    if kind=="clarm":
        J=n; ids=np.repeat(np.arange(J),20); n=J*20; x=rng.normal(size=(J,p))[ids]; a=(rng.permutation(J)%2)[ids]
        if o=="glm": G=GLM()
        u=rng.uniform(.15,.65,J)[ids]; y=(rng.random(n)<u+.10*a).astype(int)
    elif kind in("inter","add"):
        x=rng.normal(size=(n,p)); a=(rng.random(n)<o).astype(int); y=(rng.random(n)<.35+.10*a).astype(int)
        if kind=="inter": Q=GLM(interactions=2)
    else:
        x=(rng.normal(size=(n,p))>=2.0).astype(float); s=x.sum(1); a=rng.binomial(1,.5,n)
        sd=np.sqrt(1+(s*2)**2); y=.10*a+rng.normal(size=n)*sd; Q=LinearRegression()
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=a; f["Y"]=y
    if ids is not None: f["g"]=ids; fk["id"]="g"
    r=dict(cell=name)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            e=TMLE(outcome_learner=Q,treatment_learner=G,estimands=("ate",),reference=0,random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov,**fk).single()["ate"]
            r.update(err=e.psi-t,se=e.std_error,lab=e.support.label,row=e.support.row,st=e.inference,reason=e.support.reason,hit=bool(e.ci[0]<=t<=e.ci[1]) if e.supplies_inference else None)
        except Exception as z: r["fail"]=repr(z)[:200]
    return r
if __name__=="__main__":
    m=int(sys.argv[1]); names=sys.argv[2:] or list(C)
    with ProcessPoolExecutor(2) as ex:
        for c in names:
            t0=time.time(); d=pd.DataFrame(ex.map(one,[(c,i) for i in range(m)],chunksize=4))
            if "err" not in d: print(c,"FAIL",d.fail.iloc[0]); continue
            g=d[d.err.notna()]; h=g.hit.dropna().astype(float); r=np.sqrt((g.se**2).mean())/g.err.std()
            s=g[(g.lab=="supported")]; hs=s.hit.astype(float)
            print(f"{c} m={len(g)} cover={h.mean():.3f}({np.sqrt(h.mean()*(1-h.mean())/len(h)):.3f}) SE/SD={r:.3f} bias/SD={g.err.mean()/g.err.std():+.2f} supported={len(s)/len(g):.2f} cover|supported={hs.mean() if len(s) else float('nan'):.3f} row={g.row.iloc[0]} {dict(g.st.value_counts())} fail={len(d)-len(g)} {time.time()-t0:.0f}s",flush=True)
            if m<50: print(g.reason.iloc[0][:700])
