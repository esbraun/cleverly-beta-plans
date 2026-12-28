import proto2 as proto
from late2 import *
for st in (0.,.15):
  for m in ("hazard","iter"):
    proto.MODE=m; proto.LOG.clear(); fitc(draw_c(2000,1,st),mk(*P),m); print("late start",st,m,[(a,round(u,4),round(u*n**.5,2)) for a,u,n in proto.LOG])
from policy_arm import *
from dropped import law,q,Alt
for first in (pol(.5),0):
  r=DynamicRegimen("q",(first,Stochastic(q,"second",density_kind="known")))
  for m in ("hazard","iter"):
    proto.MODE=m; proto.LOG.clear(); d=law(0); d=d[d.wt==1].reset_index(drop=True)
    if first==0: d.loc[(d.A1==1)&(d.Y1==0)&(np.arange(len(d))%3==0),"A2"]=1
    kw={} if m=="hazard" else dict(survival_model="iterated_mean",targeting=None,pseudo_learner=LinearRegression())
    try: table(ltmle({"q":r},"q",[2],**kw).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]))
    except Exception as e: print(type(e).__name__,str(e)[:100])
    print("scope",first==0,m,[(a,round(u,4),round(u*n**.5,2)) for a,u,n in proto.LOG])
