"""Independent check of rev 2: lognormal limit against rev 1 / a tighter line, stability of the ATT card numbers."""
import numpy as np
from scipy.stats import norm
z=norm.ppf(.975); truth=np.exp(1.5*.25)
for V,m,B in [(5,40,20000),(5,60,10000),(5,80,10000),(5,120,8000),(10,100,6000)]:
    o=[]
    for b in range(0,B,2000):
        r=np.random.default_rng([395,V,m,b]); w=np.exp(.5*r.normal(size=(2000,V,m)))
        for tie in (1,.3):
            y=tie*w+(1-tie**2)**.5*w.std()*r.normal(size=w.shape); tr=tie*truth
            S=w.sum(2,keepdims=True);p=(w*y).sum(2,keepdims=True)/S;se=np.sqrt(((w/S*(y-p))**2).sum((1,2)))/V
            T=w.sum((1,2));q=(w*y).sum((1,2))/T;sq=np.sqrt(((w*(y-q[:,None,None]))**2).sum((1,2)))/T
            wb=w.mean((1,2));c=(w**2).mean((1,2))/wb**2-1;H=w.max((1,2))/wb
            s=1-(2*H-1-c)/m>=.8649*(1+c*V/m)
            o.append(np.c_[np.full(2000,tie),s,abs(p.mean((1,2))-tr)<=z*se,abs(q-tr)<=z*sq])
    o=np.concatenate(o)
    for tie in (1,.3):
        t,s,f,k=o[o[:,0]==tie].T; s=s>0
        print(f'V={V} m={m} correlation {tie}: shown {s.mean():.3f}; all fold {f.mean():.3f} stacked {k.mean():.3f}; shown fold {f[s].mean():.3f} stacked {k[s].mean():.3f}; shown and wrong {(s&(f<1)).mean():.3f}',flush=True)
r=np.random.default_rng(396)
for n,p,V in [(1000,.1,10),(1000,.1,5),(1000,.2,10),(2000,.1,10),(5000,.1,10)]:
    k=r.binomial(n//V,p,(100000,V)); ok=k.min(1)>0; k=k[ok]; s=(k.min(1)>=2)&((1/k**2).sum(1)/(1/k).sum(1)<=.1351); print('ATT',n,p,V,'hidden %.3f'%(1-s.mean()))
