"""X151-F5 review R5: true-propensity arm counts (Kish, variance-share) and bound share of the smooth
propensity family logit g = logit(gmin) + b * Phi(w0), n = 2000, 200 draws each (no fits)."""
import numpy as np
from scipy.special import expit, logit
from scipy.stats import norm
rng=np.random.default_rng(2); n=2000
def kish(h): return h.sum()**2/(h**2).sum()
def vsc(h): return (h**2).sum()**2/(h**4).sum()
print("smooth law: logit g = logit(gmin) + b*Phi(w0); treated 1/g count, variance-share count, ATT control count, share g<0.0147")
for gmin in (0.01,0.02,0.03):
  for b in (2,3,4,5):
    kt=[];kc=[];vs=[];sh=[]
    for _ in range(200):
        w=rng.normal(size=n); g=expit(logit(gmin)+b*norm.cdf(w)); A=rng.random(n)<g
        h=1/np.maximum(g[A],0.0147); kt.append(kish(h)); vs.append(vsc(h)); kc.append(kish(g[~A]/(1-g[~A]))); sh.append((g[A]<0.0147).mean())
    print(gmin,b,"gmax %.2f"%expit(logit(gmin)+b),"treated med(p10) %.1f (%.1f)"%(np.median(kt),np.percentile(kt,10)),"vs-count %.1f"%np.median(vs),"ATTctrl %.0f"%np.median(kc),"bound-share(treated) %.2f"%np.mean(sh))
