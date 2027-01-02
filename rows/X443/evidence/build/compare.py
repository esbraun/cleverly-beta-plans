import hashlib
import warnings
import numpy as np
from cleverly.estimators.serialize import dumps, loads
from cleverly.longitudinal.estimator import _refit_bound
from tests.unit.test_level_bound import spaced, _gain
from tests.unit.test_constant_level import _event_paths

def digest(value):
    return hashlib.sha256(repr(value).encode()).hexdigest()

def record(p):
    fields = (p.psi, p.variance, p.std_error, p.ci, p.pvalue) if p.supplies_inference else (p.psi, p.variance)
    return (p.inference, p.support.label, p._level_loss, p.supplies_inference,
            digest((p.support, p.bootstrap, p.bounds)),
            np.asarray([*fields[:3], *fields[3], *fields[4:]] if len(fields)>2 else fields,
                       dtype=float).tobytes().hex(),
            np.asarray([p.acceleration,p.small_sample_df,p._added,p._hidden,p._unit],dtype=float).tobytes().hex(),
            hashlib.sha256(np.asarray(p.influence_curve).tobytes()).hexdigest())

def report(tag, items, ws):
    print(tag,len(items),digest(items),sorted(set((p[0],p[1]) for p in items)),
          len(ws),digest([(w.category.__name__,str(w.message)) for w in ws]),flush=True)
    ws.clear()

with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter("always")
    unit,at=spaced.__wrapped__()
    names = ["risk_regimen[mix @ t=1]", "risk_regimen[fixed @ t=1]"]
    for d in (1,1/3,.1,.5,1/365,1e-6,.7,2,30,365,1e-160):
        r=unit if d==1 else at(d,8 if d==.5 else 0)
        items=[]
        for obj in (r,loads(dumps(r))):
            items.extend(map(record,obj.estimates.values()))
            for order in (names,names[::-1]):
                items.append(record(obj.contrast(lambda x:x[0]-x[1],order)))
                for w in (d,-d):
                    items.append(record(_gain(dict(reversed(obj.estimates.items())),order,w)))
        items.extend(map(record,_refit_bound(obj,obj.repeats[0],(.01,1.)).estimates.values()))
        report(d,items,ws)
    for share in (.3,.5):
        r=_event_paths(share=share)
        names=["risk_regimen[two @ t=3]","risk_regimen[one @ t=3]"]
        items=list(map(record,r.estimates.values()))
        items.extend(record(_gain(r.estimates,names,w)) for w in (.5,-.5,1,-1))
        report(("hazard",share),items,ws)
