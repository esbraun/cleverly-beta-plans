"""X394 independent review: inputs the plan does not name. Seeded."""
import sys, warnings
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]/"probes"))
import numpy as np, pandas as pd, cleverly as c
from sklearn.linear_model import LinearRegression, LogisticRegression
from reproduce import f, cols, opts, name
warnings.simplefilter("ignore")
def show(tag, fn):
    try: print(tag, "->", fn())
    except Exception as e: print(tag, "!!", type(e).__name__, str(e)[:230])
s=c.CausalStudy(f,design=c.LongitudinalTreatment(**cols))
print("## 1 RegimeContrast, colliding label against clean rename, both orders")
for order in (0,1):
    def fit(l):
        d={"never":0,"always":1,l:(1,0)} if order==0 else {"never":0,l:(1,0),"always":1}
        return s.estimate(c.RegimeContrast(d,reference="never",restricted_horizons=(2,)),**opts)
    a,b=fit(name),fit("switch")
    bad=0
    for k,e in b.estimates.items():
        g=a.estimates[k.replace("switch",name)]
        bad+=not(g.psi==e.psi and g.ci==e.ci and g.support.label==e.support.label)
    print(order,len(a.estimates),len(b.estimates),"numbers differing",bad,
          "keys differing",[k for k,v in b.parameter_keys.items() if (a.parameter_keys[k.replace("switch",name)].regimen,a.parameter_keys[k.replace("switch",name)].reference)!=(v.regimen.replace("switch",name),v.reference)])
print("## 2 safe look-alikes through the engine: must stay accepted")
from cleverly.longitudinal.estimator import LTMLE
for d,ref in (({"never":0,"always":1,"never vs always":(1,0)},"never"),({"never":0,"always":1,"always vs never":(1,0)},"always"),({"never":0,"never vs never":1},"never"),({"never":0,"always":1,"always vs Never":(1,0)},"never"),({"never":0,"always":1,"never vs always":(1,0)},"always")):
    def go():
        r=LTMLE(d,reference=ref,restricted_horizons=(2,),**opts).fit(f,**cols)
        want=2*(2*len(d)-1)
        return f"stored {len(r.restricted_index)} of {want}"
    show(f"{list(d)} ref={ref}",go)
