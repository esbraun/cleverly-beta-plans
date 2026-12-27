import numpy as np
def zstat(curve, omitted, cluster=None, cut=.95):
    """n*L and its z; L = V(D+O)+mean(O)^2 - V(D)/cut^2, on rows or cluster sums."""
    d=np.asarray(curve,float)
    if omitted is None: return 1.0, -np.inf, 0
    o=np.asarray(omitted,float)
    n=len(d); inf=~np.isfinite(o)
    if inf.any():
        m=int(inf.sum()) if cluster is None else len(np.unique(np.asarray(cluster)[inf]))
        return 0.0, np.sqrt(m), m
    if cluster is not None:
        J=int(np.max(cluster))+1
        d=np.bincount(cluster,d,J)*J/n; o=np.bincount(cluster,o,J)*J/n; n=J
    a=d-d.mean(); s=d+o; b=s-s.mean(); ob=o.mean()
    err=(b**2).mean()+n*ob**2
    R=np.sqrt((a**2).mean()/err) if err>0 else 1.0
    psi=b**2+2*n*ob*(o-ob)-a**2/cut**2
    L=err-(a**2).mean()/cut**2
    sd=psi.std()/np.sqrt(n)
    w=o**2; m=(w.sum()**2/(w**2).sum()) if w.any() else 0
    return R, (L/sd if sd>0 else 0.0), m
