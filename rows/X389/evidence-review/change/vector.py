import cleverly as c, numpy as np, pandas as pd, sys
from pathlib import Path
from cleverly.interventions import Incremental
assert Path(c.__file__).parents[2].name == sys.argv[1]
r=np.random.default_rng(8)
f=pd.DataFrame(dict(t=r.integers(1,3,200),e=r.integers(1,3,200),
                    a=r.integers(3,size=200),u=r.normal(size=200),p=1/3,q=1/3,z=1/3))
for k in (None,{0:"p",1:"q",2:"z"}):
    d=c.TimeToEvent("t","e","a",("u",),causes={1:"x",2:"y"},treatment_probabilities=k)
    e=c.CausalStudy(f,design=d).identify(c.IncrementalMean((Incremental({2:2.}),)))
    try: names=[m.name for m in e.available_methods() if m.available]
    except IndexError: print(bool(k),"IndexError"); continue
    print(bool(k),names)
    for m in ['parametric_gformula']:
        for call in (e.planned_fits,e.estimate):
            try: call(method=m); print("pass")
            except Exception as ex: print(m,type(ex).__name__,str(ex).split(".")[0])
