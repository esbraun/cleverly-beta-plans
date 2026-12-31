"""The candidate count for small groups. A prefix S of the rows ranked by weight (largest first) has m expected followers and holds a
share s of the target. If the outcome model is wrong there, how often can the interval miss? Fires when that can exceed 10%."""
import numpy as np, os
from scipy.interpolate import RegularGridInterpolator
from miss2 import worst
MS=np.array([0,.1,.25,.5,.75,1,1.5,2,3,4,5,7,10,14,20,25]); QS=np.array([.01,.03,.05,.1,.2,.3,.4,.5]); LINE=.10
def solve(m,q):
    lo,hi=0.,.5
    while worst(m,hi,q)[0]<=LINE:
        lo,hi=hi,hi*1.5
        if hi>400: return np.inf
    for _ in range(25):
        mid=(lo+hi)/2
        lo,hi=(lo,mid) if worst(m,mid,q)[0]>LINE else (mid,hi)
    return hi
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),"dstar.npy")
def table():
    if not os.path.exists(F): np.save(F,np.array([[solve(m,q) for q in QS] for m in MS]))
    return np.load(F)
T=table(); I=RegularGridInterpolator((MS,QS),np.log(np.minimum(T,400)))
def scan(c,g,h,q,D,R):
    """c: weight of a follower as the fit applies it (h over the limited chance); g: fitted chance to follow before any limit;
    h: the row's part of the target (1 for a mean); q: prediction scaled to [0,1]; D: curve; R: outcome range on the scale of the estimate. Returns largest d/d*, with its m, share."""
    n=len(D)
    k=np.argsort(-c,kind="stable"); c,g,h,q,D2=c[k],g[k],h[k],q[k],D[k]**2
    a=np.cumsum(c*g); m=a**2/np.maximum(np.cumsum(c*c*g),1e-300); s=np.cumsum(h)/n
    rest=np.sqrt(np.maximum(D2.sum()-np.cumsum(D2),1e-12*D2.sum()))/n
    qb=np.cumsum(q*h)/np.maximum(np.cumsum(h),1e-300); qb=np.clip(np.minimum(qb,1-qb),.01,.5)
    ok=np.flatnonzero(m<=25)
    if not len(ok): return 0.,np.nan,np.nan
    d=s[ok]*R/rest[ok]; r=d/np.exp(I(np.c_[m[ok],qb[ok]])); j=int(np.argmax(r))
    return float(r[j]),float(m[ok][j]),float((ok[j]+1)/n)
if __name__=="__main__": print("m\\q",QS); [print(m,np.round(T[i],2)) for i,m in enumerate(MS)]
