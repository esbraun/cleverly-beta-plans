"""Prototype of the rev 2 rule. U = probability, under the policy, of reaching event-free a treatment history that no follower has.
Refused when U >= C / sqrt(n), n the rows of positive weight. LOG holds (regimen, U, n)."""
import numpy as np
from cleverly.longitudinal import sequential as S, hazard as H
from cleverly.longitudinal.hazard_backward import later_covariates
C=None; MODE="hazard"; LOG=[]
def reach(data,plan,horizon,slots=None,r=0,rows=None):
    n=data.n; pos=np.asarray(data.weights)>0
    if rows is not None: pos=pos&rows
    masks=plan.masks(data); risk_all,events=H.event_indicators(data) if data.is_survival else (None,None)
    code=np.zeros(n,int); share=np.ones(1); alive=np.ones(1); total=0.; parts=[]
    own=np.flatnonzero(slots.owner==r) if slots is not None else None
    if own is not None: W=slots.q[r][:,own][pos]; W=W/W.sum(1,keepdims=True); pc=np.zeros(own.size,int); vals=np.stack([slots.plans[u].values for u in own],2)[pos]; pcode=np.zeros((pos.sum(),own.size),int)
    for k in range(1,horizon+1):
        kind=data.node_kind(k); held=k>data.n_decisions if hasattr(data,"n_decisions") else False
        held=data.is_held_node(k) if hasattr(data,"is_held_node") else held
        risk=masks.at_risk(k)&pos; fol=masks.following(k)&pos
        if kind!="categorical" or held: L=1; obs=np.zeros(n,int); q=np.ones((n,1))
        else:
            L=len(data.treatment_levels[k-1]); obs=np.nan_to_num(data.node_codes(k),nan=0.).astype(int); q=np.zeros((n,L))
            if plan.is_policy_node(k): q=np.asarray(plan.policy_at(k),float)
            elif plan.is_tilt_node(k): q[np.arange(n),obs]=1.          # observed shares, tilted below
            else: q[np.arange(n),np.nan_to_num(plan.arm(k),nan=0.).astype(int)]=1.
        K=share.size; m=np.bincount(code[risk],minlength=K)
        if own is not None and L>1:
            new=pcode*L+vals[:,k-1,:].astype(int); s2=np.bincount(new.ravel(),weights=W.ravel(),minlength=K*L)/pos.sum(); pcode=new
        else:
            qb=np.column_stack([np.bincount(code[risk],weights=q[risk,a],minlength=K) for a in range(L)])/np.maximum(m,1)[:,None]
            if plan.is_tilt_node(k): qb=qb*np.asarray(plan.tilt_factors(k),float).reshape(1,-1); qb=qb/np.maximum(qb.sum(1,keepdims=True),1e-300)   # the tilt of the observed shares
            s2=(share[:,None]*qb).ravel()
        al=np.where(m>0,alive,0.); al2=np.repeat(al,L); new=code*L+obs
        F=np.bincount(new[fol],minlength=K*L)
        if own is not None: # mass already counted at an earlier visit is dropped through alive = 0
            pass
        miss=(F==0)&(s2>0); add=(s2*al2)[miss].sum(); total+=add; parts.append(add)
        dead=np.zeros(K*L)
        if data.is_survival:
            ev=np.asarray(events)[:,k-1].reshape(n,-1).max(1)>0; dead=np.bincount(new[fol&ev],minlength=K*L)/np.maximum(F,1)
        alive=np.where(miss|(F==0),0.,al2*(1-dead)); share=s2; code=new
        # keep the codes dense
        if share.size>4*n:
            u=np.unique(np.concatenate([code[pos],np.flatnonzero((share>0)&(alive>0))])); mp=np.full(share.size,-1); mp[u]=np.arange(u.size); code=np.where(mp[code]>=0,mp[code],0); share=share[u]; alive=alive[u]
            if own is not None: W=np.where(mp[pcode]>=0,W,0.); pcode=np.where(mp[pcode]>=0,mp[pcode],0)
    return total,parts,int(pos.sum())
_orig=S.preflight_policy_support
def draws(plan): 
    f=getattr(plan.regimen,"has_policy",False); return bool(f) or plan.has_policy or plan.has_tilt
def patched(data,plans,horizons,folds):
    _orig(data,plans,horizons,folds)
    slots=H.path_slots(data,plans,capped=False) if MODE=="hazard" and data.is_survival and H.is_multinode(data) and not later_covariates(data) else None
    for r,p in enumerate(plans):
        if not draws(p): continue
        u,_,n=reach(data,p,max(horizons),slots,r); LOG.append((p.label,u,n))
        if C is not None and u>=C/np.sqrt(n): raise S.LongitudinalError(f"UNSEEN HISTORY {p.label}: no unit; U {u:.4f}, c {u*np.sqrt(n):.2f}")
S.preflight_policy_support=patched
