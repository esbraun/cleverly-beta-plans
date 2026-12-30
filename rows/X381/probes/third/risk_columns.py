"""Exact six-cell law, known g, wrong Q: the shared log-ratio fit over units, two forms of the risk columns."""
import numpy as np
from scipy.special import expit
from tests.unit import test_score_assessment_tmle as t
from cleverly import effect_curves as ec
s=t.S6; q0=t.SIX_Q; g=np.column_stack([1-t.SIX_G,t.SIX_G])
p=g[:,:,None]*np.stack([1-q0,q0],-1)/6
x=np.column_stack([np.ones(6),s]); truth=t.six_calibration(q0,s); e0=expit(x@truth)
def curve(q,d):
    j=x.T@((d.sum(1)*e0*(1-e0))[:,None]*x)/6; h=-np.linalg.solve(j,x.T)[1]; a=np.column_stack([e0,e0-1])
    return h[:,None,None]*((q*a).sum(1)[:,None,None]+a[:,:,None]*(np.arange(2)-q[:,:,None])/g[:,:,None])
rms=lambda d:np.sqrt((p*d*d).sum())
fit,data,d=t.six(); keep=[]
solve=ec._target_scores
def spy(*a,**k):
    r=solve(*a,**k); keep.append(r.pooled); return r
ec._target_scores=spy
base=None
for u in (1.,10.,1e3,1e6,1e12,.1,1e-2,1e-4,1e-6,1e-8,1e-9,1e-10,1e-11,1e-12):
    try: r=ec.score_assessment(fit,data,{"S":u*d.S.to_numpy()},scale="log_ratio")
    except Exception as err: print(u,type(err).__name__,str(err)[:90]); continue
    q=np.column_stack([keep[-1].q_r,keep[-1].q_t])[::80]; q=q
    k=d.W.to_numpy()[::80]; assert (k==np.arange(6)).all()
    ic=curve(q,q0); base=ic if base is None else base
    e=r["calibration[S]"]; rd=r["risk_difference"]
    print(f"{u:7g} rank {r.span['rank']:.0f} red {r.span['reduced']:.0f} slope err {e.psi*u-truth[1]:+.1e} reported/actual SD {rms(curve(q,q))/rms(ic):.4f} gap to 1 {rms(ic-base)/rms(base):.4f} SE {e.plugin_std_error*u:.5f} risk {rd.psi:.6g} ({rd.plugin_std_error:.4g})")
