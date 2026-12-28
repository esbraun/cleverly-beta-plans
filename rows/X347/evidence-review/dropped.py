"""The second repeat's law on main: weight-0 rows kept, removed, and one real follower at A2 = 1."""
import warnings; warnings.filterwarnings("ignore")
from policy_arm import *
def law(real=0):
    i=np.arange(400); w,z=i%2,i>=320
    d=pd.DataFrame(dict(W=w,A1=np.where(z,0,np.where(w,1,i//2%2)),A2=z.astype(int),wt=1.*~z,
      Y1=1.*(i//2%5==0),Y2=1.*((i//2%5==0)|(i//2%7==0))))
    ok=d.index[(d.wt==1)&(d.W==0)&(d.Y1==0)][:real]; d.loc[ok,"A2"]=1
    d.loc[d.Y1==1,"A2"]=np.nan
    return d
def q(h):
    p=.9*((np.asarray(h["W"])==1)&(np.asarray(h["A1"])==0)); return np.c_[1-p,p]
class Alt(Const):
    def predict_proba(self,x):
        x=np.asarray(x); p=np.full(len(x),.5) if x.shape[1]<3 else np.where(x[:,-1]>0,.95,.5)
        return np.c_[1-p,p]
r=DynamicRegimen("q",(pol(.5),Stochastic(q,"second",density_kind="known")))
for real in (0,1,20):
  d=law(real)
  for nm,dd in (("kept",d),("removed",d[d.wt==1].reset_index(drop=True))):
    for ln in (Const(),Alt()):
      try: print(real,nm,type(ln).__name__,table(ltmle({"q":r},"q",[2],n_folds=1,learner=ln).fit(dd,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"],weights="wt")),flush=True)
      except Exception as e: print(real,nm,type(ln).__name__,type(e).__name__,str(e)[:260])
