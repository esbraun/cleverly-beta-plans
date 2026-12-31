"""Additional witnesses for the amended decision. Run in the same environment as amend.py."""
from amend import *
import amend
from contextlib import contextmanager

# Exercise the report with the same fits and independently perturbed boundary records.
captured=[]
def capture(*args):
    captured.append(args)
    return attach(*args)
proto.attach=capture
result=jk("linearized")
proto.attach=attach
data,out=captured[-1][:2]
keys=[f"cif_regimen[rule, {c} @ t=2]" for c in "PQ"]
for perturb in ("unchanged","tiny","absent","row","node"):
    est=dict(out.estimates)
    if perturb=="node": est[keys[0]]=replace(est[keys[0]],node=None)
    def change(f):
        for c in boundary_cells(f):
            if f.horizon==c.time==2 and f.cause=="P" and f.regimen.label=="rule":
                rows=c.rows.copy()
                if perturb=="row": rows[np.flatnonzero(rows)[0]]=False
                yield c._replace(rows=rows,mass=None if perturb=="absent" else c.mass*1e-30 if perturb=="tiny" else c.mass)
            else: yield c
    amend.boundary_cells=change
    record=attach(data,replace(out,estimates=est))
    hit=proto.combine([record.estimates[k] for k in keys],np.ones(2))[1]
    print(perturb,hit)
    assert hit==(perturb in ("absent","row","node"))
amend.boundary_cells=boundary_cells

# Both plans full. A paid plan's timing spread cannot rescue an unpaid total.
z=ds.copy()
z.loc[z.E2==0,["E2","P2"]]=1
r=seeded(z,"hazard",regimens={**one,"dynamic":RULE})
dyn=[k.replace("rule","dynamic") for k in keys]
early=[k.replace("t=2","t=1") for k in keys]
e=r.contrast(lambda x:x.sum(),dyn+early,gradient=lambda x:np.ones(4))
print("two full",total(r).inference,total(r,"dynamic").inference,e.inference)
assert total(r).supplies_inference and not total(r,"dynamic").supplies_inference and not e.supplies_inference

# H has only Q, P was seen earlier. The all-event cell's value is zero.
z=ds.copy()
late=(z.A==1)&(z.E1==0)
z.loc[late,["P2","Q2"]]=[0,1]
r=seeded(z,"hazard",regimens=one)
print("late Q only",total(r).inference,total(r).plugin_std_error)
assert total(r).supplies_inference
# Row-varying projection weights, no design variation within cell.
mod=replace(design("base"),weights=lambda p,h,x:1+2*np.asarray(x["W"])*(p=="ctl"))
stats.clear()
r=seeded(d,msm=mod,horizons=[2],reference=None)
print("variable projection weights",np.max(stats,0))
assert np.max(stats,0)[2]>1e-4
# The V coefficient in the study has zero total loading per arm.
r=seeded(d,msm=design("extra"),horizons=[2],reference=None)
v=[k for k in r.estimates if "third" in k]
b=np.array([1.,-1.])
e=r.contrast(lambda x:x@b,v,gradient=lambda x:b)
print("V apart",e.inference)
assert not proto.combine([r.estimates[k] for k in v],b)[1]

