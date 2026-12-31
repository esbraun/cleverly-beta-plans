"""Worst-case miss rate of a Wald interval when a group with m expected followers has an outcome-model error.
T = [Z + d(1 - rho K/m)] / sqrt(1 + (d rho)^2 K/m^2), K ~ Poisson(m); d = share*error/SE of the rest."""
import numpy as np
from scipy.stats import norm, poisson
c = norm.ppf(.975)
def miss(m, d, rho=1.):
    m=max(m,1e-9); K = np.arange(0, int(m+10*np.sqrt(m)+20)); p = poisson.pmf(K, m)
    mu = d*(1-rho*K/m); s = np.sqrt(1+(d*rho)**2*K/m**2)
    return float((p*(norm.cdf(mu-c*s)+norm.cdf(-mu-c*s))).sum())
if __name__=="__main__":
    ds=[.25,.5,.66,.8,1,1.25,1.5,2,3,5,20]
    print("m     "+" ".join(f"{d:6}" for d in ds)+"   first d with miss>.10")
    for m in [0,.25,.5,1,1.5,2,3,4,5,7,10,15,20,30,50,100]:
        g=np.linspace(0,60,6001); v=np.array([miss(m,d) for d in g[::5]]); k=np.argmax(v>.10) if (v>.10).any() else None
        print(f"{m:5} "+" ".join(f"{miss(m,d):6.3f}" for d in ds), "  ", None if k is None else round(g[::5][k],2), "sup", v.max().round(3))
