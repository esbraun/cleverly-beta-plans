"""Reviewer's own reading of the rule for LTMLE/SDR working-model coefficients. Independent of probes/run.py."""
import os
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
import warnings, itertools, sys
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from scipy.special import expit
from cleverly.longitudinal import LTMLE, SDR
from cleverly.learners import GLM
from cleverly.msm import MSM
from cleverly.inference.influence import omitted_ratio, omission_reach
from cleverly.inference.sparse import influence_row
from cleverly.longitudinal._omission import omission_error
from cleverly.longitudinal.estimator import _admits_small
warnings.simplefilter("ignore")
def rule(f):
    """per coefficient: R, H, T2 (auto reading over plans with nonzero loading)"""
    d=f.data; dr=f.repeats[0]; m=dr.msm_fits[0]; J=m.projection.jacobian
    W=np.asarray(m.model.weighted_design,float); plans={p.label:p for p in dr.replay_recipe.plans}
    cen=d.weights if d.is_weighted else None; out={}
    Ji=np.linalg.inv(J)
    for j,(k,e) in enumerate(f.estimates.items()):
        L=np.einsum("k,ick->ic",Ji[j],W); L[np.abs(L)<1e-9*np.abs(L).max()]=0
        D=m.influence_curves[:,j]; O=np.zeros(d.n); E=0.; small=False
        for c,x in enumerate(m.fits):
            l=L[:,c]
            if not l.any(): continue
            for st in x.steps:                      # my own omitted curve
                i=st.time-1; u,b=x.cumulative_unbounded[:,i],x.cumulative[:,i]; q=st.trained_on&(u!=b)&(l!=0)&(d.weights>0)
                with np.errstate(all="ignore"): O[q]+=(d.weights*l*st.clever*(np.where(u>0,b/u,np.inf)-1)*(st.pseudo_outcome-st.targeted))[q]
            E+=omission_error(replace(d,weights=d.weights*np.abs(l)),x,plans[x.regimen.label],dr.mechanism,f.config.g_bounds)
            small|=_admits_small(x)
        r=f.scaler.range; R=omitted_ratio(D,O*r,d.cluster,cen); H=omission_reach(E*r,D,d.cluster,cen)
        out[k[12:-1]]=dict(R=R,H=H,hold=R<.95 and H>=.65,T2=bool(small and influence_row("x",D,cluster=d.cluster).variance_rel_sd>.125),
            st=e.inference,lab=e.support.label,lo=e.plugin_interval[0],hi=e.plugin_interval[1],psi=e.psi,se=e.plugin_std_error,pub=e.supplies_inference)
    return out
def table(D,T,by=("k",)):
    D=D[D.k!="lost"].copy(); D["hold"]=D.hold.astype(bool); D["T2"]=D.T2.astype(bool); D["pub"]=D["pub"].astype(bool)
    D=D[D.k.isin(T)].copy(); D["t"]=D.k.map(T); D["c"]=(D.lo<=D.t)&(D.hi>=D.t); D["c0"]=(D.lo0<=D.t)&(D.hi0>=D.t)
    f=lambda g:f"{g.c.sum()}/{len(g)}={g.c.mean():.3f}"+(f" (ref {g.c0[g.lo0.notna()].mean():.3f})" if g.lo0.notna().any() else "") if len(g) else "-"
    for k,g in D.groupby(list(by)):
        s=g[~g.hold]
        print(k if isinstance(k,str) else k[0],"| all",f(g),"| joint holds",f(g[g.hold]),"| shown",f(s),"| shown, T2 only",f(s[s.T2]),"| lowR shown",f(s[s.R<.95]),"| shown both",f(s[~s.T2]))
