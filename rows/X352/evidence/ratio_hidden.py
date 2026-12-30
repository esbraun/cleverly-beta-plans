"""Reference for the added variance of a contrast with signed slopes, on the policy records of X334's build (cleverly-tmle `61b1a14a`,
`inference/_hidden.py`). To first order the contrast is b1 psi1 + b0 psi0: (1, -1) for a difference, (1/psi1, -1/psi0) for a log ratio. At
(1, -1) `hidden` is X334's `hidden_variance`. Run this file for the checks."""
import numpy as np
from cleverly.inference._hidden import _cuts,_reach,_gap,_observed,_follower_ratio
from cleverly.inference.delta import reference_quantile
def separable(one,zero,b1,b0,alpha):
    """Trials of a factor at a level, by the sign of b1 N1 + b0 N0. A copy of X334's `_factor_groups` with the slopes on the numerators."""
    tr=one.factors.trials;p=one.population;t=p.target[0];total=p.weights.sum();z=reference_quantile(alpha);out=[];death,event=tr.targeted
    for j,(x,y) in enumerate(zip(one.factors.numerators(),zero.factors.numerators())):
        a,b=one.factor_levels[j],zero.factor_levels[j];s=b1*x+b0*y
        for level,gap in ([(a,np.where(abs(s)<=1e-12*np.maximum(abs(b1*x),abs(b0*y)),0.,s))] if a==b else [(a,b1*x),(b,b0*y)]):
            d=death[:,:t,level];S=np.ones_like(d);S[:,1:]=np.cumprod((1-d[:,:-1])*(1-event[:,:t-1,level]),axis=1);at=(p.nodes[0].taken==level)[:,None]&tr.at_risk[:,:t]
            if j: S=S*(1-d);at=at&~tr.events[0][:,:t]
            Y=tr.events[j][:,:t];res=Y-tr.targeted[j][:,:t,level];pred=tr.initial(level,t)[j];den=tr.bounded[level][:,:t]*S
            for sign in(1,-1):
                mass=p.weights[:,None]*np.maximum(sign*gap,0.);use=mass>0
                if not use.any(): continue
                w=np.divide(mass,den,out=np.zeros_like(mass),where=use);o=np.where(at[use],Y[use],np.nan)
                with np.errstate(divide="ignore"): r=max(_cuts(w[use],mass[use],o,pred[use],alpha),_reach(mass[use]/(tr.raw[level][:,:t]*S)[use],mass[use],o,alpha))
                out.append((j,sign*np.where(at,w*res,0.).sum(1),(r/total/z)**2,None))
    return out
def groups(one,zero,b1,b0,alpha,last_levels=True,pooled=True,natural=False,swap=False,shared=True):
    """(node, signed amount that each unit adds to the curve, variance bound, view of the shared rows). natural: the second mean is that of the
    observed outcome, whose curve gives every residual the weight 1. swap, shared, pooled, last_levels: mutations."""
    if one._factor_pair(zero): return separable(one,zero,b1,b0,alpha)
    p=one.population;total=p.weights.sum();z=reference_quantile(alpha);out=[];K=len(p.nodes);share=p.weights.copy();both=np.ones(len(share),bool);known=np.isfinite(p.outcome)
    H=p.weights.copy();E=np.zeros(len(share))  # full weight of the shared path so far, and what the shared path has added to the curve
    var=lambda r:(r/total/z)**2;levels=[]
    for k,node in enumerate(p.nodes):
        a,b=one.chances[k],zero.chances[k];gaps=_gap(a,b);end=k==K-1
        bd,raw,omitted=one.orders[k] if one.orders else (node.bounded,node.raw,False)
        for lev,gap in enumerate(gaps.T):
            for sign,pol,s in((1,one,b1),(-1,zero,b0)):
                if swap: s=np.copysign(b0 if sign==1 else b1,s)
                use=node.active&(share>0)&(sign*gap>0)
                if not use.any(): continue
                amount=np.where(use,share*(b1*a[:,lev]+b0*b[:,lev] if end else s*abs(gap)),0.);mass=abs(amount);use=mass>0
                if not use.any(): continue
                load=amount/node.bounded[:,lev] if not natural else share*(b1*a[:,lev]/node.bounded[:,lev]+b0)*(amount!=0)
                h=np.where(node.taken==lev,load,0.);e=h*pol.residuals[k];last=_observed(pol.predictions[k],node)
                for j in range(k+1,K):
                    q=p.nodes[j];r=_follower_ratio(pol.chances[j],q);h=h*np.where(q.active,r,1.);e=e+np.where(q.active,h*pol.residuals[j],0.);last=np.where(q.active,_observed(pol.predictions[j],q),last)
                f=(h!=0)&known;y=np.where(f,p.outcome,np.nan);r=0.;pr=pol.predictions[k]
                if not node.continuous:
                    r=_cuts((abs(load) if natural else mass/bd[:,lev])[use],mass[use],y[use],pr[use,lev],alpha)
                    with np.errstate(divide="ignore"): r=max(r,_reach(mass[use]/raw[use,lev],mass[use],y[use],alpha))
                if omitted or node.continuous or not end: r=max(r,_cuts(abs(h[f]),abs(h[f]),y[f],last[f],alpha))
                out.append((k,e,var(r),None))
        low=np.minimum(a,b);ratio=_follower_ratio(low,node)
        if end:  # shared rows: no gap at the last node, at each level, whether or not somebody took it
            taken=node.taken>=0;same=np.where(taken,_observed(gaps,node)==0,False);both&=np.where(node.active,same,True)
            for lev in range(a.shape[1]):
                use=node.active&(share>0)&(gaps[:,lev]==0)&(a[:,lev]>0)
                mass=np.where(use,share*a[:,lev]*abs(b1+b0),0.)
                if mass.sum()==0: continue
                f=use&(node.taken==lev)&known;y=np.where(f,p.outcome,np.nan);pr=one.predictions[k]
                if node.continuous: g=np.where(f,mass/node.bounded[:,lev],0.);r=_cuts(g[f],g[f],y[f],pr[f,lev],alpha)
                else:
                    r=_cuts(mass[use]/bd[use,lev],mass[use],y[use],pr[use,lev],alpha)
                    with np.errstate(divide="ignore"): r=max(r,_reach(mass[use]/raw[use,lev],mass[use],y[use],alpha))
                levels.append((f,var(r)))
        H=H*np.where(node.active,ratio,1.);E=E+np.where(node.active,H*(b1*one.residuals[k]+b0*zero.residuals[k]),0.);lastp=np.where(node.active,_observed(one.predictions[k],node),lastp if k else 0.)
        share=share*np.where(node.active,ratio,0.)
    if shared and abs(b1+b0)>1e-12*max(abs(b1),abs(b0)):
        f=(H>0)&both&known;h=np.where(f,H*abs(b1+b0),0.);views=[]
        if K>1 and pooled and f.any(): views.append([(f,var(_cuts(h[f],h[f],p.outcome[f],lastp[f],alpha)))])
        if last_levels or K==1: views.append(levels)
        if views and any(views): out.append((K-1,np.where(f,E,0.),None,views))
    return out
def hidden(one,zero,b1,b0,alpha=.05,credit=True,nodes=True,**kw):
    if one.splits: return float(np.mean([np.sqrt(hidden(a,b,b1,b0,alpha,credit,nodes,**kw)) for a,b in zip(one.splits,zero.splits)])**2)
    G=groups(one,zero,b1,b0,alpha,**kw)
    if not G: return 0.
    n=one.population.weights.sum();S=sum(e**2 for _,e,_,_ in G);t=sum(e for _,e,_,_ in G);f=np.minimum(1,np.divide(t**2,S,out=np.ones_like(S),where=S>0)) if credit else 1.
    T=np.zeros(max(2,len(one.population.nodes)))
    for k,e,v,views in G:
        if views is None: T[k]+=max(0.,v-np.sum(f*e**2)/n**2)
        else: T[k]+=max(sum(max(0.,v-np.sum((f*e**2)*m)/n**2) for m,v in view) for view in views)  # two readings of the same rows: the larger counts, never both
    return float(np.sqrt(T).sum()**2 if nodes else T.sum())
def observed_mean(taken,known,y,ref,g,full,raw,seen,res_ref,res_obs,pred,b1,b0,kappa=1.,w=1.,alpha=.05):
    """The added variance of b1 psi_ref + b0 psi_obs, the mean of the reference arm and the mean under the natural course, with or without missing
    outcomes. Per level: g the fitted treatment chance before its bound, full and raw the chance of the level and of being observed after and before
    the bounds, seen the chance to be observed that the natural course divides by. Each mean has a targeting step of its own, so a row has two
    residuals: each takes its own load, and the sum is squared. kappa is the slope of a tilted mean of a row in its outcome regression, 1 without a tilt."""
    n=len(taken);w=np.broadcast_to(np.asarray(w,float),(n,));total=w.sum();z=reference_quantile(alpha);T=0.;kappa=np.broadcast_to(kappa,g.shape)
    for a in range(g.shape[1]):
        k=w*kappa[:,a];on=b1*(a==ref);mass=k*abs(on+b0*g[:,a]);l1=k*on/full[:,a];l0=k*b0/seen[:,a];f=(taken==a)&known;o=np.where(f,y,np.nan);use=mass>0
        if not use.any(): continue
        with np.errstate(divide="ignore"): r=max(_cuts(abs(l1+l0)[use],mass[use],o[use],pred[use,a],alpha),_reach((mass/np.where(g[:,a]>0,raw[:,a],1.))[use],mass[use],o[use],alpha))
        e=np.where(f,l1*np.nan_to_num(res_ref)+l0*np.nan_to_num(res_obs),0.);T+=max(0.,(r/total/z)**2-(e**2).sum()/total**2)
    return T
def tilt_check(taken,known,y,ref,g,full,raw,seen,res_ref,res_obs,pred,b1,b0,kappa,pi,gamma,alpha=.05):
    """The added variance of a tilted contrast twice: with the slope kappa (as `observed_mean`) and with the exact change of the tilted mean. Over a cut
    whose m followers show one value, the unseen risk moves from that value by q = 1 - (alpha/2)^(1/m), or by 1 without followers. The slope understates
    the change when gamma > 0 and all followers had the event, or gamma < 0 and none had. Returns both parts and, for the widest exact cut, m and its value."""
    from cleverly.inference.node_variance import hazard_bound
    n=len(taken);z=reference_quantile(alpha);t=np.exp(gamma);mean=lambda u,p:p*u+(1-p)*t*u/(1+(t-1)*u);A=B=0.;where=(0.,np.nan,np.nan)
    for a in range(g.shape[1]):
        on=b1*(a==ref);base=abs(on+b0*g[:,a]);k=kappa[:,a];l1=k*on/full[:,a];l0=k*b0/seen[:,a];f=(taken==a)&known;o=np.where(f,y,np.nan);use=base>0;P=pi[:,a];lin=ex=0.;at=(np.nan,np.nan)
        for order,value in((abs(l1+l0),None),(base*k/raw[:,a],None),(-pred[:,a],0),(pred[:,a],1)):
            ix=np.flatnonzero(use);ix=ix[np.argsort(-order[ix],kind="stable")];c=order[ix];v=o[ix];s_=np.isfinite(v);m=np.cumsum(s_);lo=np.minimum.accumulate(np.where(s_,v,np.inf));hi=np.maximum.accumulate(np.where(s_,v,-np.inf))
            end=np.r_[abs(np.diff(c))>1e-9*np.maximum(abs(c[1:]),abs(c[:-1])),True];hid=(lo==hi) if value is None else (lo==value)&(hi==value)
            for j in np.flatnonzero(end&((m==0)|hid)):
                S=ix[:j+1];q=hazard_bound(int(m[j]),alpha) if m[j] else 1.;lin=max(lin,q*(base*k)[S].sum())
                d=base[S].sum() if m[j]==0 else (base[S]*((1-mean(1-q,P[S])) if lo[j]==1 else mean(q,P[S]))).sum()
                if d>ex: ex=d;at=(m[j],lo[j] if m[j] else np.nan)
        e=np.where(f,l1*np.nan_to_num(res_ref)+l0*np.nan_to_num(res_obs),0.);V=(e**2).sum()/n**2;A+=max(0.,(lin/n/z)**2-V);B+=max(0.,(max(lin,ex)/n/z)**2-V)
        if ex>where[0]: where=(ex,*at)
    return A,B,where[1:]
def chosen(T,V,decisions,F=1.3):
    """X334's flag: with several treatment decisions the part is added only where it raises the SE by over F."""
    return T if decisions<=1 or np.sqrt(1+T/V)>F*(1+1e-9) else 0.
