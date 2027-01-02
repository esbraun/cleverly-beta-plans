"""Declaration candidate. Run and merge only on the reviewed integrated build."""
import csv
import sys
import time
import warnings
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
from scipy.stats import binom
from scipy.special import expit, logit
from cleverly.inference import _hidden as h
from cleverly.sensitivity.missingness import missingness_tilt
from cleverly.utils.quantiles import beta_quantile
from tests.studies.x424 import TMLE, ix, lr

R=4000
def cutoff(n):
    return binom.isf(.005,n,.92).astype(int)+1

def design():
    m=np.arange(1,R+1)
    k=cutoff(m)
    loss=0.
    for j in range(4):
        p=(1-(.006*.02 if j==2 else .25*.002))**2000
        probs=binom.pmf(m,R,p)
        ok=binom.cdf(k-1,m,.92) if j==3 else binom.sf(k-1,m,.95)
        sub=probs@ok
        total=1. if j==3 else ok[-1]
        loss+=2-sub-total
        print(j,R*p,sub,total)
    print("family",1-loss)
    assert loss<.1 and k[-1]==3724

def one(j,i,smoke):
    rng=np.random.default_rng([433928674 if smoke else 433928673,j+1,i,53,16])
    w=rng.binomial(1,.012 if j==2 else .5,2000)
    a=rng.binomial(1,.5,2000)
    cell=(a*w)==1
    r=rng.binomial(1,np.where(cell,.02 if j==2 else .002,.9))
    q=np.where(cell,.9,.05) if j==2 else np.array([[.01,.30],[.05,.01]])[a,w]
    y=rng.binomial(1,q)
    d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan)))
    visits=[]
    original=h._ratio_reach
    def watch(*args,**kw):
        if kw.get("noise") is not None and np.isnan(args[0][2]).any():
            visits.append(1)
            if j==3:
                del kw["noise"]
        return original(*args,**kw)
    with warnings.catch_warnings(record=True) as ws,patch.object(h,"_ratio_reach",watch):
        f=TMLE(outcome_learner=ix(),treatment_learner=lr(),missingness_learner=ix(),
               cross_fit=j!=1,n_folds=5,simultaneous=False,random_state=71,
               estimands=("par","paf")).fit(d,outcome="Y",treatment="A",delta="R",
                                           covariates=["W"]).single()
        x=f["paf"]
        psi=x.psi
        l,u=x.ci
        truth=1-.155/.0925
        if j==2:
            z=missingness_tilt(f,[-1.],estimands=["paf"]).to_frame().iloc[0]
            psi,l,u=z.psi,z.ci_lower,z.ci_upper
            def M(q,p):
                return p*q+(1-p)*expit(logit(q)-1)
            truth=1-M(.05,.9)/(.994*M(.05,.9)+.006*M(.9,.02))
    if not (smoke and sys.argv[1]=="timing" and j==2):
        assert np.isfinite([psi,l,u]).all() and l<u
    return [j,i,r[cell].sum(),(r*y)[cell].sum(),psi,l,u,truth,len(visits),
            "|".join(sorted({v.category.__name__ for v in ws}))]

def run(o,s):
    assert 1<=s<=8
    for j in range(4):
        for b in range(s-1,40,8):
            dest=o/f"{j}-{b}.csv"
            if dest.exists():
                continue
            tmp=dest.with_suffix(".tmp")
            with tmp.open("w") as f:
                csv.writer(f).writerows(one(j,i,False) for i in range(100*b,100*b+100))
            tmp.replace(dest)
            print(dest.name,flush=True)

def merge(o):
    files=list(o.glob("*/*.csv"))
    assert len(files)==160
    d=pd.concat(pd.read_csv(f,header=None) for f in files)
    d.columns="j i m events psi lo hi truth calls warnings".split()
    d=d.sort_values(["j","i"])
    assert list(zip(d.j,d.i))==[(j,i) for j in range(4) for i in range(R)]
    assert np.isfinite(d.iloc[:,:9]).all().all() and (d.lo<d.hi).all()
    d["hit"]=d.truth.between(d.lo,d.hi)
    d["width"]=d.hi-d.lo
    d.to_parquet(o/"rows.parquet",index=False)
    out=[]
    for j,x in d.groupby("j"):
        for name,y in [("all",x),("empty",x[x.m==0]),("seen",x[x.m>0])]:
            n=len(y)
            a=int(y.hit.sum())
            lower=beta_quantile(.005,a,n-a+1) if a else 0.
            ok=n>0 and ((lower>=.92) if j<3 else (lower<.92 and y.calls.sum()>0))
            gate=name=="empty" or (name=="all" and j<3)
            out.append([j,name,n,a,lower,sum(y.hi<y.truth),sum(y.lo>y.truth),
                        *[y.width.mean(),y.width.median(),y.width.quantile(.95)],gate,ok])
    verdict=pd.DataFrame(out,columns="j group n hits lower below above mean median p95 gate ok".split())
    verdict.to_csv(o/"summary.csv",index=False)
    assert verdict[verdict.gate].ok.all()

if __name__=="__main__":
    design()
    if sys.argv[1] in ("smoke","timing"):
        t=time.process_time()
        for j in range(4):
            rows=[one(j,i,True) for i in range(10)]
            if sys.argv[1]=="smoke":
                assert sum(x[8] for x in rows)>0
            print(j,sum(x[8] for x in rows),time.process_time()-t,flush=True)
    elif sys.argv[1] in ("run","merge"):
        from tests.canonical.declared_run import outside, thread_refusals
        from tests.diagnostics.rm18_shared import refusals
        reasons=refusals(False,("tests/studies/x433.py","tests/studies/x433.md"))+thread_refusals()
        if reasons:
            raise SystemExit(reasons)
        root=outside(Path(sys.argv[2]),"declared")
        if sys.argv[1]=="run":
            run(root,int(sys.argv[3]))
        else:
            merge(root)
