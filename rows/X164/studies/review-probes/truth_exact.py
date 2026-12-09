import numpy as np, sys
sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X164/probes')
import _law5
ex=lambda x:1/(1+np.exp(-x))
x,wq=np.polynomial.hermite_e.hermegauss(120); wq=wq/wq.sum()
def exact(a,T=5):
    py=np.zeros_like(x)  # P(Y_{t-1}=1 | W)
    ap=0.0; out=[]
    for t in range(1,T+1):
        tot=np.zeros_like(x)
        for yp,pp in ((1,py),(0,1-py)):
            pl=ex(0.3*x+0.6*yp-0.4*ap-0.2)
            for l,pr in ((1,pl),(0,1-pl)):
                tot+=pp*pr*ex(-0.5+0.8*a+0.5*l+0.9*yp+0.3*x)
        py=tot; ap=a; out.append((wq*py).sum())
    return out
tr=_law5.truth(); tr2=_law5.truth(seed=777)
for a,nm in ((1,'always'),(0,'never')):
    e=exact(a)
    for t in range(1,6):
        k=f"ey_regimen[{nm} @ t={t}]"; print(k, round(e[t-1],6), round(tr[k],6), round(tr2[k],6), f"diff {tr[k]-e[t-1]:+.6f}")
ea,en=exact(1),exact(0)
print("contrast t=5 exact", ea[4]-en[4], "MC", tr["ate_regimen[always vs never @ t=5]"])
