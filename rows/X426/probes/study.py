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

from scipy.special import expit
from numpy.polynomial.hermite import hermgauss

# j=5..7 disable X426, 8 stacked, 9/10 smooth, 11 slope, 12 copied.
cells=[(0,0),(1,0),(2,0),(3,0),(2,1),(1,0),(2,0),(2,1),
       (2,0),(4,0),(5,0),(2,0),(1,1)]
R=16000
keys=["rr","natural","or","ey0","ey1","ate"]
def design():
    k=[int(binom.ppf(.995,R,p))+1 for p in (.925,.92)]
    for a,p in zip(k,(.925,.92)):
        assert binom.sf(a-1,R,p)<=.005<binom.sf(a-2,R,p)
    a,b=binom.sf(np.array(k)-1,R,[.95,.94])
    c=binom.cdf(k[1]-1,R,.84)
    bound=1-6*(1-a)-30*(1-b)-6*(1-c)
    print(k,a,b,c,bound)
    assert bound>=.90
    return k

def integrate(bad,N):
    a,p=hermgauss(N)
    x,v,t=np.ix_(*([a*np.sqrt(2)]*3))
    g=expit(-.3+(.9 if bad else .4)*x-.3*t)
    q=-3.2+.6*x+.4*v
    b,u=expit(q),expit(q+.5)
    P=p[:,None,None]*p[None,:,None]*p[None,None,:]/np.pi**1.5
    return np.array([(P*h).sum() for h in (b,u,b*(1-g)+u*g)])
truths=[integrate(k,40) for k in (False,True)]
for k in (0,1): np.testing.assert_allclose(truths[k],integrate(k,60),rtol=0,atol=1e-11)

def one(j,i,smoke):
    law,cl=cells[j]
    rng=np.random.default_rng([42682137 if smoke else 42682139,j+1,i,38,17])
    p,g=(.5,.5) if law==2 else (.25,.4)
    Q=np.array([[.01,.30],[.05,.01]] if law==2 else
               [[.05,.22],[.10,.10]] if law==3 else [[.05,.05],[.05,.22]])
    lr=lambda:LogisticRegression(C=1e6,max_iter=500)
    ix=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),lr())
    n=500 if j==12 else 2000
    cov=["W"]
    if law<4:
        w=rng.binomial(1,p,n)
        a=rng.binomial(1,g,n)
        focal=(w==1)&(a==int(law!=3))
        r=rng.binomial(1,np.where(focal,[.65,.01,.002,.007][law],.9))
        y=rng.binomial(1,Q[a,w])
        d=pd.DataFrame(dict(W=w))
        b,u=Q@[1-p,p]
        o=(1-g)*b+g*u
    else:
        ix=lr
        cov=["W","V","T"]
        w,v,t=rng.normal(size=(3,n))
        bad=law==5
        def prop(x,z): return expit(-.3+(.9 if bad else .4)*x-.3*z)
        def mean(x,y,a): return expit(-3.2+.6*x+.4*y+.5*a)
        a=rng.binomial(1,prop(w,t))
        r=rng.binomial(1,expit((.9+.8*v if bad else 1.6+.3*v)-.3*a))
        y=rng.binomial(1,mean(w,v,a))
        focal=np.ones(n,bool)
        d=pd.DataFrame(dict(W=w,V=v,T=t))
        b,u,o=truths[bad]
    d=d.assign(A=a,R=r,Y=np.where(r,y,np.nan))
    if j==12: d=d.iloc[np.repeat(np.arange(n),4)].reset_index(drop=True)
    d["Z"]=np.arange(2000)//4
    truth=[u/b,b/o,u*(1-b)/(b*(1-u)),b,u,u-b]
    built=hasattr(H,"_mar_bound")
    assert built or smoke
    def fit(mode):
        ctl=patch.object(H,"_mar_mode",return_value=mode) if built and mode!="count" else nullcontext()
        with warnings.catch_warnings(record=True) as ws,ctl as mock:
            warnings.simplefilter("always")
            f=TMLE(outcome_learner=ix(),treatment_learner=lr(),missingness_learner=ix(),
                   cross_fit=j==8,n_folds=5,random_state=71,simultaneous=False,
                   estimands=("ey0","ey1","ey_obs","ate","rr","or")).fit(
                   d,outcome="Y",treatment="A",delta="R",covariates=cov,
                   **({"id":"Z"} if cl else {})).single()
            es=[f.ratio("ey0","ey_obs",kind="rr") if k=="natural" else f[k] for k in keys]
            if mock is not None: assert mock.called
            return es,"|".join(sorted({v.category.__name__ for v in ws}))
    ref,_=fit("off")
    es,notes=fit("off" if j in (5,6,7) else "floor" if j==11 else "count")
    out=[]
    for k,(e,old) in enumerate(zip(es,ref)):
        marks={c.code for c in getattr(e,"cautions",())}
        silent=not e._mar_fired if built else True
        if built: assert silent==("poor_overlap" not in marks)
        if j==9 and silent: assert e.ci==old.ci
        assert e.psi==old.psi
        out.append([j,i,k,e.psi,e.std_error,*e.ci,truth[k],r[focal].sum(),
                    (r*y)[focal].sum(),str(e.inference),notes,"|".join(sorted(marks)),
                    *old.ci,silent])
    return out

def merge(root):
    files=sorted(root.glob("*/*.csv"))
    assert len(files)==13*R//100
    d=pd.concat(pd.read_csv(f,header=None) for f in files)
    d.columns="j i k psi se lo hi truth m y status notes marks l0 h0 silent".split()
    d=d.sort_values(["j","i","k"])
    assert np.array_equal(d[["j","i","k"]].values,np.indices((13,R,6)).reshape(3,-1).T)
    assert np.isfinite(d.iloc[:,:10]).all().all() and (d.lo<=d.hi).all() and (d.se>0).all()
    d["hit"]=d.truth.between(d.lo,d.hi)
    assert d.loc[d.j==9].groupby("k").silent.sum().min()>0
    d["basehit"]=d.truth.between(d.l0,d.h0)
    for name,l,h in [("width",d.lo,d.hi),("base",d.l0,d.h0)]:
        d[name]=h-l
        ix=d.k<3
        d.loc[ix,name]=np.log(h[ix])-np.log(l[ix])
    d["relative"]=d.width/d.base
    d.groupby(["j","k","silent"])[["hit","basehit","width","base","relative"]].agg(
        ["size","mean","median"]).to_csv("width.csv")
    d.to_parquet("rows.parquet",index=False)
    v=d.groupby(["j","k"]).hit.sum().unstack()
    v.to_csv("hits.csv")
    print(v)
    a,b=design()
    assert (v.loc[0]>=a).all() and (v.loc[[1,2,3,4,8]]>=b).all().all()
    assert (v.loc[5,[0,2,4,5]]<b).all() and (v.loc[[6,7],1]<b).all()

if __name__=="__main__":
    mode,*args=sys.argv[1:]
    design()
    if mode=="smoke":
        t=time.process_time()
        for j in range(13):
            for i in range(6): assert len(one(j,i,True))==6
        sec=time.process_time()-t
        print(sec,sec*R/6/3600)
    elif mode=="merge": merge(Path(args[0]))
    elif mode=="run":
        o,s=Path(args[0]),int(args[1])
        assert 1<=s<=8 and hasattr(H,"_mar_bound")
        for j in range(13):
            for b in range(s-1,R//100,8):
                f=o/f"{j}-{b}.csv"
                if f.exists(): continue
                tmp=f.with_suffix(".tmp")
                pd.DataFrame([z for i in range(100*b,100*b+100) for z in one(j,i,False)]
                             ).to_csv(tmp,index=False,header=False)
                tmp.replace(f)
                print(j,b,flush=True)
    else: raise ValueError(mode)
