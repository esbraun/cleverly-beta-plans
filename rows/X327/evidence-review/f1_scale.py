"""Finding 1: a clustered fit whose second node has a far smaller residual than its first."""
import sys, numpy as np, pandas as pd
from common import *
def panel(ratio, effect=.5, m=100, size=4, seed=0, small="late", equal=True):
    r = np.random.default_rng(seed); n = m*size; g = np.repeat(np.arange(m), size)
    w = r.normal(size=n)
    if equal: a1 = np.tile([0,0,1,1], n//4); a2 = np.tile([0,1,0,1], n//4)
    else: a1 = r.integers(0,2,n); a2 = r.integers(0,2,n)
    l2 = w + a1 + r.normal(size=n)
    y = w + l2 + a1 + effect*a2 + ratio*r.normal(size=n)
    return pd.DataFrame(dict(W=w,A1=a1,L2=l2,A2=a2,Y=y,id=g))
if __name__=="__main__":
 print("ratio   name    clustered se / df     row se    dropped")
for equal in ((True, False) if __name__=="__main__" else ()):
  for k in [0,-2,-3,-4,-4.5,-5,-5.5,-6,-8]:
    d = panel(10.0**k, equal=equal)
    c = fit(d, features=(), id="id", n_folds=5); ro = fit(d, features=())
    for nme in (SECOND, FIRST):
        e = c[nme]; print(f"{equal!s:5} 1e{k:<5} {nme:22s} {e.std_error:.4e} {e.reference_df} {ro[nme].std_error:.4e}  ratio {e.std_error/ro[nme].std_error:.4f} {e.inference}")
