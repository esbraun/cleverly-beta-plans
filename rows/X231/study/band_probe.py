import sys,time,warnings,dataclasses
import numpy as np,pandas as pd
from joblib import Parallel,delayed
from tests.studies import snmm_near_floor as s
from cleverly.exceptions import CleverlyError
def one(name,r):
    c=s.CELLS[name]; t=time.time(); lost={}
    for a in range(400):
        rng=s.sample_rng(name,r,a,s.SMOKE_SEED); f=s.draw(c,rng); k=s._information(c,f)
        if c.kind=="band" and not s.BAND.contains(k):
            lost["outside"]=lost.get("outside",0)+1; continue
        seed=int(rng.integers(2**31))
        try:
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always"); res=s.fit(c,f,seed)
        except CleverlyError as e:
            key=s.refusal_kind(e); key=key if key!="unclassified" else "UNCL "+str(e)[:90]
            lost[key]=lost.get(key,0)+1; continue
        break
    else: return dict(cell=name,r=r,fail=1)
    est=("target",) if c.kind=="band" else s.TARGETS
    nm=s.estimate_names(c); T=s.truths(c); out=dict(cell=name,r=r,k=k,att=a+1,lost=str(lost),nlost=lost,
        warned=any("worth of information" in str(x.message) for x in w), other=";".join(sorted({str(x.message)[:60] for x in w if "worth of information" not in str(x.message)})),
        shown=all(res[n].supplies_inference for n in nm.values()))
    for e in est:
        x=res[nm[e]]; u=s.uncorrected(res,nm[e],f)
        out|={e+"_e":x.psi-T[e],e+"_se":x.std_error,e+"_u":u.std_error,e+"_c":x.ci[0]<=T[e]<=x.ci[1],e+"_uc":u.ci[0]<=T[e]<=u.ci[1]}
    if c.kind=="band" and c.learner=="glm":
        old=s.N_FOLDS
        try:
            s.N_FOLDS=10
            with warnings.catch_warnings():
                warnings.simplefilter("ignore"); y=s.fit(c,f,seed)
            z=s.uncorrected(y,nm["target"],f); out|=dict(e10=y[nm["target"]].psi-T["target"],u10=z.std_error,se10=y[nm["target"]].std_error)
        except CleverlyError: pass
        finally: s.N_FOLDS=old
    out["sec"]=time.time()-t
    return out
if __name__=="__main__":
    out=sys.argv[1]; tasks=[(n,r) for spec in sys.argv[2:] for n,m in [spec.split(":")] for r in range(int(m))]
    t=time.time(); rows=Parallel(n_jobs=3)(delayed(one)(*x) for x in tasks)
    pd.DataFrame(rows).to_pickle(out); print("done",len(rows),time.time()-t)
