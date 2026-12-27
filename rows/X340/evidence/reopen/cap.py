import numpy as np
from cleverly.inference.influence import influence_variance
def parts(fit,data):
    """bias cap pieces of a static or rule plan's fit: list of (mass, rms all, rms clipped), and the curve."""
    W=np.asarray(data.weights,float); n=W.size; tot={'rms':0.,'max':0.,'mass':0.}
    before=np.ones(n,bool); gprev=np.ones(n)
    for s in sorted(fit.steps,key=lambda s:s.time):
        t=s.time-1; raw=fit.cumulative_unbounded[:,t]; b=fit.cumulative[:,t]; f=np.asarray(s.trained_on,bool)
        ok=before&np.isfinite(raw)
        m=float(np.sum(W[ok]/gprev[ok]*(1-raw[ok]/b[ok]))/n)
        e=(s.pseudo_outcome-s.targeted); w=W[f]/b[f]
        r=float(np.sqrt(np.sum(w*e[f]**2)/np.sum(w)))
        c=f&(raw<b); rc=float(np.sqrt(np.mean(e[c]**2))) if c.sum()>=1 else 0.
        tot['mass']+=m; tot['rms']+=m*r; tot['max']+=m*max(r,rc)
        before=before&f; gprev=np.where(b>0,b,1)
    return tot
def caps(result,data=None):
    from cap import parts
    data=result.data; P={}; F={}
    for f in result.fits.values():
        for k in ((f.regimen.label,f.cause,f.horizon),): F[k]=f; P[k]=parts(f,data)
    out={}
    for nm in result.estimates:
        lab,cause,h=result.parameter_index[nm]; ls=lab.split(' vs ')
        if any((l,cause,h) not in F for l in ls): continue
        cur=F[(ls[0],cause,h)].influence_curve_scaled; use=[P[(l,cause,h)] for l in ls]
        if len(ls)>1: cur=cur-F[(ls[1],cause,h)].influence_curve_scaled
        se=np.sqrt(influence_variance(cur,data.cluster))
        out[nm]={k:sum(u[k] for u in use)/(se if k!='mass' else 1) for k in ('mass','rms','max')}
    return out
