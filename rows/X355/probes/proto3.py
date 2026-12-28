"""Rev 5 rule. unit(fit): (n, visits) missing mass per unit, from the fit's own weights (steps) or from the paths times the unit's own survival (hazard model, several visits, no later covariates).
Import before fitting. LTMLE/SDR/IPW/IPSI fits: read(result) -> rows (label, cause, horizon, U, B)."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from cleverly.longitudinal import sequential as S, hazard as H
from cleverly.longitudinal.hazard_backward import later_covariates
from sklearn.linear_model import LogisticRegression
from sklearn.base import clone
CAP={}; _o=S.preflight_policy_support
def cap(data,plans,hz,folds): CAP.update(data=data,plans={p.label:p for p in plans},list=plans); return _o(data,plans,hz,folds)
S.preflight_policy_support=cap
def lr(): return LogisticRegression(C=np.inf,max_iter=1000)
def _held(data,k): return data.is_held_node(k) if hasattr(data,"is_held_node") else k>getattr(data,"n_decisions",10**9)
def _nocat(data,k): return data.node_kind(k)!="categorical" or _held(data,k)
def draws(plan): return bool(getattr(plan.regimen,"has_policy",False) or plan.has_policy or plan.has_tilt)
KNOWN=set()   # tilt visits whose treatment probabilities are declared: set it before read()
def raw(fit,j):
    """the cumulative weight through visit j before its bound"""
    c=np.asarray(fit.steps[j-1].clever) if fit.steps else np.asarray(fit.hazard_clever)[:,j-1]
    a=np.asarray(fit.cumulative)[:,j-1]; b=np.asarray(fit.cumulative_unbounded)[:,j-1]
    return np.where((c!=0)&(b>0),c*a/np.where(b>0,b,1),0.)
def tilt_net(q,delta,miss):
    """what is left of the missing levels' tilted probability once the term for the treatment model has cancelled its part"""
    p=q/delta; p=p/p.sum(1,keepdims=True); qm=(q*miss).sum(1); pm=(p*miss).sum(1)
    return np.abs(qm*np.where(pm<1,(qm-pm)/np.where(pm<1,1-pm,1),1.))
def by_steps(data,plan,fit):
    n=data.n; ow=np.asarray(data.weights,float); ow=ow/ow.mean(); pos=ow>0; m=plan.masks(data); code=np.zeros(n,int); out=[]
    for k in range(1,fit.horizon+1):
        if _nocat(data,k): L=1; obs=np.zeros(n,int); q=np.ones((n,1))
        else:
            L=len(data.treatment_levels[k-1]); obs=np.nan_to_num(data.node_codes(k)).astype(int); q=np.zeros((n,L)); p=fit.policy[k-1] if fit.policy else None
            if p is not None: q=np.asarray(p,float)
            else: q[np.arange(n),np.nan_to_num(plan.arm(k)).astype(int)]=1
        W=np.ones(n) if k==1 else raw(fit,k-1)
        r=m.at_risk(k)&pos; f=m.following(k)&pos
        F=np.bincount((code*L+obs)[f],minlength=(code.max()+1)*L).reshape(-1,L)
        e=F[code]==0; add=(q*e).sum(1)
        if plan.is_tilt_node(k) and k not in KNOWN: add=tilt_net(q,plan.tilt_factors(k),e)
        out.append(np.where(r,ow*W*add,0.)); _,code=np.unique(code*L+obs,return_inverse=True)
    return np.array(out).T
def by_paths(data,plans,r,X,learner=lr,T=None):
    """The survival comes from one outcome model per visit on (baseline, treatments so far), which stands in for the fit's own hazards."""
    n=data.n; ow=np.asarray(data.weights,float); ow=ow/ow.mean(); pos=ow>0; plan=plans[r]; sl=H.path_slots(data,plans,capped=False); own=np.flatnonzero(sl.owner==r)
    q=np.asarray(sl.q[r][:,own],float); vals=np.stack([sl.plans[u].values for u in own],2); m=plan.masks(data); risk,ev=H.event_indicators(data)
    T=T or ev.shape[1]; code=np.zeros(n,int); pc=np.zeros((n,own.size),int); live=np.ones((n,own.size),bool); Sv=np.ones((n,own.size)); out=[]; obsA=[]; valA=[]
    for k in range(1,T+1):
        if not _nocat(data,k):
            L=len(data.treatment_levels[k-1]); obs=np.nan_to_num(data.node_codes(k)).astype(int); v=np.nan_to_num(vals[:,k-1,:]).astype(int); code=code*L+obs; pc=pc*L+v; obsA.append(obs); valA.append(v)
        f=m.following(k)&pos; F=np.bincount(code[f],minlength=max(code.max(),pc.max())+1)
        miss=live&(F[pc]==0); out.append(ow*(q*Sv*miss).sum(1)); live&=~miss
        y=np.asarray(ev)[:,k-1].reshape(n,-1).max(1)>0; A=np.column_stack([X]+obsA)[f]
        prev=Sv.copy()
        if y[f].any() and not y[f].all():
            g=clone(learner()).fit(A,y[f])
            for j in range(own.size): Sv[:,j]*=1-g.predict_proba(np.column_stack([X]+[a[:,j] for a in valA]))[:,1]
        elif y[f].all(): Sv*=0
        # cells that the fit holds at no event, or at an event for sure
        c=code[f]; m1=max(code.max(),pc.max())+1; N=np.bincount(c,minlength=m1); E=np.bincount(c,weights=y[f],minlength=m1)
        hold1=(N>0)&(E==N); hold0=(N>0)&(E==0); Sv=np.where(hold1[pc],0.,np.where(hold0[pc],prev,Sv))
    return np.array(out).T
def unit(fit,X=None,learner=lr):
    data,plans=CAP["data"],CAP["list"]; plan=CAP["plans"][fit.regimen.label]
    if fit.hazard is not None and H.is_multinode(data) and not later_covariates(data): return by_paths(data,plans,list(plans).index(plan),X,learner)[:,:fit.horizon]
    return by_steps(data,plan,fit)
def read(res,X=None,learner=lr):
    """U and B of every mean of the fit."""
    out=[]; memo={}
    for key,f in res.fits.items():
        if not draws(CAP["plans"][f.regimen.label]): continue
        kk=(f.regimen.label,f.horizon)
        if kk not in memo:
            memo[kk]=unit(f,X,learner)
        U=memo[kk][:,:f.horizon].sum(1).mean(); p=f.psi_scaled; se=np.std(f.influence_curve_scaled)/len(f.influence_curve_scaled)**.5
        out.append((f.regimen.label,f.cause,f.horizon,U,U*max(p*(1-p),0)**.5/se))
    return out
