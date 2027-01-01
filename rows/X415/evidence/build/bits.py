"""Print a digest of exact result bytes per route. Pass base or tmle as argument."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
import numpy as np
import cleverly

assert Path(cleverly.__file__).resolve()==Path(sys.argv[1],"src/cleverly/__init__.py").resolve()
m=runpy.run_path("tmle/tests/unit/test_estimator_invariances.py")
def records(a):
    warnings=sorted(m["stored"](a).items())
    return [m["metadata"](a),warnings]
for r in m["ROUTES"]:
    name=r.name
    ch="W" if name=="gformula" else "S"
    a,w,folds=m["fit"](name,ch,m["prepare"](name,ch))
    parts=[records(a),sorted((x.__name__,n) for x,n in w.items())]
    if hasattr(a,"in_sample"):
        parts.append(np.asarray(a.in_sample).tobytes().hex())
        a=a.fit
        parts.append(records(a))
    if name!="curve_ep":
        for key,e in sorted(m["estimates"](a).items()):
            x,reason=m["values"](e)
            parts.append((key,records(e),reason,x.tobytes().hex()))
    parts.append([v.tobytes().hex() for v in folds])
    print(name,hashlib.sha256(json.dumps(parts,default=str,sort_keys=True).encode()).hexdigest(),flush=True)
