"""Prototype of the history check. import proto; proto.on(n0). proto.cells(...) lists the unseen histories with their demand."""
import numpy as np
from cleverly.longitudinal import sequential as S, hazard as H
from cleverly.longitudinal.data import *
ONESTEP=True; N0=None; LOG=[]; FULLD=[]
def _keys(cols):
    _,k=np.unique(np.column_stack(cols),axis=0,return_inverse=True); return np.asarray(k).reshape(-1)
def observed_form(data,plan,time,rows,pos):
    """Demand by the rows at risk that hold the observed history: {(history, level): (demand, supply)}"""
    masks=plan.masks(data); risk=masks.at_risk(time)&pos; fol=masks.following(time)&pos&rows
    prev=[np.nan_to_num(plan.arm(s) if False else data.node_codes(s),nan=-1.) for s in range(1,time) if data.node_kind(s)=="categorical"] or [np.zeros(data.n)]
    k=_keys(prev); K=k.max()+1; L=len(data.treatment_levels[time-1]); obs=np.nan_to_num(data.node_codes(time),nan=-1.).astype(int)
    q=np.zeros((data.n,L))
    if plan.is_policy_node(time): q[:]=plan.policy_at(time)
    else:
        a=np.nan_to_num(plan.values[:,time-1],nan=0.).astype(int); q[np.arange(data.n),a]=1.
    D=np.zeros((K,L)); 
    for a in range(L): D[:,a]=np.bincount(k[risk],weights=q[risk,a],minlength=K)
    F=np.zeros((K,L)); np.add.at(F,(k[fol],obs[fol]),1.)
    return D,F
def path_form(data,plan,time,rows,pos,slots,r):
    own=np.flatnonzero(slots.owner==r); masks=plan.masks(data); risk,_=H.event_indicators(data)
    risk=risk[:,time-1]&pos; fol=masks.following(time)&pos&rows
    c=slots.cells[:,time-1,:][:,own]; q=slots.q[r][:,own]
    D=np.bincount(c[risk].ravel(),weights=q[risk].ravel(),minlength=slots.n_cells)
    if ONESTEP and time>1:   # the policy's average rate of the level at the history, times the followers at risk there
        p=slots.cells[:,time-2,:][:,own]; Pm=np.bincount(p[risk].ravel(),weights=q[risk].ravel(),minlength=slots.n_cells)
        parent=np.zeros(slots.n_cells,int); parent[c.ravel()]=p.ravel()
        m=np.bincount(slots.observed_cells[masks.at_risk(time)&pos,time-2],minlength=slots.n_cells)
        D=np.where(Pm[parent]>0,D/np.where(Pm[parent]>0,Pm[parent],1),0)*m[parent]
    F=np.bincount(slots.observed_cells[fol,time-1],minlength=slots.n_cells)
    return D,F
def worst(data,plan,horizon,rows=None,slots=None,r=0):
    """largest demand over histories no follower has"""
    rows=np.ones(data.n,bool) if rows is None else rows; pos=np.asarray(data.weights)>0; out=0.
    for t in range(1,horizon+1):
        if data.node_kind(t)!="categorical": continue
        forms=[observed_form(data,plan,t,rows,pos)]
        if slots is not None: forms.append(path_form(data,plan,t,rows,pos,slots,r))
        for D,F in forms:
            m=(F==0)
            if m.any(): out=max(out,float(D[m].max()))
    return out
_orig=S.preflight_policy_support
def patched(data,plans,horizons,folds):
    _orig(data,plans,horizons,folds)
    slots=None
    if MODE=="hazard" and H.is_multinode(data) and not later(data):
        slots=H.path_slots(data,plans,capped=False)
    for r,p in enumerate(plans):
        if not p.has_policy: continue
        FULLD.append(worst(data,p,max(horizons),None,slots,r))
        for fold,rows in S._fit_rows(data,folds):
            w=worst(data,p,max(horizons),rows,slots,r); LOG.append((p.label,fold,w))
            if N0 is not None and w>=N0: raise S.LongitudinalError(f"UNSEEN HISTORY {p.label} fold {fold} demand {w:.1f}")
MODE="hazard"
def later(data):
    from cleverly.longitudinal.hazard_backward import later_covariates
    return bool(later_covariates(data))
S.preflight_policy_support=patched
