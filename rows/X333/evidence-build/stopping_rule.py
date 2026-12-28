"""R6: spread over four codings of the feature, coefficient shift versus the shipped code of this branch."""
import sys; sys.path.insert(0,'../../X351/evidence')
import probe,numpy as np
from multiprocessing import Pool
import cleverly.estimators.targeting, cleverly.estimators.tmle
T=sys.modules["cleverly.estimators.targeting"]
MINE=T.fitted_shift
def coef(d,o,n): return float(np.max(np.abs(n-o)))/(1+float(np.max(np.abs(o))))
def f(a):
    tag,s,sc,n=a
    T.fitted_shift=coef if tag=="old" else MINE
    return [probe.job(("binary",n,"log_ratio",sc,"relative","iterative",s,c)) for c in probe.CODE["binary"]]
if __name__=="__main__":
    with Pool(4) as p:
        keep={}
        for tag in("old","new"):
          for sc in("pooled","fold"):
            for n in (150,300):
              raw=p.map(f,[(tag,s,sc,n) for s in range(60)],3)
              keep[tag,sc,n]=raw
              R=[r for r in raw if all(len(x)>2 for x in r)]
              d=np.array([[x[1] for x in r] for r in R]);se=np.array([r[0][2] for r in R]); sp=(d.max(1)-d.min(1))/se
              print(tag,sc,n,len(R),f"spread/SE max {sp.max():.1e}, over 1e-7: {(sp>1e-7).sum()}; warned {sum(any(x[6] for x in r) for r in R)}",flush=True)
        for sc in("pooled","fold"):
          for n in(150,300):
            m=[abs(a[k][1]-b[k][1])/b[k][2] for a,b in zip(keep["old",sc,n],keep["new",sc,n]) for k in range(1) if len(a[k])>2 and len(b[k])>2]
            print("move at coding 0/1, in SE",sc,n,f"max {max(m):.1e}")
