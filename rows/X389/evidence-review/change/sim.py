from cleverly.interventions import Incremental
import numpy as np, pandas as pd, cleverly as c, sys
from pathlib import Path
assert Path(c.__file__).parents[2].name == sys.argv[1]
rng=np.random.default_rng(17)
def effect(cluster=False,n=400):
    a=rng.integers(2,size=n)
    u=rng.normal(size=n)
    y=rng.random(n)
    t=1+(y>.1-.02*a).astype(int)+(y>.3+.1*a)+(y>.4+.4*a)
    f=pd.DataFrame(dict(a=a,u=u,p=.5,t=np.minimum(t,3),e=(t<=3).astype(int),id=np.arange(n)//4))
    d=c.TimeToEvent("t","e","a",("u",),cluster="id" if cluster else None,treatment_probabilities={0:"p",1:"q"})
    f["q"]=.5
    return c.CausalStudy(f,design=d).identify(c.IncrementalMean((Incremental(2.),))),a,t
e,a,t=effect()
print([(r.name,r.only) for r in e.available_methods() if r.available])
for m in ["ipw","tmle","gcomp"]:
    try:
        r=e.estimate(method=m,cross_fit=False,random_state=1)
        x=list(r.estimates.values())[-1]
        print(m,x.__dataclass_fields__.keys(),x.psi,x.se,x.support)
    except Exception as ex: print(type(ex),str(ex)[:350])
