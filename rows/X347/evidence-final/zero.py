import sys; sys.path.insert(0,'/tmp/r')
import fuzz,json
from cleverly.exceptions import *
import numpy as np
for s in range(int(sys.argv[1]),int(sys.argv[2])):
    d,o=fuzz.make(s)
    if o["mode"]!="zero": continue
    o.update(folds=1,reps=1,cluster=False)
    orc=fuzz.oracle(d,o)
    for model in ("hazard","iter"):
        if model=="iter": o=dict(o,b=None)
        r=[]
        for x in (d,d[d.wt>0].reset_index(drop=True)):
            try: r.append(fuzz.cells(fuzz.fit(x,o,model),o))
            except (LongitudinalError,CapabilityError) as e: r.append("REF "+str(e)[:200])
            except Exception as e: r.append("ERR "+str(e)[:80])
        if isinstance(r[0],str) or isinstance(r[1],str):
            t=("both" if isinstance(r[0],str) and isinstance(r[1],str) else "MIXED"); print(json.dumps([model,t,"", "",s,str(r[0])[:200],str(r[1])[:200]])); continue
        for k in r[0]:
            a,b=r[0][k],r[1][k]; dp=abs(a[0]-b[0]); 
            print(json.dumps([model,orc[k],a[1],b[1],s,dp,a[0],b[0],float.fromhex(a[3]),float.fromhex(b[3]),o["learner"],o["T"],o["K"]]),flush=True)
