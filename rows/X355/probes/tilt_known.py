import proto3 as z; from late import *; from cleverly.longitudinal import IPSI; from cleverly.interventions import Incremental
from tr import Bump
class G(LogisticRegression):  # the true treatment probabilities as a fitted learner
    def fit(self,x,y,sample_weight=None): self.classes_=np.array(sorted(set(y))); return self
    def predict_proba(self,x):
        x=np.asarray(x); p=np.full(len(x),.9) if x.shape[1]==1 else np.where(x[:,1]==0,.05,.5); return np.c_[1-p,p]
def law(s,n):
    g=np.random.default_rng(s); w=np.arange(n)%2; a=(g.random(n)<.9).astype(int); p2=np.where(a==0,.05,.5); b=(g.random(n)<p2).astype(int); y=(g.random(n)<.3).astype(int)
    return pd.DataFrame(dict(W=w,A1=a,A2=b,Y=y,p1=.9,p0=.1,q1=p2,q0=1-p2))
n=300
for d1,d2 in ((.2,20.),(.2,5.),(1.,1.),(5.,5.)):
  R=[]; hit=0
  for s in range(200):
    d=law(s,n)
    if ((d.A1==0)&(d.A2==1)).any(): continue
    hit+=1
    if hit>12: continue
    for known in (True,False):
      E=[]
      for D in (0.,.1):
        kw=dict(treatment_probabilities={"A1":{1:"p1",0:"p0"},"A2":{1:"q1",0:"q0"}}) if known else {}
        r=IPSI({"q":DynamicRegimen("q",(Incremental(d1),Incremental(d2)))},outcome_learner=Bump(D),pseudo_learner=LinearRegression(),treatment_learner=G(),n_folds=1,random_state=0,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]],**kw)
        e=next(iter(r.estimates.values())); E.append(e.psi)
        if D==0: z.KNOWN.clear(); z.KNOWN.update({1,2} if known else ()); se=e.plugin_std_error; inf=e.inference; U=z.read(r)[0][3]; psi=e.psi
      mv=(E[1]-E[0])/.1; R.append((known,U,mv,mv*(psi*(1-psi))**.5/se,inf))
  R=pd.DataFrame(R,columns="known U move Btrue inf".split()); print("odds",d1,d2,"empty in",hit,"of 200"); print(R.groupby("known")[["U","move","Btrue"]].mean().round(4).to_string(),set(R.inf))
