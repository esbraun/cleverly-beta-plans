"""Rev 8 rule. cells(fit): signed missing mass s of each unit, one record per visit, treatment history and empty level.
shift(cells, loading) is the one place where terms are summed: within a history and level, units with a loading of one sign
cancel; at a fitted tilt s has two rows, the ends with the raw and with the bounded weight, and the larger absolute sum counts; histories, levels, visits and the two signs of the loading add in absolute value. unit(fit) is kept for scripts that
need an array and is valid only where no tilt visit has signed terms (it returns the mean's own masses). Masses come from the fit's own weights (steps) or from the paths times the unit's own survival (hazard model, several visits, no later covariates).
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
MECH={}       # id(fit) -> the draw's mechanism, for a ratio trim; read() fills it
def used(fit,j):
    """the cumulative weight through visit j that the fit itself uses"""
    return np.asarray(fit.steps[j-1].clever) if fit.steps else np.asarray(fit.hazard_clever)[:,j-1]
def raw(fit,j):
    """the cumulative weight through visit j before its bound and before a ratio trim"""
    if getattr(fit,"ratio_trim",None) is not None:   # clever and cumulative_unbounded can hold the trimmed mechanism, and which one does differs by estimator
        data=CAP["data"]; pl=CAP["plans"][fit.regimen.label]; m=MECH[id(fit)]
        num=np.cumprod(np.asarray(pl.intervention_density(data),float),axis=1)[:,j-1]; b=np.asarray(m._cumulative_with_unbounded(data,pl,(0.,1.))[0])[:,j-1]
        return np.where(pl.masks(data).following(j)&(b>0),num/np.where(b>0,b,1),0.)
    c=np.asarray(fit.steps[j-1].clever) if fit.steps else np.asarray(fit.hazard_clever)[:,j-1]
    a=np.asarray(fit.cumulative)[:,j-1]; b=np.asarray(fit.cumulative_unbounded)[:,j-1]
    return np.where((c!=0)&(b>0),c*a/np.where(b>0,b,1),0.)
def tilt_signed(q,delta,obs,W,Wb):
    """(2, n, L): what one unit passes on per unit of error at each level, at a fitted tilt. The term for the treatment model,
    r(1{A=a}-q_a), always has the weight Wb that the fit uses. The prediction's own part q_a has the raw weight W where the
    earlier regression passes the error on, and Wb where it passes nothing on. Without a binding bound the two rows are equal."""
    p=q/delta; p=p/p.sum(1,keepdims=True); r=np.asarray(delta)[obs]/(p@np.asarray(delta))
    t=-q*r[:,None]; t[np.arange(len(q)),obs]+=r
    return np.stack([W[:,None]*q+Wb[:,None]*t,Wb[:,None]*(q+t)])
def cells_steps(data,plan,fit):
    """[(visit, history group of each unit, level, s)], s without observation weights, 0 off the risk set. s is signed at a fitted tilt."""
    n=data.n; ow=np.asarray(data.weights,float); pos=ow>0; m=plan.masks(data); code=np.zeros(n,int); out=[]
    for k in range(1,fit.horizon+1):
        if _nocat(data,k): L=1; obs=np.zeros(n,int); q=np.ones((n,1))
        else:
            L=len(data.treatment_levels[k-1]); obs=np.nan_to_num(data.node_codes(k)).astype(int); q=np.zeros((n,L)); p=fit.policy[k-1] if fit.policy else None
            if p is not None: q=np.asarray(p,float)
            else: q[np.arange(n),np.nan_to_num(plan.arm(k)).astype(int)]=1
        W=np.ones(n) if k==1 else raw(fit,k-1); Wb=np.ones(n) if k==1 else used(fit,k-1)
        r=m.at_risk(k)&pos; f=m.following(k)&pos
        F=np.bincount((code*L+obs)[f],minlength=(code.max()+1)*L).reshape(-1,L)
        e=F[code]==0; s=tilt_signed(q,plan.tilt_factors(k),obs,W,Wb) if plan.is_tilt_node(k) and k not in KNOWN else W[:,None]*q
        for a in range(L):
            if (e[:,a]&r).any(): out.append((k,code,a,np.where(r&e[:,a],s[...,a],0.)))
        _,code=np.unique(code*L+obs,return_inverse=True)
    return out
def shift(cells,ow,loading=None,by_visit=None):
    """U (loading None) or the coefficient's U: sum over visits, histories, empty levels and signs of the loading of |mean of w*loading*s|"""
    n=len(ow); ow=ow/ow.mean(); l=np.ones(n) if loading is None else loading; t=0.; v={}
    for k,code,a,s in cells:
        for side in (l>0,l<0):
            c=np.max([np.abs(np.bincount(code[side],weights=(ow*l*x)[side],minlength=1)) for x in np.atleast_2d(s)],0)/n; c=c[c>1e-12].sum(); t+=c; v[k]=v.get(k,0.)+c
    return v if by_visit else t
def by_steps(data,plan,fit):
    """array form: each unit's mass where no term is signed; with a fitted tilt, a constant column whose mean is the U of shift()."""
    c=cells_steps(data,plan,fit); ow=np.asarray(data.weights,float); w=ow/ow.mean(); out=np.zeros((data.n,fit.horizon))
    if all(s.ndim==1 for *_,s in c):
        for k,_,_,s in c: out[:,k-1]+=w*s
    else:
        for k,v in shift(c,ow,by_visit=True).items(): out[:,k-1]=v
    return out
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
        y=np.asarray(ev)[:,k-1].reshape(n,-1).max(1)>0; g0=np.asarray(risk)[:,k-1]&pos; A=np.column_stack([X]+obsA)[g0]   # everyone at risk, not the followers
        prev=Sv.copy()
        if y[g0].any() and not y[g0].all():
            g=clone(learner()).fit(A,y[g0])
            for j in range(own.size): Sv[:,j]*=1-g.predict_proba(np.column_stack([X]+[a[:,j] for a in valA]))[:,1]
        elif y[g0].all(): Sv*=0
        # cells that the fit holds at no event, or at an event for sure: as _held_cells, over everyone at risk with the observed history
        c=code[g0]; m1=max(code.max(),pc.max())+1; N=np.bincount(c,minlength=m1); E=np.bincount(c,weights=y[g0],minlength=m1)
        hold1=(N>0)&(E==N); hold0=(N>0)&(E==0); Sv=np.where(hold1[pc],0.,np.where(hold0[pc],prev,Sv))
    return np.array(out).T
def unit(fit,X=None,learner=lr):
    data,plans=CAP["data"],CAP["list"]; plan=CAP["plans"][fit.regimen.label]
    if fit.hazard is not None and H.is_multinode(data) and not later_covariates(data): return by_paths(data,plans,list(plans).index(plan),X,learner)[:,:fit.horizon]
    return by_steps(data,plan,fit)
def read(res,X=None,learner=lr):
    """U and B of every mean of the fit."""
    out=[]; memo={}; MECH.update({id(f):res.repeats[0].mechanism for f in res.fits.values()}) if hasattr(res,"repeats") else None
    for key,f in res.fits.items():
        if not draws(CAP["plans"][f.regimen.label]): continue
        kk=(f.regimen.label,f.horizon)
        if kk not in memo:
            memo[kk]=unit(f,X,learner)
        U=memo[kk][:,:f.horizon].sum(1).mean(); p=f.psi_scaled; se=np.std(f.influence_curve_scaled)/len(f.influence_curve_scaled)**.5
        out.append((f.regimen.label,f.cause,f.horizon,U,U*max(p*(1-p),0)**.5/se))
    return out
