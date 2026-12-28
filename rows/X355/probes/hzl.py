"""Hazard model with a covariate after baseline (finding 1's law plus L2): U from the steps against the real move of the estimate when the outcome model moves in the empty history only. hzl.py SEEDS"""
import sys; import proto3 as z; from late import *; from cleverly.longitudinal import SDR
from sklearn.base import BaseEstimator,ClassifierMixin
SH=set()
class Bump(ClassifierMixin,BaseEstimator):
    def __init__(self,d=0.): self.d=d
    def fit(self,x,y,sample_weight=None): self.m=LogisticRegression(C=np.inf,max_iter=1000).fit(x,y,sample_weight); self.classes_=self.m.classes_; return self
    def predict_proba(self,x):
        p=self.m.predict_proba(x)[:,1]; x=np.asarray(x); o=x[:,[j for j in range(x.shape[1]) if x[:,j].min()<4]]; SH.add((x.shape[1],o.shape[1]))
        if x.shape[1]>=4: p=p+self.d*((o[:,-2]==0)&(o[:,-1]==1))
        return np.c_[1-p,p]
def q(h): p=np.where(np.asarray(h["A1"])==0,.8*np.asarray(h["W"]),.5); return np.c_[1-p,p]
reg=DynamicRegimen("x",(mk(.5,.3,.8).plan[0],Stochastic(q,"b",density_kind="known")))
R=[]
for s in range(int(sys.argv[1])):
    g=np.random.default_rng(s); n=2000; w=np.arange(n)%2; a=(g.random(n)<np.where(w,.98,.3)).astype(int); b=a*g.integers(0,2,n); y=g.binomial(1,.05,n); L=5+g.binomial(1,.3+.3*a); v=g.binomial(1,.18,n)
    d=pd.DataFrame(dict(W=w,A1=a,L2=np.where(y,np.nan,L),A2=np.where(y,np.nan,b),Y1=y,Y2=np.maximum(y,v)))
    for alg in ("one_step","iterated"):
        E=[]
        for D in (0.,.1):
            kw=dict(survival_model="hazard",targeting=alg,pseudo_learner=LinearRegression()) if alg!="iterated" else dict(pseudo_learner=LinearRegression())
            r=LTMLE({"x":reg},horizons=[2],outcome_learner=Bump(D),treatment_learner=lr(),n_folds=1,random_state=0,simultaneous=False,**kw).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]]); E.append(next(iter(r.estimates.values())).psi)
            if D==0: U,B=z.read(r)[0][3:]
        R.append((alg,U,B,(E[1]-E[0])/.1))
print(SH); print(pd.DataFrame(R,columns="alg U B move".split()).groupby("alg").mean().round(4))
