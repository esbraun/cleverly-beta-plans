from pathlib import Path
import sys, warnings
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"X422/probes"))
from base import draw, _iptw

def run(i,c,known=True,**kw):
    d,p=draw(i,600,.5)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        a=_iptw(random_state=1,g_bounds=(1e-8,1-1e-8),**kw)
        f=a.fit(d.assign(Y=c*d.Y),outcome="Y",treatment="A",
                **(dict(treatment_probabilities=np.c_[1-p,p]) if known else {})).single()
    e=f.estimates["ate"]
    return f,e,[x.category.__name__ for x in w if "max_iter" in str(x.message)]

if __name__=="__main__":
    from collections import Counter
    for known in (True,False):
        ref=[]
        for c in (1,.01,.002,.0001,1e6):
            counts=Counter()
            delta=[]
            for i in range(20):
                f,e,w=run(i,c,known)
                if c==1: ref.append(e)
                delta.append(abs(e.psi/c-ref[i].psi))
                counts[f.extra["adaptive_iptw"].stop,e.support.label,f.inference_status,tuple(w)]+=1
                if i==0: print(e.psi,(e.std_error,e.ci) if known else None)
            print(known,c,counts,max(delta),flush=True)
