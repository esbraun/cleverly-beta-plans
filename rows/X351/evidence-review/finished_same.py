"""Digest of the numbers of routes that the repair should not touch (first part) and of those it may (second part)."""
import hashlib,warnings,numpy as np,tests.unit.test_projection_basis as P,tests.unit.test_projection_basis_longitudinal as L
from cleverly.fluctuation._score import StopContext
warnings.simplefilter("ignore")
def h(r):
    d=hashlib.sha256()
    for e in r.estimates.values():
        for x in(e.psi,e.plugin_std_error,e.influence_curve): d.update(np.asarray(x,float).tobytes())
    return d.hexdigest()[:12]
D=P.frame("feature")
for sc in("difference","log_ratio","identity","log"):
    for nm,k in P.SCHEMES.items():
        for o in({},dict(targeting="one_step"),dict(targeting="one_step",stopping="scaled_var"),dict(step_bound=.05,stopping="sample_size"),dict(step_bound=.05,step_search=False,iterate="best")):
            try: print("point",sc,nm,*o.values(),h(P.fit(D,**k,**P.axis(sc),**o)))
            except Exception as x: print("point",sc,nm,*o.values(),type(x).__name__)
for o in({},dict(stopping="scaled_var"),dict(iterate="best")): print("means",*o.values(),h(P.fit(D,**o)))
for o in(L.HAZARD,L.HAZARD|dict(stopping="scaled_var"),L.HAZARD|dict(stopping="sample_size"),{},dict(step_bound=.05)): print("longitudinal",*o.values(),h(L.fit(L.frame(),**o)))
