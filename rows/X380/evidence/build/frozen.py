"""A contrast safeguard after the reported covariance, including any replicate matching."""
from dataclasses import replace
import numpy as np
from scipy.linalg import eigh
from cleverly.inference import _projection_leverage as L

REAL=L.correct
K=1/(1-1/np.sqrt(2))


def cov(x,k):
    return L._reported(x,k.get("cluster"),k.get("centring"),k.get("replicates"))


def fraction(b,f,t):
    # Keep the largest alpha in [0,1] with alpha*(B-KF) <= T.
    # Use B+F+T as metric to handle singular covariance and nulls.
    h=b+f+t
    scale=np.sqrt(np.maximum(np.diag(h),0))
    scale[scale==0]=1
    norm=np.outer(scale,scale)
    d,q=eigh(L._symmetric(h/norm))
    keep=d>1.e-12*max(0,d[-1])
    if not keep.any(): return 1.
    u=q[:,keep]/np.sqrt(d[keep])/scale[:,None]
    v=L._symmetric(u.T@t@u)
    a=L._symmetric(u.T@(b-K*f)@u)
    if np.linalg.eigvalsh(a)[-1]<=1.e-12: return 1.
    try:
        e=eigh(a,v,eigvals_only=True)[-1]
    except np.linalg.LinAlgError:
        # Greatest alpha for which alpha*(B-KF) <= T.
        lo,hi=0.,1.
        for _ in range(52):
            mid=(lo+hi)*.5
            if np.linalg.eigvalsh(mid*a-v)[-1]>1.e-12: hi=mid
            else: lo=mid
        return lo
    return 1/max(1,e)


def stats(first,raw,k):
    d=first.design
    b=cov(first.curve,k)
    f=cov(raw,k)
    t=d.units.total(None if d.form is None else d.form.weight)/len(raw)**2
    return b,f,t,fraction(b,f,t)


def apply(first,raw,k,alpha,anchor=np.sqrt(K)):
    if alpha==1: return first
    y=alpha*first.curve+((1-alpha)*anchor)*raw
    d=first.design
    if d.variance is not None: d=replace(d,variance=cov(y,k))
    return L.Corrected(y,d)


def correct(pieces,jac,n,**k):
    first=REAL(pieces,jac,n,**k)
    raw=L.first_order_curve(pieces,jac,n,k.get("fixed"))
    return apply(first,raw,k,stats(first,raw,k)[-1])


def install(fn=correct):
    from cleverly.inference import influence as I
    from cleverly import effect_curves as EC
    for m in (L,I,EC):
        if hasattr(m,"correct"): m.correct=fn
