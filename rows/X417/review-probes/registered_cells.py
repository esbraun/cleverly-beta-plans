"""Do the registered cells' designs have any link between the two cutoffs? Fresh seeds, the studies' own draws and fits."""
import sys,warnings,zlib; warnings.simplefilter("ignore")
import inspect, numpy as np
from multiprocessing import Pool
import cleverly._model_scope as M
from tests.studies import projection_thin_cells as P, replicate_thin_projections as R, working_model_few_events as W
from tests.studies import working_model_few_events_law as WL
src=inspect.getsource(M._row_support); assert src.count("max(1e-6, tol)")==1
def at(c):
    ns=dict(vars(M)); exec("from __future__ import annotations\n"+src.replace("max(1e-6, tol)",f"max({c}, tol)"),ns); return ns["_row_support"]
F={c:at(c) for c in ("tol","1e-6","1e-4","1e-3")}
REC=[]
def same(a,b):
    return len(np.unique(a))==len(np.unique(b))==len(np.unique(np.c_[a.ravel(),b.ravel()],axis=0))
def hook(*a):
    out={k:f(*a) for k,f in F.items()}; b=out["tol"]
    assert all(np.array_equal(b[1],o[1]) and np.array_equal(b[2],o[2]) for o in out.values())
    REC.append((len(np.unique(b[0])),*[same(b[0],out[k][0]) for k in("1e-6","1e-4","1e-3")])); return out["1e-6"]
M._row_support=hook
def job(j):
    st,name,i=j; REC.clear(); rng=np.random.default_rng([417,5,zlib.crc32((st+name).encode()),i])
    try:
        if st=="few": law=W.CELLS[name].law; WL.fit(law,WL.draw(law,rng))
        else:
            S=P if st=="thin" else R; c=S.CELLS[name]; L=sys.modules[type(c.law).__module__]; L.fit(c.law,L.draw(c.law,rng))
        return st,name,list(REC),None
    except Exception as e: return st,name,list(REC),type(e).__name__+str(e)[:80]
if __name__=="__main__":
    cells=[("thin",k) for k in("packed_ltmle","rows_ltmle","dense50_ltmle","dense100_ltmle","rows_sdr")]+[("rep","ltmle_jkn")]+[("few",k) for k in("ltmle_dose","ltmle_large_dose","sdr_dose","ipsi_dose","survival_dose","survival_late","hazard_dose","dose_spread")]
    N=int(sys.argv[1]); out={}
    with Pool(4) as p:
        for st,k,r,e in p.imap_unordered(job,[(s,k,i) for i in range(N) for s,k in cells]): o=out.setdefault((st,k),[[],[]]); o[0]+=r; o[1]+=[e] if e else []
    for k,(r,e) in sorted(out.items()):
        print(*k,"checks",len(r),"parts",sorted({x[0] for x in r}),"same at 1e-6, 1e-4, 1e-3:",[sum(x[i] for x in r) for i in(1,2,3)],"errors",len(e),e[:1])
