"""X351 prototype, not library code: the walk and the declared rules in a coding-free basis. METRIC: gram, sigma or info."""
import numpy as np
from cleverly.fluctuation import _score as S
from cleverly.fluctuation.iterative import Fluctuation,apply_logistic
from cleverly.fluctuation.submodel import fitting_form
import cleverly.estimators.targeting as T
import cleverly.fluctuation.one_step as O
shipped=O.solve_one_step
METRIC="gram"; RULE="joint"; LOG=[]
GROUPS=("msm","effect_modification","effect_modification_ratio","effect_modification_ratio_strata")
def whiten(x,w):
    """T with P_n (x T)'w(x T)=I on the span; column scaled first."""
    a=np.sqrt(w)[:,None]*x; n=len(a)
    d=np.sqrt((a**2).mean(0)); d=np.where(d>0,d,np.inf)
    u,s,vt=np.linalg.svd(a/d/np.sqrt(n),full_matrices=False)
    k=s>1e-10*s[0]
    return (vt[k].T/s[k])/d[:,None]
def joint_ratio(y,q,h,w,mask,stop,rule,T,G):
    r=np.where(mask,y-q,0.)
    if rule=="sample_size":
        n=len(y) if stop.units is None else len(np.unique(stop.units))
        return np.linalg.norm((w*r)@(h@G))/len(y)*stop.span*n  # the plan's G, not the walk's metric
    c,n=S.unit_influence((w*r)[:,None]*(h@T),stop.units)
    s=c.mean(0); cc=c-s
    u,sv,vt=np.linalg.svd(cc/np.sqrt(n-1),full_matrices=False)
    z=vt@s; k=sv>1e-10*max(sv[0],1e-300)
    if np.any(np.abs(z[~k])>1e-14): return np.inf
    return float(np.linalg.norm(z[k]/sv[k])*np.sqrt(n)*min(np.log(n),10.))
def solve(outcome,initial,submodel,weights,observed=None,*,target_weights=False,alpha=.9995,step_size=1e-3,max_steps=20000,tol=1e-10,warn=True,stopping="relative",stop=None,iterate="last"):
    if submodel.group not in GROUPS:
        return shipped(outcome,initial,submodel,weights,observed,target_weights=target_weights,alpha=alpha,step_size=step_size,max_steps=max_steps,tol=tol,warn=warn,stopping=stopping,stop=stop,iterate=iterate)
    y=np.asarray(outcome,float);n=len(y);mask=np.ones(n,bool) if observed is None else np.asarray(observed,bool)
    w=np.asarray(weights,float);H=submodel.observed
    fs,fw=fitting_form(submodel,w,target_weights=target_weights)
    cur=initial.shrunk(alpha)
    base={"gram":fw*mask,"sigma":fw*mask*np.where(mask,(y-cur.observed)**2,0)*1.,"info":fw*mask*cur.observed*(1-cur.observed)}[METRIC]
    if METRIC=="sigma": base=base*fw  # (w h r)^2
    Tm=whiten(fs.observed,base)
    Gm=whiten(fs.observed,fw*mask)
    eps=np.zeros(fs.dim);dx=step_size
    def score(c): 
        s=S.score_columns(y,c.observed,H,w,mask); return s,Tm.T@s
    scale=S.score_scale(H,w,mask); s,z=score(cur);first=s;norm=np.linalg.norm(z)
    trace=[S.relative_score(s,scale)];steps=0;tries=0
    cap=tol if stopping=='relative' else min(tol,1e-10)  # a declared rule does not read a looser tol
    met=lambda:(trace[-1]<=cap and norm<=cap) or (stopping!="relative" and joint_ratio(y,cur.observed,H,w,mask,stop,stopping,Tm,Gm)<=1)
    ok=met()
    while not ok and steps<max_steps and norm>0:
        step=dx*(Tm@(z/norm)); c=apply_logistic(cur,fs,step,alpha); s2,z2=score(c);n2=np.linalg.norm(z2);tries+=1
        if n2>norm:
            dx*=.5
            if dx<1e-14: break
            continue
        eps=eps+step;cur=c;s,z,norm=s2,z2,n2;steps+=1;trace.append(S.relative_score(s,scale));ok=met()
    LOG.append((steps,tries,ok)); th=None;rr=None
    if stopping!='relative':
        from cleverly.fluctuation.iterative import _rule_state
        th,_=_rule_state(y,cur,submodel,w,mask,s,stop,stopping); rr=float(joint_ratio(y,cur.observed,H,w,mask,stop,stopping,Tm,Gm))
    return Fluctuation(epsilon=eps,targeted=cur,score=s,converged=bool(ok),n_iter=steps,trace=tuple(trace),method="one_step",names=submodel.names,score_scale=scale,score_initial=first,failure=None if ok else "max_iter_reached",loglik=0.,absolute_score_weights=S.absolute_score_weights(H,w,mask),stopping=stopping,thresholds=th,rule_ratio=rr)
def install(metric):
    global METRIC; METRIC=metric; T.solve_one_step=solve
