"""One baseline treatment. A level is lost at visit 2: every unit that took it is censored there. The policy still draws it."""
import proto2 as proto
from policy_arm import *
i=np.arange(600); g=np.random.default_rng(0)
d=pd.DataFrame(dict(W=i%2,A=(i//2)%2)); d["C1"]=1; d["Y1"]=(g.random(600)<.1).astype(float)
d["C2"]=np.where(d.Y1==1,np.nan,1.); d.loc[(d.A==1)&(d.Y1==0),"C2"]=0.
d["Y2"]=np.where(d.C2==1,(g.random(600)<.2).astype(float),np.nan)
class Alt(Const):
    def predict_proba(self,x):
        x=np.asarray(x); p=np.where(x[:,-1]>0,.6,.2); return np.c_[1-p,p]
for nm,hz in (("t=2",[2]),("t=1",[1])):
  for m in ("hazard","iter"):
    proto.MODE=m
    for ln in (Const(.2),Alt()):
      proto.LOG.clear(); kw={} if m=="hazard" else dict(survival_model="iterated_mean",targeting=None,pseudo_learner=LinearRegression())
      try:
        r=ltmle({"q":pol(.5)},"q",hz,learner=ln,censoring_learner=Const(.8),**kw).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],censoring=["C1","C2"]); print(nm,m,type(ln).__name__,table(r),proto.LOG)
      except Exception as e: print(nm,m,type(ln).__name__,type(e).__name__,str(e)[:300],proto.LOG)
