"""The two counts that guide/cautions.md names for poor_overlap, order-free, and nothing else.
half: followers expected among the people who hold half of the weight (the crossing block of equal weight counts by the fraction needed).
unit: people least likely to follow, up to one expected follower in all (same fraction): their share of the target times the outcome range, over the standard error."""
import numpy as np
def blocks(key):
    i=np.argsort(-key,kind="stable"); k=key[i]; return i,np.r_[np.flatnonzero(k[1:]<k[:-1]*(1-1e-9)),len(k)-1]
def upto(key,used,want,target):
    "sum of `want` over the leading rows by `key` until `used` reaches target; the crossing block enters by its fraction"
    i,end=blocks(key); U=np.cumsum(used[i])[end]; W=np.cumsum(want[i])[end]
    if U[-1]<=target: return W[-1]
    j=int(np.searchsorted(U,target)); u0,w0=(U[j-1],W[j-1]) if j else (0.,0.); return w0+(W[j]-w0)*(target-u0)/(U[j]-u0)
def half(c,g): v=c*c*g; return upto(v,v,g,v.sum()/2)
def unit(c,g,h,R,nse,rho=1.): return upto(c,rho*g,h,1.)*R/nse
def limit_bias(h,g,gb,q,E):
    "largest bias of the limits: q in [0,1] and E=1 for a yes/no outcome; q None and E two standard deviations otherwise"
    w=h*(1-g/gb)
    if q is None: return E*np.abs(w).mean()
    p,m=np.maximum(w,0),np.maximum(-w,0); return max((p*(1-q)+m*q).mean(),(p*q+m*(1-q)).mean())
