"""Exercise only a scratch copy. Full-support final tilt, fixed first visit."""
from frequency import *
import cleverly.longitudinal.estimator as engine
from dataclasses import replace
assert "scratch" in engine.__file__
original=engine._follow_arms
def prefix(data,fits):
    return original(data,[replace(f,policy=()) for f in fits])
for cls in (IPSI,LTMLE):
    d=sample(0,8,0)
    a,_=fit(cls,d)
    engine._follow_arms=prefix
    b,w=fit(cls,d)
    engine._follow_arms=original
    assert (a.psi,a.std_error)==(b.psi,b.std_error)
    assert b.effective_clusters==8 and b.reference_df==6 and b.supplies_inference
    print(cls.__name__,b.psi,b.std_error,a.ci,b.ci,b.inference,b.support.label,w)
