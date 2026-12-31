"""Weighted observed mean, exact fold algebra (checked against full fits in full.py).
Y = 5 + log-ish function of w + noise, so weight and outcome are related.  Wald t(large)=normal here."""
import numpy as np,sys
from scipy.stats import norm
def ok(m,V,R): return 40000*R*m*m*(m-1)>=8649*(4*R*m+V*(R-1)**2)*(R+m-1)**2
def alt(w,m,V):
    q=w/w.mean(); cv2=(q**2).mean()-1
    return (1-2*q.max()/m+(1+cv2)/m)>=.8649*(1+V*cv2/m)
laws=dict(
 invprob_1to10=lambda r,s:1/r.uniform(.1,1,s),
 lognormal_half=lambda r,s:np.exp(.5*r.normal(size=s)),
 lognormal_1=lambda r,s:np.exp(r.normal(size=s)),
 exponential=lambda r,s:r.exponential(size=s),
 equal_but_one=None)
def draw(law,r,B,n):
    if law=='equal_but_one':
        w=np.ones((B,n)); w[:,0]=1e-3; return w
    return laws[law](r,(B,n))
z=norm.ppf(.975); V=10
for k,law in enumerate(laws):
    r=np.random.default_rng([391,k,9]); big=draw(law,r,1,4_000_000)[0] if law!='equal_but_one' else np.ones(10)
    f=lambda w:np.minimum(w,10)**.5
    truth=5+np.average(f(big),weights=big)
    for n in (200,500,1000,2000,10000):
        B=4000 if n<=2000 else 1500; m=n//V; res=[]
        for b in range(0,B,500):
            w=draw(law,r,500,n); y=5+f(w)+r.normal(size=w.shape)
            W=w.reshape(500,V,m);Y=y.reshape(500,V,m); S=W.sum(2,keepdims=True)
            p=(W*Y).sum(2,keepdims=True)/S; ic=W/S*(Y-p)
            se=np.sqrt((ic**2).sum((1,2)))/V; est=p.mean((1,2))
            sp=(w*y).sum(1)/w.sum(1); sse=np.sqrt(((w*(y-sp[:,None]))**2).sum(1))/w.sum(1)
            R=w.max(1)/w.min(1)
            for i in range(500): res.append((est[i],se[i],ok(float(m),V,R[i]),alt(w[i],m,V),abs(est[i]-truth)<=z*se[i],abs(sp[i]-truth)<=z*sse[i]))
        e,s,o,a,c,cs=np.array(res).T; o=o>0;a=a>0
        g=lambda q:f'{c[q].mean():.3f}' if q.sum()>50 else '  -  '
        print(f'{law:15s} n={n:6d} rows/fold={m:5d} fold cov={c.mean():.3f} stacked={cs.mean():.3f} SE/SD={np.sqrt((s**2).mean())/e.std():.3f} bias/SD={(e.mean()-truth)/e.std():+.2f} | plan shows {o.mean():.3f} cov {g(o)} | pooled-moment rule shows {a.mean():.3f} cov {g(a)}',flush=True)
