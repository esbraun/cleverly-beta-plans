"""X151-F5 review R6: true-propensity ATT control counts g/(1-g) for mix-law ATT cells (k, hi), and
for the unbounded smooth logit family (shows why it is not used), 400 / 200 draws (no fits)."""
import numpy as np
from scipy.special import expit
rng=np.random.default_rng(1); n=2000
def kish(h): return h.sum()**2/(h**2).sum()
print("ATT control count, mix law (true g), k, hi -> median (p10,p90)")
for k,hi in [(6,.9),(15,.8),(30,.9),(30,.85),(30,.8),(30,.7)]:
    ks=[]
    for _ in range(400):
        v=np.repeat(np.arange(100)<k,20); g=np.where(v,hi,.02); A=rng.random(n)<g
        ks.append(kish(g[~A]/(1-g[~A])))
    print(k,hi,np.round(np.percentile(ks,[50,10,90]),1))
print("smooth law g=expit(a+b*w0): treated count 1/g, ATT control g/(1-g), share of rows with g<0.0147")
for b in (1.5,2.0,2.5):
  for a in (-5.5,-5,-4.5,-4,-3.5,-3):
    kt=[];kc=[];sh=[]
    for _ in range(200):
        w=rng.normal(size=n); g=expit(a+b*w); A=rng.random(n)<g
        kt.append(kish(1/g[A])); kc.append(kish(g[~A]/(1-g[~A]))); sh.append((g<0.0147).mean())
    print(b,a,"treated",np.round(np.percentile(kt,[50,10]),1),"ctrlATT",np.round(np.median(kc),1),"P(g<bound)",round(np.mean(sh),2), "mean g", round(expit(a+b*rng.normal(size=100000)).mean(),3))
