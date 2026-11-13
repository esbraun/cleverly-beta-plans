import numpy as np, pandas as pd
from scipy import stats
d=pd.read_parquet("/tmp/claude-0/-home-user/2bf8a9fd-18b9-5a4b-b74a-ac8292602c8e/scratchpad/fix3/strat_in.parquet")
g=d[d.name=="ey[1][V=2]"]; e=g.est.values; se=g.se.values
print("R", len(e), "SE ratio %.3f  est excess kurtosis %.2f skew %.2f"%(se.mean()/e.std(ddof=1), stats.kurtosis(e), stats.skew(e)))
# sd of ratio estimator at R via delta: var(sd_hat)/sd^2 ~ (k-1)/(4R) with k = kurtosis (non-excess)
k=stats.kurtosis(e)+3
for R in (2000,4000):
    sd_r=np.sqrt((k-1)/(4*R) + (se.std()/se.mean())**2/R)
    print(f"R={R}: approx sd(ratio) {sd_r:.4f}; P(99% lower >= .93) at ratio 1: {stats.norm.sf((.93+2.576*sd_r-1)/sd_r):.4f}; at ratio .97: {stats.norm.sf((.93+2.576*sd_r-.97)/sd_r):.4f}")
# direct resampling: draw R fits, percentile bootstrap 99% lower of ratio, rescaled so true ratio = 1
rng=np.random.default_rng(7); es=e; ses=se/ (se.mean()/e.std(ddof=1))
for R in (4000,):
    ok=0; S=200
    for _ in range(S):
        i=rng.integers(0,len(es),R); E=es[i]; SE=ses[i]
        b=[]
        for _ in range(300):
            j=rng.integers(0,R,R); b.append(SE[j].mean()/E[j].std(ddof=1))
        ok+= np.quantile(b,.005)>=.93
    print(f"resampled (ratio rescaled to 1), R={R}: pass {ok/S:.3f} over {S} sets")
