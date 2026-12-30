"""Toy of finding 10 and arithmetic of findings 12 and 13. Uses the library's own rule functions."""
import numpy as np
from cleverly.fluctuation._score import StopContext, rule_thresholds, joint_rule_ratio
hc=.25; res=np.array([1.,1,-1,-1]); C=np.array([.75,.75,-.25,-.25])
stop=StopContext(units=None,span=1.0) if "units" in StopContext.__dataclass_fields__ else None
print("score y",(res.mean()-hc),"score per row",(res-C).mean())
for name,c in (("pseudo-response",res-hc),("per-row subtraction",res-C)):
    c=c[:,None]; s=c.mean(0)
    t=rule_thresholds(c,stop,"scaled_var"); r=joint_rule_ratio(s,c,stop,"scaled_var")
    print(f"{name}: sd {c.std(ddof=1):.4f} threshold {t[0]:.4f} score {s[0]:.3f} joint ratio {r:.3f} rule {'met' if r<=1 else 'not met'}")
q,gh,gs,I=.2,.4,.5,1
print("12: today",q/gs*(I-gs),"intended",q/gh*(I-gs),"index in residual too",q/gh*(I-gh))
k=1.235
print("13: mutated both, D+C over D:",np.sqrt(4-3/k**2),"| scaled add-back, span 20:",np.sqrt(1+(k**2-1)/400))
