import numpy as np
from scipy.special import expit
z=np.linspace(-9,9,20001); w=np.exp(-z*z/2); w/=w.sum()
print("b0 sd | mean E/m sumv/m K/m | at the rule's edge d/m: d/K, (1-F)d/K F=1/4, F=1/16")
for b in (0,-.8,-2,-3.5,-5):
  for s in (1,2.5,4,6):
    p=expit(b+s*z); v=p*(1-p); mu=(w*p).sum(); E=min(mu,1-mu); V=(w*v).sum(); K=V*V/(w*v*v).sum()
    d=.02*min(1,4*E); r=d/K
    print(b,s,f"| {E:.3f} {V:.3f} {K:.3f} | {d:.4f}: {r:.4f} {.75*r:.4f} {15/16*r:.4f}")
