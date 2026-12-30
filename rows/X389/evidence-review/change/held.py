import cleverly as c, numpy as np, pandas as pd, sys
from pathlib import Path
from cleverly.interventions import Incremental
assert Path(c.__file__).parents[2].name == sys.argv[1]
r=np.random.default_rng(8)
f=pd.DataFrame(dict(t=r.integers(1,3,200),e=r.integers(1,3,200),
                    a=r.integers(2,size=200),u=r.normal(size=200),p=.5,q=.5))
for k in [None,{0:"p",1:"q"}]:
    d=c.TimeToEvent("t","e","a",("u",),causes={1:"x",2:"y"},treatment_probabilities=k)
    e=c.CausalStudy(f,design=d).identify(c.RegimeMean({"late":(0,Incremental(2.))}))
    try: names=[m.name for m in e.available_methods() if m.available]
    except IndexError: print(bool(k),"IndexError"); continue
    print(bool(k),names)
    for call in [e.planned_fits,e.estimate]:
        errors=[]
        for m in names:
            try: call(method=m)
            except Exception as ex: errors.append(type(ex).__name__)
        print(call.__name__,errors)
