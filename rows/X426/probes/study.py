"""Google driver draft. Port inside declaration guard. Only smoke uses pilot keys."""
import sys,time,warnings
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
from scipy.stats import binom
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.inference import _hidden as H

# law 0 ordinary, 1 few, 2 extrap, 3 reference. Last three disable X426.
cells=[(0,0),(1,0),(2,0),(3,0),(2,1),(1,0),(2,0),(2,1)]
R=16000
keys=["rr","natural","or","ey0","ey1","ate"]
def design():
    k=[int(binom.ppf(.995,R,p))+1 for p in (.925,.90)]
    for a,p in zip(k,(.925,.90)):
        assert binom.sf(a-1,R,p)<=.005<binom.sf(a-2,R,p)
    a,b=binom.sf(np.array(k)-1,R,[.95,.914])
    c=binom.cdf(k[1]-1,R,.84)
    bound=1-6*(1-a)-24*(1-b)-6*(1-c)
    print(k,a,b,c,bound)
    assert bound>=.90
    return k

def one(j,i,smoke):
    law,cl=cells[j]
    rng=np.random.default_rng([42672691 if smoke else 42672697,j+1,i,38,17])
    p,g=(.5,.5) if law==2 else (.25,.4)
    Q=np.array([[.01,.30],[.05,.01]] if law==2 else
               [[.05,.22],[.10,.10]] if law==3 else [[.05,.05],[.05,.22]])
    w=rng.binomial(1,p,2000)
    a=rng.binomial(1,g,2000)
    focal=(w==1)&(a==int(law!=3))
    r=rng.binomial(1,np.where(focal,[.65,.01,.002,.007][law],.9))
    y=rng.binomial(1,Q[a,w])
    d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan),Z=np.arange(len(y))//4))
    b,u=Q@[1-p,p]
    truth=[u/b,b/((1-g)*b+g*u),u*(1-b)/(b*(1-u)),b,u,u-b]
    lr=lambda:LogisticRegression(C=1e6,max_iter=500)
    ix=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),lr())
    built=hasattr(H,"_mar_bound")
    assert built or smoke
    ctl=patch.object(H,"_mar_bound",return_value=0.) if built and j>=5 else nullcontext()
    with warnings.catch_warnings(record=True) as ws,ctl as mock:
        warnings.simplefilter("always")
        f=TMLE(outcome_learner=ix(),treatment_learner=lr(),missingness_learner=ix(),
               cross_fit=False,random_state=71,simultaneous=False,
               estimands=("ey0","ey1","ey_obs","ate","rr","or")).fit(
               d,outcome="Y",treatment="A",delta="R",covariates=["W"],
               **({"id":"Z"} if cl else {})).single()
        out=[]
        for k,key in enumerate(keys):
            e=f.ratio("ey0","ey_obs",kind="rr") if k==1 else f[key]
            lo,hi=e.ci
            if not built and j<5:
                from oracle import check
                lo,hi=check(f,d,["ordinary","few","extrap","ref_p2"][law],
                            [0,1,2,4,5,6][k],e,cl)[0][2]
            out.append([j,i,k,e.psi,e.std_error,lo,hi,truth[k],r[focal].sum(),
                        (r*y)[focal].sum(),str(e.inference),
                        "|".join(sorted({v.category.__name__ for v in ws})),
                        "|".join(sorted({c.code for c in getattr(e,"cautions",())}))])
        if mock is not None: assert mock.called
        return out

def merge(root):
    files=sorted(root.glob("*/*.csv"))
    assert len(files)==8*R//100
    d=pd.concat(pd.read_csv(f,header=None) for f in files)
    d.columns="j i k psi se lo hi truth m y status notes marks".split()
    d=d.sort_values(["j","i","k"])
    assert np.array_equal(d[["j","i","k"]].values,np.indices((8,R,6)).reshape(3,-1).T)
    assert np.isfinite(d.iloc[:,:10]).all().all() and (d.lo<=d.hi).all() and (d.se>0).all()
    d["hit"]=d.truth.between(d.lo,d.hi)
    d.to_parquet("rows.parquet",index=False)
    v=d.groupby(["j","k"]).hit.sum().unstack()
    v.to_csv("hits.csv")
    print(v)
    a,b=design()
    assert (v.loc[0]>=a).all() and (v.loc[1:4]>=b).all().all()
    assert (v.loc[5,[0,2,4,5]]<b).all() and (v.loc[[6,7],1]<b).all()

if __name__=="__main__":
    mode,*args=sys.argv[1:]
    design()
    if mode=="smoke":
        t=time.process_time()
        for j in range(8):
            for i in range(6): assert len(one(j,i,True))==6
        sec=time.process_time()-t
        print(sec,sec*R/6/3600)
    elif mode=="merge": merge(Path(args[0]))
    elif mode=="run":
        o,s=Path(args[0]),int(args[1])
        assert 1<=s<=8 and hasattr(H,"_mar_bound")
        for j in range(8):
            for b in range(s-1,R//100,8):
                f=o/f"{j}-{b}.csv"
                if f.exists(): continue
                tmp=f.with_suffix(".tmp")
                pd.DataFrame([z for i in range(100*b,100*b+100) for z in one(j,i,False)]
                             ).to_csv(tmp,index=False,header=False)
                tmp.replace(f)
                print(j,b,flush=True)
    else: raise ValueError(mode)
