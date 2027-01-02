import os,sys,json,warnings,hashlib
sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
import numpy as np
from tests.unit._capability_sweep_support import KINDS
i,k,tag=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; out={}
def g(f):
    try: return f()
    except Exception as e: return type(e).__name__
for j,(name,kind) in enumerate(KINDS.items()):
    if j%k!=i: continue
    try: r=kind.fit()
    except Exception as e: out[name]="R "+type(e).__name__+str(e)[:300]; continue
    for q,e in (getattr(r,"estimates",None) or {}).items():
        b=getattr(e,"bootstrap",None)
        out[f"{name}|{q}"]=repr([e.psi,g(lambda:e.ci),g(lambda:e.std_error),g(lambda:e.p_value),g(lambda:e._reported_pvalue()),e.inference,bool(e.supplies_inference),g(lambda:b.ci if b else None),g(lambda:(b.ci_lower,b.ci_upper) if b else None),e.support.label,hashlib.md5(np.asarray(e.influence_curve).tobytes()).hexdigest() if e.influence_curve is not None else None])
    for a in("simultaneous","bootstrap_band","bands","band"):
        b=getattr(r,a,None)
        if b is not None and not callable(b): out[f"{name}|{a}"]=repr([g(lambda:np.asarray(getattr(b,x)).tolist()) for x in("lower","upper","critical_value")])
json.dump(out,open(f"/tmp/rv/n-{tag}-{i}.json","w"))
