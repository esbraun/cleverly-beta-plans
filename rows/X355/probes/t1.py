import proto
from late2 import *
import late2
for st in (0.,.15):
  for m in ("hazard","iter"):
    proto.MODE=m; proto.LOG.clear(); fitc(draw_c(2000,1,st),mk(*P),m); print("late start",st,m,proto.LOG)
    proto.LOG.clear(); fitc(draw_c(2000,1,st),mk(*P),m,n_folds=5); print("  folds",[round(x[2],1) for x in proto.LOG])
sys_=None
from policy_arm import *
from dropped import law,q,Alt
r=DynamicRegimen("q",(pol(.5),Stochastic(q,"second",density_kind="known")))
for m in ("hazard","iter"):
    proto.MODE=m; proto.LOG.clear(); d=law(0); d=d[d.wt==1].reset_index(drop=True)
    kw={} if m=="hazard" else dict(survival_model="iterated_mean",targeting=None,pseudo_learner=LinearRegression())
    for ln in (Const(),Alt()):
        try: print(m,table(ltmle({"q":r},"q",[2],learner=ln,**kw).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"],weights="wt")))
        except Exception as e: print(m,type(e).__name__,str(e)[:200])
    print(m,proto.LOG)
