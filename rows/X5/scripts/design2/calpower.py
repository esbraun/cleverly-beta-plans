import numpy as np
from scipy.stats import norm
Z99=2.5758; H=0.07; c=0.572; R=4000; Rp=1000
s=np.sqrt(c/R); sp=np.sqrt(c/Rp)
def p(rho): return np.clip(norm.cdf((1+H-rho)/s-Z99)-norm.cdf((1-H-rho)/s+Z99),0,1)
print("run spread",round(s,4),"pilot sd",round(sp,4),"pass-region |rho_hat-1| <",round(H-Z99*s,4))
for r in [0.94,0.95,0.96,0.97,0.975,0.98,0.985,0.99,1.0]:
    print(f"per-row pass at rho={r}: {p(r):.3f}")
print("family at all 1:", p(1.0)**27)
# family pass with iid dispersion tau
rng=np.random.default_rng(1)
for tau in [0.0,0.01,0.015,0.02,0.03]:
    rho=1+tau*rng.standard_normal((200000,27))
    print(f"tau={tau}: E family pass={np.mean(np.prod(p(rho),axis=1)):.3f}")
# pipeline: 4 laws: S 9 rows, Sv 6, S0 6, S_cont 6 ; within-law corr of pilot errors
laws=[9,6,6,6]; lab=np.repeat(range(4),laws)
zb=float(norm.ppf(1-0.005/27))
def sim(rho, corr=0.5, M=100000):
    L=len(laws)
    shared=rng.standard_normal((M,L))[:,lab]; own=rng.standard_normal((M,27))
    err=sp*(np.sqrt(corr)*shared+np.sqrt(1-corr)*own)
    hat=rho+err
    rowflag=np.any(np.abs(hat-1)>zb*sp,axis=1)
    means=np.stack([hat[:,lab==k].mean(1) for k in range(L)],1).mean(1)
    pooled_sd=np.sqrt(L*sp**2)/L
    nodes,w=np.polynomial.hermite_e.hermegauss(60); w=w/w.sum()
    pp=(p(means[:,None]+nodes[None,:]*pooled_sd)*w).sum(1)
    flag=rowflag|(pp<0.90)
    fam=np.prod(p(rho))
    # guide fallback: plug-in per row pass at R below 0.90 -> extend
    guideflag=np.any(p(hat)<0.90,axis=1)
    return flag.mean(), fam, guideflag.mean()
base=np.ones(27)
for name,rho in [("all 1",base)]+[(f"S iie at {v}",np.where(np.arange(27)==4,v,1.0)) for v in [0.98,0.97,0.96,0.95,0.94,0.92,0.90]]+[("S rows all 0.97",np.where(lab==0,0.97,1.0))]:
    f,fam,g=sim(rho)
    print(f"{name:18s} P(ready flags)={f:.3f}  P(run family pass)={fam:.3f}  P(run red & not flagged)={(1-f)*(1-fam):.3f}  P(guide-rule flags)={g:.3f}")
