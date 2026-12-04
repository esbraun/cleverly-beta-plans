import numpy as np
rng=np.random.default_rng(0); n=1000; al=np.arange(1,10)/10
def S(counts):  # counts per 10 bins -> cumulative
    c=np.cumsum(counts,axis=-1)[...,:9]/n
    return ((c-al)**2).mean(-1)
R=20000; M=199
obs=S(rng.multinomial(n,[0.1]*10,size=R))
null=S(rng.multinomial(n,[0.1]*10,size=(R,M)))
ge=(null>=obs[:,None]).sum(1); gt=(null>obs[:,None]).sum(1)
p=(1+ge)/(M+1)
print("rej rate >= :", (p<=0.05).mean(), " any tie frac:", ((ge-gt)>0).mean())
# binary-only: 2 binary covariates -> 4 cells, r_hat = cell means
