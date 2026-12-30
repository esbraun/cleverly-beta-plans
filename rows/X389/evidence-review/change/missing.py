import sys, numpy as np, pandas as pd, cleverly as c
from pathlib import Path
from cleverly.interventions import Incremental
assert Path(c.__file__).parents[2].name == sys.argv[1]
r=np.random.default_rng(3)
n=200
y=r.random(n)<.25
f=pd.DataFrame(dict(u=r.normal(size=n),a=r.integers(2,size=n),
    b=np.where(y,np.nan,r.integers(2,size=n)),p=np.where(y,np.nan,.5),
    q=np.where(y,np.nan,.5),y=y.astype(int),z=(y|(r.random(n)<.3)).astype(int)))
d=c.LongitudinalTreatment(("y","z"),("a","b"),("u",),((),()),
    treatment_probabilities={"b":{0:"p",1:"q"}})
e=c.CausalStudy(f,design=d).identify(c.RegimeMean({"late":(0,Incremental(2.))}))
m="parametric_gformula"
print(y.sum(),next(x.available for x in e.available_methods() if x.name==m))
for call in [e.planned_fits,e.estimate]:
    try: call(method=m); print("pass")
    except Exception as ex: print(type(ex).__name__,str(ex).split(".")[0])
