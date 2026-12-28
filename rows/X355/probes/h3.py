"""Held cells: one follower with an event in a history that many non-followers hold. Prototype flags against the library's."""
from base import *; import tr
class Bump(tr.Bump):
    def predict_proba(self,x):
        x=np.asarray(x); p=self.m.predict_proba(x)[:,1]
        if x.shape[1]==3: p=p+self.d*(x[:,1]==0)
        return np.c_[1-p,p]
import tr; from cleverly.longitudinal import hazard as H
def q1(h): p=np.where(np.asarray(h["W"])==1,.5,1.); return np.c_[1-p,p]
def q2(h): w=np.asarray(h["W"]); a=np.asarray(h["A1"]); p=np.where(a==0,.8*w,.5); return np.c_[1-p,p]
reg=DynamicRegimen("x",(Stochastic(q1,"a",density_kind="known"),Stochastic(q2,"b",density_kind="known")))
n=2000; g=np.random.default_rng(0); w=np.repeat([0,1],1000); a=np.r_[np.zeros(700),np.ones(300),np.zeros(1),np.ones(999)].astype(int); y=np.r_[np.ones(35),np.zeros(665),g.binomial(1,.05,300),1,g.binomial(1,.05,999)].astype(int)
b=a*g.integers(0,2,n); v=g.binomial(1,.18,n); d=pd.DataFrame(dict(W=w,A1=a,A2=np.where(y,np.nan,b),Y1=y,Y2=np.maximum(y,v)))
HI={}; o=H.hazard_inputs if hasattr(H,"hazard_inputs") else None
_h=H._held_cells
def spy(*x): r=_h(*x); HI["held"]=r; HI["keys"]=x[3]; return r
H._held_cells=spy
for m in ("hazard",):
  E=[]
  for D in (0.,.1):
    kw=dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression())
    r=LTMLE({"x":reg},horizons=[2],outcome_learner=Bump(D),treatment_learner=lr(),n_folds=1,random_state=0,simultaneous=False,**kw).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); e=next(iter(r.estimates.values())); E.append(e)
    if D==0:
      nw=z.read(r,d[["W"]].values)[0]; old.CAP.update(z.CAP); od=old.read(r,d[["W"]].values)[0]
      if m=="hazard":
        em,fu,_=HI["held"]; k=HI["keys"]; print("library: cells at visit 1: key of A1=0",set(k[a==0,0]),"empty",em[0].ravel(),"full",fu[0])
  print(m,"U new",round(nw[3],5),"B",round(nw[4],3),"| rev6 U",round(od[3],5),"B",round(od[4],3),"| move",round((E[1].psi-E[0].psi)/.1,5),"psi",round(E[0].psi,6),"se",round(E[0].plugin_std_error,6),E[0].inference)
print("fit.hazard:",type(f:=next(iter(r.fits.values()))).__name__, [k for k in vars(f) if "haz" in k], )
