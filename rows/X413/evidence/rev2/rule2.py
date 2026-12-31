"""The count of plan rev 2. Differences from reach.py: d* from a refined search over the true risk; complete blocks of equal weight; the scan runs on all rows and on
the rows with low and with high predictions apart; the bias of limits is signed. python rule2.py builds the table."""
import numpy as np, os
from scipy.stats import norm, poisson
from scipy.interpolate import RegularGridInterpolator
MS=np.array([0,.1,.25,.5,.75,1,1.5,2,3,4,5,7,10,14,20,25]); QS=np.array([.01,.03,.05,.1,.2,.3,.4,.5]); C=norm.ppf(.975); CAP=100.
R1=np.unique(np.r_[0,1/(1+np.exp(-np.linspace(-6,6,81))),1])
def worst(m,d,q):
    m=max(m,1e-9); k=np.arange(0,int(m+8*np.sqrt(m)+12)); A=k[:,None]; B=k[None,:]; s=np.sqrt(1+(d/m)**2*(A*(1-q)**2+B*q*q)); o=(A*(1-q)-B*q)/m
    def f(r):
        r=np.atleast_1d(r); mu=d*((r-q)[:,None,None]-o); p=poisson.pmf(k[None],(m*r)[:,None])[:,:,None]*poisson.pmf(k[None],(m*(1-r))[:,None])[:,None,:]
        return (p*(norm.cdf(mu-C*s)+norm.cdf(-mu-C*s))).sum((1,2))
    v=f(R1); best=v.max()
    for i in np.argsort(-v)[:3]:
        lo,hi=R1[max(i-1,0)],R1[min(i+1,len(R1)-1)]; g=np.linspace(lo,hi,15); w=f(g); j=int(w.argmax()); g=np.linspace(g[max(j-1,0)],g[min(j+1,14)],15); best=max(best,w.max(),f(g).max())
    return best
def solve(a):
    m,q=a; G=np.exp(np.linspace(np.log(.3),np.log(CAP),60)); lo=.3
    for g in G:
        if worst(m,g,q)>.10:
            hi=g
            for _ in range(12):
                mid=(lo+hi)/2; lo,hi=(lo,mid) if worst(m,mid,q)>.10 else (mid,hi)
            return hi
        lo=g
    return CAP
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),"dstar2.npy")
if __name__=="__main__":
    from multiprocessing import Pool
    with Pool(4) as p: T=np.array(p.map(solve,[(m,q) for m in MS for q in QS],chunksize=2)).reshape(len(MS),len(QS))
    np.save(F,T); O=np.load("dstar.npy"); print(QS)
    for i,m in enumerate(MS): print(m,np.round(T[i],2),"was",np.round(O[i],2))
    raise SystemExit
I=RegularGridInterpolator((MS,QS),np.log(np.load(F)))
def scan(c,g,h,q,D2,tot,n,R,rho=1.):
    """c weight of a follower as applied, g fitted chance before any limit, h share of the target, q prediction in [0,1] (None: .5), D2 squared curve of these rows, tot its sum over all rows."""
    best=(0.,np.nan,np.nan)
    for part in ((np.ones(len(c),bool),) if q is None else (np.ones(len(c),bool),q<.5,q>=.5)):
        if not part.any(): continue
        k=np.flatnonzero(part); k=k[np.argsort(-c[k],kind="stable")]; cc,gg,hh,dd=c[k],g[k],h[k],D2[k]; qq=np.full(len(k),.5) if q is None else q[k]
        end=np.r_[np.flatnonzero(cc[1:]<cc[:-1]*(1-1e-9)),len(k)-1]          # complete blocks only
        a=np.cumsum(cc*gg)[end]; m=rho*a*a/np.maximum(np.cumsum(cc*cc*gg)[end],1e-300); H=np.cumsum(hh)[end]
        rest=np.sqrt(np.maximum(tot-np.cumsum(dd)[end],1e-12*tot)); qb=np.cumsum(qq*hh)[end]/np.maximum(H,1e-300); qb=np.clip(np.minimum(qb,1-qb),.01,.5)
        ok=m<=25
        if not ok.any(): continue
        r=H[ok]*R/rest[ok]/np.exp(I(np.c_[m[ok],qb[ok]])); j=int(r.argmax())
        if r[j]>best[0]: best=(float(r[j]),float(m[ok][j]),float(H[ok][j]/n))
    return best
def limit_bias(h,g,gb,q,R):
    w=h*(1-g/gb); p,m=np.maximum(w,0),np.maximum(-w,0); return R*max((p*(1-q)+m*q).mean(),(p*q+m*(1-q)).mean())
def half_followers(c,g):
    "expected followers (sum of chances) among the rows that hold half of the expected squared weight"
    v=c*c*g; i=np.argsort(-v,kind="stable"); s=v[i].cumsum(); return g[i][:s.searchsorted(s[-1]/2)+1].sum()
