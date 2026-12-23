"""A node bound with a positive lower end: d/K of the scaled regression against d/(4E) read before and after the scaling. Equal weights, m = 4000."""
import numpy as np
r=np.random.default_rng(1); m=4000
for name,(l,u),mix in (("bound (.3,.9), 97% of targets at .30-.31, 3% at .9",(.3,.9),(.97,.01)),("bound (0,.1), targets .01-.09",(0,.1),None)):
    y=np.where(r.random(m)<mix[0],l+mix[1]*r.random(m),u) if mix else .01+.08*r.random(m)
    q=(y-l)/(u-l); p=q.mean(); K=m # even scaled risk
    E=lambda t:min(t.sum()**2/t.sum(),(1-t).sum())
    d=.02*min(m,4*E(y)); print(f"{name}: E before {E(y):.0f}, after {E(q):.0f}; most columns before {d:.0f} (rows bind at 80), after {.02*min(m,4*E(q)):.0f}")
