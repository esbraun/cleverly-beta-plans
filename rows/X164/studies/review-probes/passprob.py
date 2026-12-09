import numpy as np
from scipy.stats import binom
R={2000:3000,8000:3000,32000:4000}
for n,r in R.items():
    p=binom.cdf(np.floor(0.935*r),r,0.95); print(f"n={n} R={r} P(cell<=0.935|0.95)={p:.2e}, any of 6 (indep) {1-(1-p)**6:.2e}")
for c in (0.945,0.94,0.935,0.93,0.925,0.92,0.917):
    print(f"R=4000 true cov {c}: P(cell>=0.935)={1-binom.cdf(np.ceil(0.935*4000)-1,4000,c):.3f}")
for c in (0.92,0.90,0.85,0.83):
    print(f"R=3000 true cov {c}: P(cell<=0.935)={binom.cdf(np.floor(0.935*3000),3000,c):.4f}")
# SE ratio band pass probability as a function of true ratio, R=4000, kurtosis k
rng=np.random.default_rng(1)
def passp(ratio,k=0.16,r=4000,sims=300,cvse=0.033):
    ok=0
    for _ in range(sims):
        if k>0:
            df=4+6/k; z=rng.standard_t(df,r)/np.sqrt(df/(df-2))
        else: z=rng.standard_normal(r)
        se=ratio*(1+cvse*rng.standard_normal(r))
        idx=rng.integers(0,r,size=(1000,r))
        q=np.quantile(se[idx].mean(1)/z[idx].std(1,ddof=1),[.005,.995])
        ok+= (q[0]>=0.93) and (q[1]<=1.07)
    return ok/sims
for ratio in (0.95,0.96,0.97,1.0,1.03,1.04,1.05):
    print(f"SE band pass, R=4000, true ratio {ratio}: k=0.16 {passp(ratio):.3f}; k=1.0 {passp(ratio,k=1.0):.3f}")
