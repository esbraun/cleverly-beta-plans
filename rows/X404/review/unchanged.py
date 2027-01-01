"""Hash of 216 estimates at spacing 1 and of user callbacks. Run on two source trees and compare."""
import sys,hashlib; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'probes'))
from check import *
from cleverly.longitudinal import DynamicRegimen
from dataclasses import fields
rule=lambda h:(np.asarray(h["W1"])>0).astype(int)
H=hashlib.sha256(); k=0
def add(x):
    global k; k+=1
    for v in (x.psi,x.variance,x._added,*x.plugin_interval,x._plugin_wald_test(.1).pvalue): H.update(np.float64(v).tobytes())
    H.update(np.asarray(x.influence_curve).tobytes()); H.update(repr((x.interval_scale,x.inference,x.support.label,x.support.reason,x.bounds,[c.name for c in x.components or ()])).encode())
for P in ({"never":0,"always":1},{"early":(1,0),"always":(1,1)},{"rule":DynamicRegimen("rule",(rule,rule),rule_kind="known"),"always":(1,1)}):
  for o in ({},dict(repeats=3),dict(n_folds=1)):
    a=LTMLE(P,restricted_horizons=(2,3),**(OPTS|dict(n_folds=5,random_state=7)|o)).fit(make_longitudinal_survival(n=200,seed=3)[0],**COLS)
    for e in a.estimates.values(): add(e)
    u,v=P; n=[f"risk_regimen[{p} @ t=1]" for p in P]
    for t in (2,3): add(a.rmtl(u,t,versus=v)); add(a.rmst(v,t,versus=u))
    for d in (1,100): add(a.contrast(lambda p:d*(p[0]-p[1]),n))
print(k,H.hexdigest()[:16])
