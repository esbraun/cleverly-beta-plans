from proto import *
from cleverly.validation._learner_assessment import learner_assessment
d,g=law(1000,1); res=fit(d,g); k=list(res.estimates)[0]
try:
    r=learner_assessment(res,estimand=k,plan_only=True)
    for c in r.checks: print(c.name,c.status,c.refits,c.reading[:110])
except Exception as e: print(type(e).__name__,str(e)[:400])
