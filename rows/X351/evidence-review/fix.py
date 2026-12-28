"""Tried fixes on top of evidence/prototype.py, not library code. FIX holds any of: tol, form, rank.
tol: the default test is L*sqrt(s'G^-1 s) <= tol, L the largest root leverage. It bounds the relative score of every coding.
form: target_weights=True scales each column to unit weighted mean size before its magnitude moves into the weights.
rank: the covariance cut that the plan states (eigenvalues), with an explicit residual outside the kept span."""
import inspect
import numpy as np
import prototype as P
from cleverly.fluctuation import _score as S
FIX=set()
_solve,_ratio,_form=P.solve,P.joint_ratio,P.fitting_form
def sizes(sm,w):
    """Weighted mean size of each column on its own rows."""
    h=np.abs(sm.observed); return (w[:,None]*h).sum(0)/np.maximum((w[:,None]*(h!=0)).sum(0),1e-300)
def form(sm,w,*,target_weights):
    fs,fw=_form(sm,w,target_weights=target_weights)
    if "form" in FIX and target_weights and sm.fitting is None:
        c=sizes(sm,w); on=sm.observed!=0; fw=fw/np.where(on.any(1),(on*c).sum(1),1.)
    return fs,fw
def toscore(T,sm,w,target_weights):
    """The same basis for scores taken against the unscaled columns."""
    return T/sizes(sm,w)[:,None] if "form" in FIX and target_weights and sm.fitting is None else T
src=inspect.getsource(P.solve)
for old,new in (("    eps=np.zeros(fs.dim)","    Zm=toscore(Tm,submodel,w,target_weights);Gm=toscore(Gm,submodel,w,target_weights)\n    eps=np.zeros(fs.dim)"),("return s,Tm.T@s","return s,Zm.T@s"),("stopping,Tm,Gm","stopping,Zm,Gm")):
    assert old in src; src=src.replace(old,new)
P.toscore=toscore;exec(src,P.__dict__);_solve=P.solve
def ratio(y,q,h,w,mask,stop,rule,T,G):
    if rule=="sample_size" or "rank" not in FIX: return _ratio(y,q,h,w,mask,stop,rule,T,G)
    r=np.where(mask,y-q,0.); c,n=S.unit_influence((w*r)[:,None]*(h@T),stop.units); s=c.mean(0)
    if not np.any(s): return 0.
    val,vec=np.linalg.eigh(np.cov(c.T).reshape(len(s),len(s))); k=val>1e-10*max(val[-1],1e-300); z=vec[:,k].T@s
    if np.linalg.norm(s-vec[:,k]@z)>1e-10*np.linalg.norm(s): return np.inf
    return float(np.linalg.norm(z/np.sqrt(val[k]))*np.sqrt(n)*min(np.log(n),10.))
class _S:
    """The score module with relative_score replaced inside one solve by the coding-free bound."""
    def __init__(s): s.M=None
    def __getattr__(s,k): return getattr(S,k)
    def relative_score(s,score,scale): return S.relative_score(score,scale) if s.M is None else s.L*float(np.linalg.norm(s.M.T@score))
def solve(outcome,initial,submodel,weights,observed=None,**kw):
    p=_S()
    if "tol" in FIX and submodel.group in P.GROUPS:
        w=np.asarray(weights,float);m=np.ones(len(w),bool) if observed is None else np.asarray(observed,bool)
        F,fw=form(submodel,w,target_weights=kw.get("target_weights",False));b=fw*m
        # scores are taken against `submodel`, so for the weighted form use the scoring columns
        X=submodel.observed if submodel.fitting is None else F.observed; b=(w if submodel.fitting is None else fw)*m
        p.M=P.whiten(X,b);p.L=float(np.sqrt(((X[b>0]@p.M)**2).sum(1).max()))
    P.S=p
    try: return _solve(outcome,initial,submodel,weights,observed,**kw)
    finally: P.S=S
P.fitting_form=form;P.joint_ratio=ratio;P.solve=solve
