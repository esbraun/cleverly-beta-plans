import sys; import proto3 as z; from late import *; from cleverly.longitudinal import SDR
from sklearn.base import BaseEstimator,ClassifierMixin,RegressorMixin
class Bump(ClassifierMixin,BaseEstimator):
    def __init__(self,d=0.): self.d=d
    def fit(self,x,y,sample_weight=None): self.m=LogisticRegression(C=np.inf,max_iter=1000).fit(x,y,sample_weight); self.classes_=self.m.classes_; return self
    def predict_proba(self,x):
        p=self.m.predict_proba(x)[:,1]; x=np.asarray(x)
        if x.shape[1]==3: p=p+self.d*((x[:,1]==0)&(x[:,2]==1))
        return np.c_[1-p,p]
class Sat(RegressorMixin,BaseEstimator):
    def f(self,x): x=np.asarray(x); return np.c_[x,x[:,0]*x[:,-1]]
    def fit(self,x,y,sample_weight=None): self.m=LinearRegression().fit(self.f(x),y,sample_weight); return self
    def predict(self,x): return self.m.predict(self.f(x))
class SatC(ClassifierMixin,BaseEstimator):
    def f(self,x): x=np.asarray(x); return np.c_[x,x[:,0]*x[:,-1]]
    def fit(self,x,y,sample_weight=None): self.m=LogisticRegression(C=1e6,max_iter=2000).fit(self.f(x),y,sample_weight); self.classes_=self.m.classes_; return self
    def predict_proba(self,x): return self.m.predict_proba(self.f(x))
def law(s,n,st,ex=0.):
    g=np.random.default_rng(s); w=np.arange(n)%2; a=(g.random(n)<np.where(w,st,.3)).astype(int); b=a*g.integers(0,2,n); y=g.binomial(1,.05,n); v=g.binomial(1,.18,n)
    return pd.DataFrame(dict(W=w,A1=a,A2=np.where(y,np.nan,b),Y1=y,Y2=np.maximum(y,v)))
def q(h): p=np.where(np.asarray(h["A1"])==0,.8*np.asarray(h["W"]),.5); return np.c_[1-p,p]
reg=DynamicRegimen("x",(mk(.5,.3,.8).plan[0],Stochastic(q,"b",density_kind="known")))
if __name__=="__main__":
  R=[]
  for n,st,gb in ((2000,.98,"auto"),(2000,.98,.1),(2000,.98,.2),(500,.98,"auto"),(1000,.99,"auto"),(1000,.98,"auto")):
    for s in range(int(sys.argv[1])):
      for cls,ps in ((LTMLE,"lin"),(LTMLE,"sat"),(SDR,"sat")):
        try:
          E=[]
          for D in (0.,.1):
            r=cls({"x":reg},horizons=[2],outcome_learner=Bump(D),treatment_learner=SatC(),pseudo_learner=LinearRegression() if ps=="lin" else Sat(),n_folds=1,random_state=0,simultaneous=False,g_bounds=gb).fit(law(s,n,st),outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); e=next(iter(r.estimates.values())); E.append(e.psi)
            if D==0:
              U,B=z.read(r)[0][3:]; f=next(iter(r.fits.values())); m=f.steps[0].clever*f.cumulative[:,0]/f.cumulative_unbounded[:,0]
              u1=z.unit(f); Uu=(u1[:,1]*np.where(f.steps[0].clever>0,f.cumulative[:,0]/f.cumulative_unbounded[:,0],0)).mean(); inf=e.inference
          R.append((n,st,gb,cls.__name__+ps,U,Uu,(E[1]-E[0])/.1,B,B*Uu/max(U,1e-9),inf in("influence_curve",),inf))
        except Exception as x: print(n,st,gb,type(x).__name__,str(x)[:150])
  R=pd.DataFrame(R,columns="n st gb m U Uunb move B Bunb shown inf".split()); 
  R["shownB<.5"]=(R.B<.5)&R.shown
  print(R.groupby(["n","st","gb","m"],sort=False)[["U","Uunb","move","B","Bunb","shown","shownB<.5"]].mean().round(3).to_string()); print(R.inf.value_counts() if False else R["inf"].value_counts())
