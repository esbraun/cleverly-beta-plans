"""Log-ratio alternation, default solver: does the recoding move the estimate, with the shipped shift test and with one read on the fitted log ratio?"""
import sys,inspect,probe,numpy as np,cleverly.estimators.tmle
from multiprocessing import Pool
T=sys.modules["cleverly.estimators.targeting"];M=sys.modules["cleverly.estimators.tmle"]
old="shift = float(np.max(np.abs(solved - beta))) / (1.0 + float(np.max(np.abs(beta))))"
new="shift = float(np.max(np.abs(contrast.design @ (solved - beta)))) / (1.0 + float(np.max(np.abs(contrast.design @ beta))))"
def f(a):
    s,sc,n=a
    return [probe.job(("binary",n,"log_ratio",sc,"relative","iterative",s,c)) for c in probe.CODE["binary"]]
def show(tag):
    with Pool(4) as p:
        for sc in("pooled","fold"):
          for n in (150,300):
            R=[r for r in p.map(f,[(s,sc,n) for s in range(60)],3) if all(len(x)>2 for x in r)]
            d=np.array([[x[1] for x in r] for r in R]);se=np.array([r[0][2] for r in R]); sp=(d.max(1)-d.min(1))/se
            print(tag,sc,n,len(R),f"spread/SE max {sp.max():.1e}, over 1e-7: {(sp>1e-7).sum()}; warned at some coding {sum(any(x[6] for x in r) for r in R)}")
if __name__=="__main__":
    show("shipped"); src=inspect.getsource(T.solve_with_projection); exec("from __future__ import annotations\n"+src.replace(old,new),T.__dict__); M.solve_with_projection=T.solve_with_projection; show("fitted")
