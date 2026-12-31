"""First key of each longitudinal property runner at main. argv: part of 2."""
import sys,time,inspect,warnings
from tests.studies.evidence import replication as rep
from tests.studies.evidence.registry import registered
class Done(BaseException): pass
def one(keys,fit_one,**kw):
    k=keys[0]; d=kw.get("draw"); v=fit_one(k,d(k) if d else None)
    if kw.get("validate"):
        e=kw["validate"](v)
        if e: raise ValueError(e)
    raise Done
rep.fit_replicates=one; warnings.simplefilter("ignore")
skip={"refuter-calibration-continuous-survival","longitudinal-incremental-dropout","longitudinal-incremental","deep-ltmle-stack"}
L=[]
for s in registered():
    if s.slug in skip or not s.property_cells: continue
    mods=" ".join(s.modules)
    if "longitudinal/" in mods or "node_variance" in mods: L.append(s)
print(len(registered()),len(L),flush=True)
for s in L[int(sys.argv[1])::2]:
    t=time.process_time(); st="?"
    try:
        m=s.properties(); fn=getattr(m,"generate_property_rows",None)
        if fn is None: st="adapter"
        else:
            p=inspect.signature(fn).parameters
            kw={k:1 for k in("budget","replicates","cap") if k in p}
            if "budget" in kw: kw.pop("replicates",None)
            fn(n_jobs=1,**kw); st="nohook"
    except Done: st="ok"
    except Exception as x: st=type(x).__name__+" "+str(x)[:140]
    print(s.slug,st,round(time.process_time()-t,1),flush=True)
