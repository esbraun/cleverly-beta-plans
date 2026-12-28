import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import numpy as np, pytest
import cleverly.learners._settled as Z
from tests.unit._capability_sweep_support import KINDS
from tests.unit._settings_ownership_support import share_as_before
def nums(r):
    out={}
    es=getattr(r,'estimates',None)
    if es is None: return repr(r.summary()) if hasattr(r,'summary') else None
    for k,v in dict(es).items():
        psi=getattr(v,'psi',v); ic=getattr(v,'ic',getattr(v,'influence',None)); var=getattr(v,'variance',None)
        out[k]=(np.asarray(psi).tobytes(), None if ic is None else np.asarray(ic).tobytes(), repr(var))
    return out
bad=[];n=0;t=0
ks=list(KINDS)
part=int(sys.argv[1])
for k in ks[part::3]:
    try: a=KINDS[k].fit()
    except Exception as e: bad.append((k,'err',repr(e)[:80])); continue
    with pytest.MonkeyPatch.context() as p:
        share_as_before(p); p.setattr(Z,'settled',lambda e,m:e)
        b=KINDS[k].fit()
    x,y=nums(a),nums(b); n+=1; t+=len(x) if isinstance(x,dict) else 1
    if x!=y: bad.append((k,'differs'))
print(n,t,bad)
