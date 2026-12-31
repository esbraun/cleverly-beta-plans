"""On the draws the pooled-moment rule shows near its line, how do the fold and the stacked interval do? lognormal(.5) weights, Y = w + noise."""
import numpy as np
from scipy.stats import norm
z=norm.ppf(.975)
truth=np.exp(.5*.5*3)  # E[w^2]/E[w] = exp(1.5 s^2), s=.5
truth=np.exp(1.5*.25)
for V,m,B in [(5,40,40000),(5,60,20000),(10,60,20000),(10,80,12000),(20,80,10000)]:
    out=[]
    for b in range(0,B,2000):
        r=np.random.default_rng([393,V,m,b]); w=np.exp(.5*r.normal(size=(2000,V,m))); y=w+.06*r.normal(size=w.shape)
        S=w.sum(2,keepdims=True);p=(w*y).sum(2,keepdims=True)/S;se=np.sqrt(((w/S*(y-p))**2).sum((1,2)))/V
        T=w.sum((1,2));q=(w*y).sum((1,2))/T;sq=np.sqrt(((w*(y-q[:,None,None]))**2).sum((1,2)))/T
        wb=w.mean((1,2));cv=(w**2).mean((1,2))/wb**2-1;h=w.max((1,2))/wb/m
        out.append(np.c_[(1-2*h+(1+cv)/m)>=.8649*(1+V*cv/m),abs(p.mean((1,2))-truth)<=z*se,abs(q-truth)<=z*sq])
    s,f,t=np.concatenate(out).T.astype(bool)
    print(f'V={V} rows/fold={m}: shown {s.mean():.3f}; all: fold {f.mean():.3f} stacked {t.mean():.3f}; shown: fold {f[s].mean():.3f} stacked {t[s].mean():.3f}; shown and wrong {(s&~f).mean():.3f} against {(~f).mean():.3f} today')
