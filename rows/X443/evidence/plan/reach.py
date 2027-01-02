import warnings
import inspect
import numpy as np
from tests.unit import test_constant_level as fixture
from tests.unit.test_level_bound import spaced
from cleverly.estimators.serialize import loads, dumps
from cleverly.inference.results import linear_functional, transform_estimate, Transform

a,b = [f"risk_regimen[{k} @ t=3]" for k in ("two","one")]
T = Transform.range_logit(-1,1)
def linear(es,c=0,w=-1,v=1):
    return linear_functional(es,{a:v,b:w},constant=c,name="custom",scale="difference",n=es[a].n)
def summary(p):
    return (p.psi,p.inference,p.support.label,p.ci if p.supplies_inference else "-",p._level_loss,p._unit)
def fit(plain=False, **kw):
    src=inspect.getsource(fixture._event_paths).replace("    est._check_levels = not off","")
    if plain:
        src=src.replace(" & ((a == 0) | (k == 2))","")
    ns=vars(fixture).copy()
    exec(src,ns)
    return ns["_event_paths"](**kw)
def audit(r):
    es=r.estimates
    sub=lambda x:x[0]-x[1]
    ids={k:r.contrast(lambda x:x[0],[k],scale="level") for k in (a,b)}
    print("arms",[(bool(es[k]._before_level),es[k].inference) for k in (a,b)])
    for key,p in [("direct",r.contrast(sub,[a,b])),("identity",linear(ids)),
                  ("offset",r.contrast(lambda x:sub(x)+5e-10,[a,b])),
                  ("constant",linear(es,5e-10)),("unequal",linear(es,w=-1+1e-10)),
                  ("near",r.contrast(lambda x:x[0]-(1-1e-8)*x[1],[a,b])),
                  ("tangent",r.contrast(lambda x:sub(x)+(x[0]-r[a].psi)**2,[a,b]))]:
        print(key,summary(p),transform_estimate(p,T).supplies_inference)
if __name__=="__main__":
    for plain in [False,True]:
        for share in [.2,.3,.4]:
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter("always")
                r=fit(plain,share=share)
                print(plain,share,sorted({w.category.__name__ for w in ws}))
                ws.clear()
                audit(loads(dumps(r)))
                print("derived warnings",sorted({w.category.__name__ for w in ws}))
    warnings.simplefilter("ignore")
    r=spaced.__wrapped__()[1](1e-150)
    for k,p in r.estimates.items():
        if p.components:
            print(k,summary(p),len(p._level_records),[q.name for q in p.components])
