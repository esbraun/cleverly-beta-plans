"""Finding 3: labels of two fits seeded by one RandomState."""
from part_b_common import *
s=np.random.RandomState(7)
a=RandomForestRegressor(7,random_state=s);b=RandomForestClassifier(7,random_state=s)
x,y=[fit(a,treatment_learner=b) for _ in range(2)]
k,l=cfg(x,"ate"),cfg(y,"ate")
print("equal configs",k==l,"after load",k==cfg(loads(dumps(x)),"ate"),num(x),num(y)); print(k.learners[0])
rep=refute(x,estimand="ate",n_replicates=3,random_state=1,tests=("placebo",))
t=rep.tests[0]
print("in report text:", "RandomState" in str(rep.summary() if hasattr(rep,"summary") else rep), "in repr(test):","RandomState" in repr(t))
import copy
r2=refute(y,estimand="ate",n_replicates=3,random_state=1,tests=("placebo",))
import dataclasses
for f in dataclasses.fields(t):
    u,v=getattr(t,f.name),getattr(r2.tests[0],f.name)
    try: same=bool(u==v)
    except Exception: same="?"
    if same is not True: print("  test field differs:",f.name,str(u)[:80])
