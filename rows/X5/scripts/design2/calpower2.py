import numpy as np
from scipy.stats import norm, binom
Z99=2.5758; H=0.07; c=0.572; R=4000; Rp=1000
s=np.sqrt(c/R); sp=np.sqrt(c/Rp)
def p(rho): return np.clip(norm.cdf((1+H-rho)/s-Z99)-norm.cdf((1-H-rho)/s+Z99),0,1)
rng=np.random.default_rng(2)
laws=[9,6,6,6]; lab=np.repeat(range(4),laws); L=4
zb=float(norm.ppf(1-0.005/27))
nodes,w=np.polynomial.hermite_e.hermegauss(60); w=w/w.sum()
for corr in [0.0,0.5,0.8]:
    M=100000
    shared=rng.standard_normal((M,L))[:,lab]; own=rng.standard_normal((M,27))
    hat=1+sp*(np.sqrt(corr)*shared+np.sqrt(1-corr)*own)
    rowflag=np.any(np.abs(hat-1)>zb*sp,axis=1)
    means=np.stack([hat[:,lab==k].mean(1) for k in range(L)],1).mean(1)
    pp=(p(means[:,None]+nodes[None,:]*(sp/2))*w).sum(1)
    # coverage test, independent-ish binomial per row at 1000 draws
    cov=binom.rvs(1000,0.95,size=(M,27),random_state=rng)/1000
    band=zb*np.sqrt(0.95*0.05/1000)
    covflag=np.any(np.abs(cov-0.95)>band,axis=1)
    print(f"corr {corr}: clean pilot: SE-row flag {rowflag.mean():.3f}, pooled flag {(pp<0.9).mean():.3f}, coverage flag (indep) {covflag.mean():.3f}, any {(rowflag|covflag|(pp<0.9)).mean():.3f}")
    print("  pooled predictive at exact mean 1:", round(float((p(1+nodes*(sp/2))*w).sum()),3))
# upper bound on tau from the 400-draw check at n=2000 (9 effect rows)
x=np.array([1.015,0.943,1.031,1.039,1.01,1.027,0.98,0.975,0.989]); m=np.array([.036,.033,.036,.037,.036,.036,.049,.049,.05])
from scipy.stats import chi2
for tau in [0,0.01,0.02,0.03,0.04]:
    q=np.sum((x-1)**2/(m**2+tau**2))
    print(f"tau={tau}: chi2={q:.2f}, P(chi2_9 <= q)={chi2.cdf(q,9):.3f}")
# all 9 rows incl n=8000 (another 9)
x8=np.array([1.078,1.017,1.066,1.064,1.042,1.032,0.997,0.973,0.959]); m8=np.array([.038,.036,.038,.038,.037,.037,.05,.049,.048])
print("n=8000 mean",x8.mean(), "n=2000 mean", x.mean(), "n=500 mean", np.mean([1.043,1.01,1.029,0.983,1.029,0.945,1.045,1.03,1.043]))
