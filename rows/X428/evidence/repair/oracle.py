"""Unregistered fixtures. Load the review function without its simulation driver."""
import sys, warnings, subprocess
from pathlib import Path
from types import SimpleNamespace as Obj
from unittest.mock import patch
import numpy as np
import pandas as pd
from scipy.stats import norm
from cleverly.inference import results
from cleverly.estimators import TMLE
from tests.unit.test_policy_ratio_interval import _lr, _ix
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/"independent-plan-review"))
import clus
review=subprocess.check_output(["git","-C",str(root),"show","2a6a53617eb1962f9e6f1958d28fe0fff5a1df27:rows/X428/evidence/review/par428.py"],text=True)
exec(review[review.index("import inspect"):review.index("nm,a,b,cf=")])
warnings.simplefilter("ignore")
def brute(arm,nat,F,D,unit,I,N):
    pop=arm.population
    w=pop.weights/pop.weights.sum()
    node=pop.nodes[0]
    z=norm.isf(.025)
    by_unit=lambda x:np.linalg.norm([x[unit==c].sum() for c in set(unit)])
    noise=z*by_unit(N-I)
    total=0.
    for j in range(node.bounded.shape[1]):
        h=arm.chances[0][:,j]
        own=node.taken==j
        seen=own & np.isfinite(pop.outcome) & (w>0)
        g=nat.chances[0][:,j]
        mass=w*abs(g-h)
        left=-w*h/node.bounded[:,j]
        right=w/nat.response[:,j]
        cred=by_unit(np.where(seen,left*arm.residuals[0]+right*nat.residuals[0],0.))**2
        p=arm.predictions[0][:,j]
        best=0.
        for rank,val in [(abs(left+right),None),(mass/node.raw[:,j],None),(-p,0),(p,1)]:
            order=sorted(np.flatnonzero(mass>0),key=lambda i:-rank[i])
            for t,i in enumerate(order):
                if t+1<len(order) and np.isclose(rank[i],rank[order[t+1]],rtol=1e-9,atol=0):continue
                cut=np.zeros(len(w),bool)
                cut[order[:t+1]]=True
                y=pop.outcome[seen&cut]
                if len(y) and (np.ptp(y) or (val is not None and val!=y[0])):continue
                m=len(set(unit[seen&cut]))
                q=1-.025**(1/m) if m else 1.
                best=max(best,(mass[cut].sum()*q)**2)
                if not m:
                    for endpoint in (0.,1.):
                        delta=w[cut]@(own*(endpoint-D)-h*(endpoint-F))[cut]
                        best=max(best,delta**2+2*abs(delta)*noise)
        total+=max(0.,best/z**2-cred)
    return total
def run(mode,seed):
    rng=np.random.default_rng([781045221,57,seed])
    n=840
    w=rng.binomial(1,.077,n)
    a=rng.integers(0,3 if mode=="three" else 2,n)
    r=rng.binomial(1,np.where((a==1)&(w==1),.003,.83))
    y=rng.binomial(1,.13+.07*a+.17*w)
    ids=np.repeat(np.arange(210),[1,7]*105)
    d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan),Z=ids,S=ids%3,wt=np.where(np.arange(n)%17,1.+w+a,0.)))
    opts={"id":"Z"} if mode!="independent" else {}
    if mode in ("weighted","strata","three","repeat"):opts["weights"]="wt"
    if mode=="strata":opts["strata"]="S"
    model=TMLE(outcome_learner=_ix(),treatment_learner=_lr(),missingness_learner=_ix(),
        cross_fit=mode in ("five","repeat"),n_folds=5,repeats=3 if mode=="repeat" else 1,
        simultaneous=False,random_state=9157,estimands=("ey" if mode=="three" else "ey0","ey_obs","par"))
    f=model.fit(d,outcome="Y",treatment="A",delta="R",covariates=["W","S"] if mode=="strata" else ["W"],**opts).single()
    for part in f.repeats:
        est=part.estimates or f.estimates
        for key in est:
            if not key.startswith("par") or (mode=="three" and key!="par[0.0]"):continue
            suffix=key[3:] if mode!="three" else ""
            if mode=="strata" and not suffix:continue
            ey,eo=est[next(k for k in est if k.startswith("ey") and "obs" not in k)] if mode=="three" else est["ey0"+suffix],est["ey_obs"+suffix]
            arm,nat=ey._record,eo._record
            rows=arm.population.rows
            units=ids[rows] if mode!="independent" else rows
            fl=part.fluctuations
            F=fl["mean"].targeted.arms[0][rows]
            D=fl["natural_course"].targeted.observed[rows]
            if suffix:
                # Embedded curves have the parent row denominator.
                ey=Obj(psi=ey.psi,_record=arm,influence_curve=ey.influence_curve[rows]*len(rows)/n)
                eo=Obj(psi=eo.psi,_record=nat,influence_curve=eo.influence_curve[rows]*len(rows)/n)
                fl={"mean":Obj(targeted=Obj(arms=[F])),"natural_course":Obj(targeted=Obj(observed=D))}
            class View:
                fluctuations=fl
                def __getitem__(self,k):return ey if k=="ey0" else eo
            ref=clus.exact(View(),"par",units)
            direct=brute(arm,nat,F,D,units,ey.influence_curve/len(rows),eo.influence_curve/len(rows))
            e=est[key]
            actual=e._contrast.bound
            print(mode,seed,key,ref,direct,actual,flush=True)
            np.testing.assert_allclose(ref,direct,rtol=0,atol=1e-12)
            if "after" in sys.argv and mode!="independent":np.testing.assert_allclose(actual,direct,rtol=0,atol=1e-12)
for mode in ("three","unequal","five","weighted","repeat","independent","strata"):
    for seed in (3,8):run(mode,seed)
