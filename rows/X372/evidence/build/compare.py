import hashlib, warnings, pickle
from unittest.mock import patch
import numpy as np
from tests.unit import test_hazard_targeting_rules as a, test_hazard_time_varying as b
from tests.unit import test_projection_basis_longitudinal as p, _hazard_walk_support as w

def emit(name, data):
    print(name, hashlib.sha256(pickle.dumps(data,protocol=5)).hexdigest(),flush=True)

for name,walk in w.walks().items():
    if walk.combination is None:
        emit(name,w.walk_records(walk))

from cleverly.exceptions import CapabilityError
def interval(e):
    try: return e.ci
    except CapabilityError: return e.plugin_interval

def check(name,fn):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with patch.object(warnings,"simplefilter"):
            r=fn()
    records=[]
    for f in r.fits.values():
        if f.hazard is not None:
            h=f.hazard
            assert getattr(h,"coding_bound",None) is None
            records.append((h.converged,h.failure,h.n_iter,h.score.tobytes(),h.trace,h.norm_trace,h.rule_ratio))
    estimates=[(k,e.psi,interval(e),e.inference,e.support.label,np.asarray(e.influence_curve).tobytes()) for k,e in r.estimates.items()]
    emit(name,(records,estimates,[(x.category.__name__,str(x.message)) for x in caught]))

for algo in ("iterative","one_step"):
    for rule in ("relative",*p.RULES):
        check(algo+"-"+rule,lambda:a._fit(a.ArmOnly(),targeting=algo,stopping=rule))
for rule in p.RULES:
    check("msm-"+rule,lambda:p.fit(p.uneven(True),**p.HAZARD,stopping=rule,step_size=.02))
check("backward",lambda:b.fit(b.HeldLaw(),b.STATIC))
