"""Part B: at each policy node, the share of the policy's probability, over the rows at risk that follow it, on levels whose estimated probability is below .01."""
import proto,warnings
from late2 import *
from cleverly.longitudinal.sequential import _fit_rows
def shares(r,plan_of=None,lower=.01):
    out={}
    draw=(r.repeats or (r,))[0]; mech=draw.mechanism
    for k,f in draw.fits.items():
        for t,q in enumerate(f.policy or (),1):
            if q is None or t>f.horizon: continue
            risk=r.data.at_risk(f.assignment,t) if f.at_risk_support is None and f.hazard is None else None
            sup=f.at_risk_support if f.at_risk_support is not None else np.ones_like(f.assignment,bool)
            rows=np.isfinite(np.asarray(mech.treatment_observed[t-1])).all(axis=1)&r.data.node_present(t)&(np.all(sup[:,:t-1],axis=1) if t>1 else True)
            g=np.asarray(mech.treatment_observed[t-1])[rows]; out[(f.regimen.label,t)]=round(float((q[rows]*(g<lower)).sum(axis=1).mean()),3)
    return out
def go(tag,r): print(tag,shares(r),flush=True)
for st in (0.,.002,.01,.15):
    for m in ("hazard","iter"):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always"); r=fitc(draw_c(2000,1,st),mk(*P),m,simultaneous=False)
        go(f"start {st} {m} warnings={[x.category.__name__ for x in w if 'plan' in str(x.message)]}",r)
from tests.studies import canonical_hazard_multinode as c, hazard_multinode_properties as p, canonical_stochastic_categorical_ltmle as s
go("study base",c.fit("base",p.draw("base",2000,1))); go("study four",c.fit("four",p.draw("four",2000,1)))
