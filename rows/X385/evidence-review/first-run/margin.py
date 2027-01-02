"""How far each draw is from a hit: over every level that the rule reads for a coefficient, the
fewest rows whose outcome differs from the most frequent one. A hit needs 0."""
import sys,warnings;warnings.filterwarnings("ignore")
import cleverly.longitudinal.estimator as e, cleverly.longitudinal.sequential as seq
import numpy as np
from multiprocessing import Pool
log=[]
old=e._level_details
def det(data,fit,support=None):
    h=fit.horizon; r=seq.scored_rows(data,fit)
    y=data.event_by(h,fit.cause) if data.is_survival else data.outcome_at(h)
    r&=np.isfinite(y)
    if support is not None: r=r&support
    if support is not None and len(np.unique(y[r]))>1:
      for t in range(1,h+1):
        if data.is_held_node(t) or data.node_kind(t)!="categorical": continue
        a=data.treatment[:,t-1]
        for c in np.unique(a[r]):
            v=np.unique(y[r&(a==c)],return_counts=True)[1]; log.append((int(v.sum()-v.max()),int(v.sum())))
    return old(data,fit,support)
e._level_details=det
from tests.studies import projection_thin_cells as T, projection_thin_cells_law as TL, working_model_few_events as W, working_model_few_events_law as WL, replicate_thin_projections as R
def go(k):
    n,i=k; log.clear()
    if n in T.CELLS: c,L,r=T.CELLS[n],TL,T.sample_rng(n,i,0)
    elif n in W.CELLS: c,L,r=W.CELLS[n],WL,W.sample_rng(n,i,0)
    else: c,L,r=W.THIN_CELLS[n],TL,W.sample_rng(n,i,0)
    try: L.fit(c.law,L.draw(c.law,r))
    except Exception as x: return n,type(x).__name__
    return n,min(log,default=None)
if __name__=="__main__":
    N=int(sys.argv[1]); C=sys.argv[2:]
    with Pool(4) as p: out=p.map(go,[(c,i) for c in C for i in range(N)],chunksize=4)
    for c in C:
        v=[x for n,x in out if n==c]; ok=[x for x in v if isinstance(x,tuple)]
        m=np.array([x[0] for x in ok]); print(c,"fits",len(ok),"other",len(v)-len(ok),"fewest differing rows: least",m.min() if len(m) else None,"mean",m.mean().round(1) if len(m) else None,"sd",m.std().round(1) if len(m) else None,"level rows least",min((x[1] for x in ok),default=None),flush=True)
