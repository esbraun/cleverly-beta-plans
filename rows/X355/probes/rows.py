"""U*sqrt(n) of every regimen with a policy, on the study case of every longitudinal support row. No fits. rows.py i k: shard i of k."""
import warnings; warnings.filterwarnings("ignore")
import sys, copy, proto2 as proto, numpy as np
from cleverly.longitudinal import sequential as S
from tests.unit import test_measured_targets as T
class Stop(BaseException): pass
_p=proto.patched
def stop(d,p,h,f):
    try: proto.MODE="hazard"; _p(d,p,h,f)
    except S.LongitudinalError: raise
    except Exception: proto.LOG.clear(); proto.MODE="iter"; _p(d,p,h,f)
    raise Stop
S.preflight_policy_support=stop
i,k=int(sys.argv[1]),int(sys.argv[2]); ids=[r.id for r in T.LONGITUDINAL_ROWS][i::k]
for r in ids:
    proto.LOG.clear(); note=""
    try: e,d,s=T._declared(r); e.fit(d,**s)
    except Stop: pass
    except BaseException as x: note=type(x).__name__+" "+str(x)[:80]
    if proto.LOG or note: print(r,note,max(((round(u*n**.5,2),a,n) for a,u,n in proto.LOG),default=""),flush=True)
print("shard done",len(ids))
