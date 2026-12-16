import warnings, numpy as np, pandas as pd, sys
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly import _cost_check
n=int(sys.argv[1]); rng=np.random.default_rng(1); W=rng.normal(size=(n,3)); a=(rng.random(n)<.5).astype(float)
t=rng.exponential(1/np.exp(-1.5+0.5*W[:,0]-a)); c=rng.exponential(1/np.exp(-1.9+0*W[:,0]))
f=pd.DataFrame(W,columns=["x0","x1","x2"]); f["A"]=a; f["time"]=np.minimum(t,c); f["event"]=(t<=c).astype(int)
est=ContinuousSurvivalTMLE((0.5,1.0,2.0), random_state=0)
rec=est._planned_fits(f,time="time",event="event",treatment="A",baseline=["x0","x1","x2"])
print(rec.serial_core_hours, rec.serial_wall_hours)
print(rec.serial_work[0].why); print(rec.serial_work[0].options)
_cost_check.LINE_HOURS = 0.0
class Stop(Exception): pass
import cleverly.survival.engine as E
E.ContinuousSurvivalTMLE._initial = lambda *a, **k: (_ for _ in ()).throw(Stop())
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    try: est.fit(f,time="time",event="event",treatment="A",baseline=["x0","x1","x2"])
    except Stop: pass
print([str(x.message) for x in w if x.category.__name__=="CostWarning"])
