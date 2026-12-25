# does design_status on a truncated coefficient change a contrast with a few-deciding one?
exec(open("/home/user/cleverly-beta-plans/rows/X338/evidence/op.py").read().split("def t(n,c)")[0])
from dataclasses import replace
from cleverly.inference.results import _status_before_deciding as B, inference_status as I
from cleverly._inference_status import FEW_DECIDING_UNITS_STATUS as FD,TRUNCATED_CUMULATIVE_STATUS as TR
ks=list(g.estimates); e=dict(g.estimates); print("deciding records:",[bool(e[k].deciding) for k in ks])
for ds in (None,"influence_curve"):
    m={ks[0]:replace(e[ks[0]],inference=TR,design_status=ds),ks[1]:replace(e[ks[1]],inference=FD,design_status="influence_curve")}
    h=replace(g,estimates=m)
    c=h.contrast(lambda v: v[1]-v[0],ks) if True else None
    c=c if hasattr(c,"inference") else list(getattr(c,"estimates",{0:c}).values())[0]
    print("design_status",ds,"| shared:",I(m,ks),"| before deciding:",B(m,ks),"| contrast:",c.inference)
