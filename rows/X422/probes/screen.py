"""Run with the pinned checkout on the import path. CSV goes to stdout."""
from time import process_time as clock
import sys
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.fluctuation.mechanism import solve_bounded_mechanism
from cleverly.utils.bounds import resolve_g_bounds
from tests.studies import canonical_adaptive_iptw as study

designs="pd wt cl st p pe vl0 vl1 m c_l3 c_l1 ma cn rm".split()
designs += [f"{n}-{o}-{k}" for n,o in [(200,.5),(200,2),(1000,.5),(1000,2),(5000,2)]
            for k in "de"]
known=set("pd wt cl st p".split())

def sample(name,seed):
    if "-" in name:
        n,o,k=name.split("-")
        n=int(n)
        r=np.random.default_rng(seed)
        x,z=r.normal(size=(n,2)).T
        p=expit(float(o)*(x-z/2))
        a=r.binomial(1,p)
        d=pd.DataFrame(dict(W1=x,W2=z,A=a,Y=a+x+z*z+r.normal(size=n)))
        return d,1.,p if k=="d" else None
    law="p" if name=="pe" else name
    d=study.draw_frame(law,600,seed)
    target=dict(m="ey[low]",c_l3="ey[low]",cn="ey_obs",rm="ey_regime[d]",
                vl0="ey1",vl1="ey1").get(law,"ate")
    p=study.known_mechanism(law,d)[:,1] if name in known else None
    return d,study.truths(law)[target],p

def inputs(name,d,p):
    w=np.asarray(d.get("obs_weight",np.ones(len(d))),float)
    a=d.A
    if name=="cn":
        x=pd.get_dummies(d.W.astype(str)+"/"+a.astype(str)).values
    elif "W" in d:
        x=pd.get_dummies(d.W).values
    else:
        x=d.filter(regex="^W").values
    levels=[(1,1),(0,-1)]
    if name in ("m","c_l3"): levels=[("low",1)]
    if name.startswith("vl"): levels=[(1,1)]
    if name=="rm": levels=[((d.W!=0).astype(int),1)]
    if name=="cn": levels=[(a,1)]
    keys=[]
    for level,sign in levels:
        i=np.asarray(((a==level)&d.Y.notna()).fillna(False),float)
        if p is None:
            g=LogisticRegression(max_iter=1000).fit(x,i).predict_proba(x)[:,1]
            bounds=resolve_g_bounds("auto",len(d))
        else:
            g=p if level==1 else 1-p
            bounds=(1e-8,1-1e-8)
        keys.append((sign,i,g,bounds))
    return w,keys

def solve(t,w,i,g,bounds):
    g=np.clip(g,*bounds)
    mask=(i>0)&(w>0)
    wt=w[mask]**.5
    extra=0.
    for r in range(1001):
        x=np.c_[np.ones(len(g)),g]
        q=x@np.linalg.lstsq(x[mask]*wt[:,None],t[mask]*wt,rcond=None)[0]
        h=q/g
        score=abs((w*h)@(i-g))/max(1e-300,abs(w*h).sum())
        if score<=1e-10 or r==1000: break
        if r==20: extra=clock()
        g=solve_bounded_mechanism(i,g,h[:,None],w,bounds=bounds).propensity
    extra=clock()-extra if extra else 0.
    b=np.average(i*t/g,weights=w)
    ic=w/w.mean()*(i*t/g-h*(i-g)-b)
    return b,ic,r,score,extra,int(((g<=bounds[0])|(g>=bounds[1])).sum())

def fit(d,w,keys,center):
    start=clock()
    y=d.Y.to_numpy(float)
    ok=np.isfinite(y)
    m=np.average(y[ok],weights=w[ok]) if center else 0.
    t=np.where(ok,y-m,0.)
    est=ic=rounds=ratio=extra=hits=0
    for sign,i,g,bounds in keys:
        b,u,r,s,e,h=solve(t,w,i,g,bounds)
        est+=sign*(b+m)
        ic+=sign*u
        rounds=max(rounds,r)
        ratio=max(ratio,s)
        extra+=e
        hits+=h
    if "cluster" in d:
        ic=np.bincount(pd.factorize(d.cluster)[0],weights=ic)
    se=ic.std(ddof=1)*len(ic)**.5/len(d)
    return est,se,rounds,ratio,clock()-start,extra,hits

def run():
    print("name,j,truth,method,b,se,r,s,cpu,extra,hits",flush=True)
    for index,name in enumerate(designs,1):
        if len(sys.argv)>1 and name not in sys.argv[1:]: continue
        reps=range(101,229) if len(sys.argv)>1 else range(1,33)
        for j in reps:
            d,truth,p=sample(name,7422937180000+10000*index+j)
            w,keys=inputs(name,d,p)
            for f in ("BC" if j%2 else "CB"):
                try:
                    result=fit(d,w,keys,f=="C")
                    if not np.isfinite(result).all(): raise ArithmeticError
                except Exception as exc:
                    print(name,j,f,repr(exc),file=sys.stderr)
                    result=[np.nan]*7
                print(name,j,truth,f,*result,sep=",",flush=True)

if __name__=="__main__": run()
