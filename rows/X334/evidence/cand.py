"""Candidate intervals of a bounded difference, from arrays of summaries. Each returns (low, high)."""
import numpy as np
from scipy.special import expit
from scipy import stats
Z=1.959963984540054;K=2*Z*Z+1
def mover(e1,s1,e0,s0,r,q=Z):
    def lim(p,s):
        with np.errstate(all="ignore"): c=np.log(p/(1-p));h=q*s/(p*(1-p))
        return p-expit(c-h),expit(c+h)-p
    d1,u1=lim(e1,s1);d0,u0=lim(e0,s0);d=e1-e0
    return d-np.sqrt(np.maximum(d1**2+u0**2-2*r*d1*u0,0)),d+np.sqrt(np.maximum(u1**2+d0**2-2*r*u1*d0,0))
def candidates(d,sd,e1,s1,e0,s0,r,a,nu,q=Z):
    k=2*q*q+1
    out={"wald":(d-q*sd,d+q*sd)}
    m=mover(e1,s1,e0,s0,r,q);out["mover"]=m
    out["hull"]=(np.minimum(m[0],d-q*sd),np.maximum(m[1],d+q*sd))
    out["cf"]=(d-sd*(q-a*k),d+sd*(q+a*k))
    out["shift3"]=(d-sd*np.maximum(q-3*q*q*a,0),d+sd*np.maximum(q+3*q*q*a,0))
    out["skew_z"]=(d-sd*np.maximum(q,q-a*k),d+sd*np.maximum(q,q+a*k))
    t=stats.t.ppf(stats.norm.cdf(q),np.maximum(nu,5))
    out["skew_t"]=(d-sd*np.maximum(t,t-a*k),d+sd*np.maximum(t,t+a*k))
    return out
