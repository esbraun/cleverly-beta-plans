"""Two smallest repairs tried on the plan's prototype (import before routes).
A: a full plan is not closed where main's node supplement covers every follower at the last node.
B: identity-link working model: each coefficient carries its own signed projection weights on the plans' risks."""
import proto, numpy as np
from dataclasses import replace
import cleverly.longitudinal.estimator as E
from cleverly.longitudinal.sequential import boundary_cells
from cleverly import _model_scope
A=B=True
def covered(data,f,rows,H):
    if f.simulation is not None or f.steps is None: return False
    got=np.zeros(len(rows),bool)
    for c in boundary_cells(f):
        r=np.asarray(c.rows,bool)
        if c.time==H and c.mass is not None and (data.event_by(H)[r]==1).all(): got|=r
    return bool(got[rows].all())
old=proto.attach
def attach(data,out,ms=()):
    new=old(data,out,ms)
    if new is out: return out
    H=max(f.horizon for fs in out.contributors.values() for f in fs); ok={}
    for fs in out.contributors.values():
        for f in fs:
            if f.horizon==H and f.simulation is None:
                nd=[x for x in f.scored_nodes if x.time==H][0]
                rows=nd.trained_on&(nd.clever!=0)&(data.weights>0)&data.uncensored_through(H)
                if H>1: rows&=data.event_by(H-1)==0
                ok[f.regimen.label]=ok.get(f.regimen.label,True) and covered(data,f,rows,H)
    est={}
    causes=data.cause_labels
    for k,e in new.estimates.items():
        c=e.closure
        if B and ms and c:
            m,j=[(m,j) for m in ms for j,t in enumerate(m.model.terms) if k==f"msm_regimen[{t}, {m.cause}]"][0]
            if m.model.link=="identity":
                b=_model_scope._loadings(m.model.design,m.model.weights,data.weights).sum(axis=0)[:,j]
                seen={x[0][1]:x[1] for q in new.estimates.values() for x in q.closure if x[0][2]==H}
                c=tuple((f.regimen.label,seen[f.regimen.label],causes.index(f.cause),f.horizon,v) for f,v in zip(m.fits,b) if f.regimen.label in seen)
        if A: c=tuple((key,(s[0],s[1] & (not ok.get(key[1] if isinstance(key,tuple) else key,False))),*rest) for key,s,*rest in c)  # covered: no gap, and no width either
        est[k]=replace(e,closure=c)
    return replace(new,estimates=est)
proto.attach=attach
