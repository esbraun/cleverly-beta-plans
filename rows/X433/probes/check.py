import inspect, sys, time, warnings
from dataclasses import replace
from unittest.mock import patch
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from cleverly.inference import _hidden as h, results
from cleverly.sensitivity import _tilt_targeting as t
from cleverly.sensitivity.missingness import _tilt_targets
from tests.studies.x424 import TMLE, ix, lr

# Borrow only the grouped noise setup. Resume the row path before credit.
src=inspect.getsource(h.observed_variance)
src=src.replace("    bound = 0.0","    units = grouped = None\n    bound = 0.0")
src=src.replace("if par_noise is not None:\n                    #","if par_noise is not None and natural.tilt is None:\n                    #")
src=src.replace("distance = np.sqrt(np.maximum(0.0, squared))","""v0=np.isnan(args[0][2][block])
                            take=np.repeat(v0,1+v0.astype(int)) & np.isfinite(squared)
                            distance[take]=np.maximum(distance[take],np.sqrt(np.maximum(0,squared[take])))""")
ns=vars(h).copy()
exec("from __future__ import annotations\n"+src,ns)
reserve=ns["observed_variance"]

def sample(j,i,root):
    rng=np.random.default_rng([root,j+1,i,84,39])
    p=[.5,.5,.012,.012,.5,.012,.008,.012,.1][j]
    n=400 if j==8 else 2000
    w=rng.binomial(1,p,n)
    a=rng.binomial(1,.25 if j==8 else .5,n)
    focal=a*w==1
    r=rng.binomial(1,np.where(focal,.7 if j==8 else .002 if p==.5 else .02,.9))
    q=np.where(focal,.9,.05)
    g=-1 if j==2 else 0
    def M(x,y):
        return y*x+(1-y)*expit(logit(x)+g)
    B=M(.05,.9)
    O=B+p*.5*(M(.9,.02)-B)
    if p==.5:
        q=np.array([[.01,.30],[.05,.01]])[a,w]
        B,O=.155,.0925
    if j==8:
        q=np.array([[.08,.20],[.12,.16]])[a,w]
        B,O=.092,.1
    y=rng.binomial(1,q)
    d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan)))
    return d,r[focal].sum(),(r*y)[focal].sum(),B,O

def fit(j,d):
    return TMLE(outcome_learner=ix(),treatment_learner=lr(),missingness_learner=ix(),
                cross_fit=j not in (1,3,5,6),n_folds=5,simultaneous=False,random_state=71,
                estimands=("par","paf","ey0","ey_obs")).fit(d,outcome="Y",treatment="A",delta="R",
                                              covariates=["W"]).single()

def screen(j,i):
    d,m,events,b,o=sample(j,i,433970121)
    with warnings.catch_warnings(record=True) as ws, patch.object(
        results,"attributable",wraps=results.attributable) as calls:
        warnings.simplefilter("always")
        f=fit(j,d)
        values=f
        if j==2:
            with patch.object(t,"arm_mean_curves",wraps=t.arm_mean_curves) as u,patch.object(
                    t,"natural_course_curve",wraps=t.natural_course_curve) as v:
                values,_=t.targeted_tilt_estimates(f,f.repeats[0],list(_tilt_targets(f).values()),-1.,{0:1.,1:1.})
            I=t.arm_mean_curves(*u.call_args.args)[1][:,0]
            N=t.natural_course_curve(*v.call_args.args)[1]
        else:
            I=f.fluctuations["mean"].targeted.arms[0]
            N=f.fluctuations["natural_course"].targeted.observed
            pair=tuple(f[k].influence_curve/len(d) for k in ("ey0","ey_obs"))
    for name,truth in (("par",o-b),("paf",1-b/o)):
        x=values[name]
        frac=name=="paf"
        c=next(c for c in reversed(calls.call_args_list) if (c.args[0].scale=="fraction")==frac)
        _,arm,nat,B,O=c.args
        n=len(d)
        if j!=2:
            F,D=I,N
            curves=pair
        else:
            F,D=c.kwargs["surfaces"]
            curves=(I/n,N/n)
        slopes=(-1/O,B/O**2) if frac else (-1.,1.)
        opts=dict(ratio=((n,B,O,F,D),),grouped=(np.arange(n),curves),
                  fraction=frac,response_pair=c.kwargs.get("response_pair"))
        bound=reserve(arm,nat,x.alpha,slopes,**opts)
        assert bound+1e-12>=x._contrast.bound
        y=replace(x,_contrast=replace(x._contrast,bound=bound))
        l,u=x.ci
        L,U=y.ci
        if i==0 or (m==0 and not l<=truth<=u and L<=truth<=U):
            print(j,i,name,m,x.support.label,x.psi,l,u,L,U,sorted({a.category.__name__ for a in ws}))
        yield [name,m,int(l<=truth<=u),int(L<=truth<=U),u-l,U-L,int(U-L>u-l)]

if __name__=="__main__":
    start=time.process_time()
    for j in map(int,sys.argv[2:]):
        data=pd.DataFrame([x for i in range(int(sys.argv[1])) for x in screen(j,i)],
                          columns="name m old new w v wider".split())
        for key,s in data.groupby("name"):
            for d in (s,s[s.m==0]):
                print("sum",j,key,len(d),d.old.sum(),d.new.sum(),d.wider.sum(),d.w.median(),d.v.median(),flush=True)
        print("cpu",time.process_time()-start,flush=True)
