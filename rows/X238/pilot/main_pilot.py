"""Exploratory pilot for X238 on main: coverage of the clustered in-sample ATE by site design."""
import os, sys, time, json, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","POLARS_MAX_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from multiprocessing import Pool
BLOCK=(140,70)+(30,)*5+(31,)*6
CELLS={ # sizes, response probability, effect at responsive sites
 "audit26":(BLOCK*2,.10,.60), "equal26":((42,)*26,.10,.60), "small26":((10,)*26,.10,.60),
 "common26":(BLOCK*2,.50,.12), "commoneq26":((42,)*26,.50,.12), "const26":(BLOCK*2,1.,.06),
 "equal40":((42,)*40,.10,.60), "equal60":((42,)*60,.10,.60), "equal100":((42,)*100,.10,.60),
 "rare60":((42,)*60,.03,.60)}
def job(a):
    cell,lo,hi=a
    from sklearn.linear_model import LogisticRegression
    from cleverly.estimators import TMLE
    sizes,p,eff=CELLS[cell]; s=np.repeat(np.arange(len(sizes)),sizes); n=len(s); out=[]
    ci=list(CELLS).index(cell)
    for i in range(lo,hi):
        r=np.random.default_rng([20261222,238,ci,i])
        b=r.binomial(1,p,len(sizes)); w=r.normal(size=n); t=r.binomial(1,.5,n)
        y=(r.random(n)<.10+t*eff*b[s]).astype(int)
        with warnings.catch_warnings(record=True) as log:
            warnings.simplefilter("always")
            try:
                e=TMLE(outcome_learner=LogisticRegression(max_iter=1000,tol=1e-10),
                  treatment_learner=LogisticRegression(max_iter=1000,tol=1e-10),estimands=("ate",),reference=0,
                  random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(
                  pd.DataFrame(dict(W=w,A=t,Y=y,site=s)),outcome="Y",treatment="A",covariates=["W"],id="site").single()["ate"]
                lo_,hi_=e.ci
                out.append((e.psi,e.std_error,lo_,hi_,int(b.sum()),e.support.label=="supported",e.support.row,e.inference,e.reference_df,len(log)))
            except Exception as x: out.append(repr(x)[:200])
    return cell,out
if __name__=="__main__":
    t0=time.time(); job(("audit26",10**6,10**6+3)); per=(time.time()-t0); reps=int(sys.argv[1]); ch=50
    jobs=[(c,k,min(k+ch,reps)) for k in range(0,reps,ch) for c in CELLS]
    res={c:[] for c in CELLS}
    with Pool(4) as P:
        for c,o in P.imap_unordered(job,jobs): res[c]+=o
    for c,o in res.items():
        bad=[x for x in o if isinstance(x,str)]; g=[x for x in o if not isinstance(x,str)]
        sizes,p,eff=CELLS[c]; truth=p*eff
        psi,se,l,h,b=(np.array([x[k] for x in g],float) for k in range(5)); cov=(l<=truth)&(truth<=h)
        sup=np.array([x[5] for x in g]); z=b==0
        print(json.dumps(dict(cell=c,m=len(g),fail=len(bad),J=len(sizes),truth=round(truth,3),cov=round(cov.mean(),4),mcse=round((cov.mean()*(1-cov.mean())/len(g))**.5,4),supp=round(sup.mean(),4),
          row=sorted({str(x[6]) for x in g}),inf=sorted({x[7] for x in g}),bias=round(psi.mean()-truth,4),seratio=round((se**2).mean()**.5/psi.std(),3),
          none=round(z.mean(),4),cov_none=round(cov[z].mean(),3) if z.any() else None,cov_any=round(cov[~z].mean(),3) if (~z).any() else None,warn=sum(x[9]>0 for x in g),df=round(np.nanmean([x[8] if x[8] else np.nan for x in g]),1) if any(x[8] for x in g) else None)))
        if bad: print(bad[:2])
    print("seconds",round(time.time()-t0),"setup+3fits",round(per,2))
