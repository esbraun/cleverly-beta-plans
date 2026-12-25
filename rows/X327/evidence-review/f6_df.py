"""Finding 6: the implemented degrees of freedom against the exact match, and the coverage of both.
One weighted mean of K rows with normal errors; residuals carry the exact correction."""
import numpy as np
from scipy import stats
from cleverly.inference.cluster import deciding_clusters_df
def exact(w):
    h=w/w.sum(); p=w**2/(w**2).sum(); q=(h**2).sum(); v=1-2*h+q
    M=(np.eye(len(w))-h[:,None]-h+q)
    return 1/np.sum(np.outer(p/v,p/v)*M**2)
print([(round(deciding_clusters_df(np.array(w,float)**2),5), round(exact(np.array(w,float)),5)) for w in ([1,1,1,2],[1]*11+[4],[1]*20+[3])])
r=np.random.default_rng(0)
print("logSD  K | median ratio implemented/exact [5%,95%] | cover implemented, exact, normal | median df | d+1<3 dropped")
for sd in (.25,.5,.75,1.0,1.5):
  for K in (4,6,12,30):
    A=[];ratios=[];dfs=[];drop=0
    for _ in range(400):
      w=r.lognormal(0,sd,K); d=deciding_clusters_df(w**2); e=exact(w)
      if d+1<3: drop+=1; continue
      ratios.append(d/e); dfs.append(d)
      h=w/w.sum(); q=(h**2).sum(); v=1-2*h+q
      y=r.normal(size=(500,K)); m=y@h; res=(y-m[:,None])*h/np.sqrt(v); se=np.sqrt((res**2).sum(1))
      t=np.abs(m/se); A.append([(t<stats.t.ppf(.975,x)).mean() for x in (d,e,1e9)])
    A=np.mean(A,0); print(f"{sd:4} {K:3d} | {np.median(ratios):.3f} [{np.quantile(ratios,.05):.3f},{np.quantile(ratios,.95):.3f}] | {A.round(4)} | {np.median(dfs):.1f} | {drop/400:.2f}")
