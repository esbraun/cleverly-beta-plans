"""A mean averaged over folds, each centred on itself: coverage by effective rows per fold. Weights 1 and w with an outcome that moves with them."""
import numpy as np; from scipy.stats import t
r=np.random.default_rng(4)
for V in(5,10):
  for m in(3,5,8,10,12,16,24,40):
    out=[]
    for w,sh in((1,0),(4,1),(4,0),(10,1)):
        N=8000; hi=r.binomial(1,.5 if w<10 else .1,(N,V,m)); W=np.where(hi,w,1.); Y=sh*hi+r.normal(size=(N,V,m))*.5
        s=W.sum(2); f=(W*Y).sum(2)/s; e=f.mean(1); D=(W/s[...,None]*(Y-f[...,None])); se=np.sqrt((D**2).sum((1,2)))/V
        p=.5 if w<10 else .1; T=sh*p*w/(p*w+1-p); k=(s**2/(W**2).sum(2)).min(1); c=np.abs(e-T)<=1.96*se
        q=k>=10; out.append(f"w{w} sh{sh}: {c.mean():.3f} fire {1-q.mean():.2f} silent {c[q].mean() if q.sum()>50 else float('nan'):.3f}")
    print(V,m," | ".join(out))
