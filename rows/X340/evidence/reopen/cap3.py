"""The reach of rev 12: numerator sum_t m_t sum_{k>=t} s_k. Iterated-mean fits; categorical nodes."""
import numpy as np
from cleverly.inference.influence import influence_variance
def parts(result,fit,terms=False):
    data=result.data; W=np.asarray(data.weights,float); n=W.size; T=len(fit.steps); rep=result.repeats[0]
    before=np.ones(n,bool); om=np.ones(n); gr=np.ones(n); num=fit.cumulative_numerator; M=[]; S=[]; lo,hi=result.config.g_bounds
    for s in sorted(fit.steps,key=lambda s:s.time):
        t=s.time-1; raw=fit.cumulative_unbounded[:,t]; b=fit.cumulative[:,t]; f=np.asarray(s.trained_on,bool); pol=fit.policy[t] if fit.policy else None
        ok=before&np.isfinite(raw)
        if pol is None or fit.node_ratio is not None:
            miss=np.where(ok,np.maximum(1-raw/np.where(b>0,b,1),0),0)
            if fit.node_ratio is not None: miss=miss*fit.node_ratio[:,t]
        else:
            P=np.asarray(rep.mechanism.treatment_observed[t],float); own=rep.mechanism.treatment[t][fit.regimen.label]
            with np.errstate(all='ignore'): C=np.where((gr>0)&(own>0),raw/(gr*own),1.); C=np.where(np.isfinite(C),C,1.)
            G=(gr*C)[:,None]*P; Gb=np.clip(G,lo,hi); q=np.asarray(pol,float)
            miss=np.where(ok,np.nansum(q*np.maximum(1-G/Gb,0),axis=1),0)
        M.append(float(np.sum((W*om*miss)[ok])/n))
        e=np.asarray(s.pseudo_outcome-s.targeted,float); nt=np.ones(n) if num is None else num[:,t]
        w=(W*nt/np.where(b>0,b,1))[f]; r=float(np.sqrt(np.sum(w*e[f]**2)/np.sum(w))) if w.sum()>0 else 0.
        c=f&(raw<b); rc=0.
        if c.any():
            z=c&(raw<=0)
            v=W[z]*nt[z] if z.any() else (W*nt*(1/np.where(raw>0,raw,1)-1/b))[c]; ee=e[z] if z.any() else e[c]
            if v.sum()>0: rc=float(np.sqrt(np.sum(v*ee**2)/v.sum()))
        S.append(max(r,rc)); before=before&f; om=nt/np.where(b>0,b,1); gr=raw
    tail=np.cumsum(S[::-1])[::-1]; tot=float(np.dot(M,tail))
    return (tot,M,S) if terms else tot
def caps(result):
    data=result.data; F={}; P={}
    for f in result.fits.values(): k=(f.regimen.label,f.cause,f.horizon); F[k]=f; P[k]=parts(result,f)
    out={}
    for nm in result.estimates:
        lab,cause,h=result.parameter_index[nm]; ls=lab.split(' vs ')
        if any((l,cause,h) not in F for l in ls): continue
        cur=F[(ls[0],cause,h)].influence_curve_scaled; tot=sum(P[(l,cause,h)] for l in ls)
        if len(ls)>1: cur=cur-F[(ls[1],cause,h)].influence_curve_scaled
        out[nm]=dict(rms=tot/np.sqrt(influence_variance(cur,data.cluster)),max=tot/np.sqrt(influence_variance(cur,data.cluster)),mass=0)
    return out
