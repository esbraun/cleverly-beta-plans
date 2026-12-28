"""U and B on every law of the plan, one sample each."""
import proto3 as z; from late2 import *; from policy_arm import *; from dropped import law,q
from cleverly.longitudinal import SDR,LTMLE
from sklearn.linear_model import LinearRegression
def show(t,r,X,l=z.lr): print(t,[(a,h,round(float(u),4),round(float(b),2)) for a,c,h,u,b in z.read(r,X,l) if h==max(f.horizon for f in r.fits.values()) or t.startswith("held")],flush=True)
for st in (0.,.15):
    for m in ("hazard","iter"):
        d=draw_c(2000,1,st); r=fitc(d,mk(*P),m); show(f"late start {st} {m}",r,d[["W"]].values)
for first in (pol(.5),0):
  g=DynamicRegimen("q",(first,Stochastic(q,"second",density_kind="known"))); d=law(0); d=d[d.wt==1].reset_index(drop=True)
  if first==0: d.loc[(d.A1==1)&(d.Y1==0)&(np.arange(len(d))%3==0),"A2"]=1
  for m in ("hazard","iter"):
    kw={} if m=="hazard" else dict(survival_model="iterated_mean",targeting=None,pseudo_learner=LinearRegression())
    r=ltmle({"q":g},"q",[2],**kw).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); show(f"scope first={first==0} {m}",r,d[["W"]].values)
def f1(s,n=2000):
    g=np.random.default_rng(s); w=np.arange(n)%2; a=(g.random(n)<np.where(w,.98,.3)).astype(int); b=a*g.integers(0,2,n); y=g.binomial(1,.05,n); v=g.binomial(1,.18,n)
    return pd.DataFrame(dict(W=w,A1=a,A2=np.where(y,np.nan,b),Y1=y,Y2=np.maximum(y,v)))
def qq(h): p=np.where(np.asarray(h["A1"])==0,.8*np.asarray(h["W"]),.5); return np.c_[1-p,p]
reg=DynamicRegimen("x",(mk(.5,.3,.8).plan[0],Stochastic(qq,"b",density_kind="known")))
for m in ("hazard","iter"):
    d=f1(91); kw=dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression())
    r=LTMLE({"x":reg},horizons=[2],outcome_learner=lr(),treatment_learner=lr(),n_folds=1,random_state=0,simultaneous=False,**kw).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); show("finding 1 "+m,r,d[["W"]].values)
_s=show; exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"held2.py")).read().split("class Alt")[0].replace("import proto2 as proto",""))
for m in ("hazard","iter"):
    kw={} if m=="hazard" else dict(survival_model="iterated_mean",targeting=None,pseudo_learner=LinearRegression())
    r=ltmle({"q":pol(.5)},"q",[1,2],learner=Const(.2),censoring_learner=Const(.8),**kw).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],censoring=["C1","C2"]); _s("held "+m,r,d[["W"]].values)
