import sys, numpy as np, pandas as pd
from scipy import stats
z = stats.norm.ppf(.975)
d = pd.read_parquet(sys.argv[1])
print(d.columns.tolist(), d.seed.nunique())
w = d.pivot_table(index="seed", columns="name", values=["est","se","truth","lo","hi"])
e1 = w["est"]["ey[1][V=2]"].values
const1 = (e1 < 1e-3)
print("arm-1 constant share", const1.mean(), const1.sum())
e, se, t = w["est"]["ate[V=2]"].values, w["se"]["ate[V=2]"].values, w["truth"]["ate[V=2]"].values
lo, hi = -1, 1
x = (e-lo)/(hi-lo); xt=(t-lo)/(hi-lo)
le=np.log(x/(1-x)); lt=np.log(xt/(1-xt)); lse=se/((hi-lo)*x*(1-x))
cl = np.abs(le-lt) <= z*lse
print("rare ate range-logit: all shown", cl.mean().round(4), "| withheld-as-miss (inherit arm-1 const)", (cl & ~const1).mean().round(4),
      "| shown-only (non-const)", cl[~const1].mean().round(4), "| coverage among arm-1 const fits", cl[const1].mean().round(3))
def cp_lo(k,n,a=.01): return stats.beta.ppf(a/2,k,n-k+1) if k>0 else 0.
def cp_hi(k,n,a=.01): return stats.beta.ppf(1-a/2,k+1,n-k) if k<n else 1.
# exact pass probability at shown coverage .95 with withheld share w, R=2000
from scipy.stats import binom
def two_sided_exact(p, R, w):
    # S ~ Bin(R,1-w), C|S ~ Bin(S,p); pass: cp_lo(C,R)>=.92 & cp_hi(C,S)<=.98
    tot=0.
    Svals=np.arange(R+1); pS=binom.pmf(Svals,R,1-w)
    keep=pS>1e-12
    Cmin = None
    # lower leg: smallest C with cp_lo(C,R)>=.92
    ks=np.arange(R+1); lo_ok = stats.beta.ppf(.005, np.maximum(ks,1e-9), R-ks+1) >= .92
    cmin = ks[lo_ok].min()
    for S,ps in zip(Svals[keep],pS[keep]):
        C=np.arange(S+1); hi = np.where(C<S, stats.beta.ppf(.995, C+1, np.maximum(S-C,1e-9)), 1.)
        ok = (C>=cmin) & (hi<=.98)
        tot += ps*binom.pmf(C,S,p)[ok].sum()
    return tot
for w_ in (0.0, 0.0003, 0.0157):
    print("exact two-sided pass p=.95 R=2000 w=%.4f:"%w_, round(two_sided_exact(.95,2000,w_),4))
