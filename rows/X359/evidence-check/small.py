"""Findings 3, 4, 5, 6, 8: exact sums and short runs. python small.py"""
import numpy as np,warnings,pandas as pd;warnings.filterwarnings("ignore")
from sklearn.base import BaseEstimator,RegressorMixin
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer,PolynomialFeatures
from cleverly.estimators import DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
from cleverly._support import nuisance_class
from tests.studies.drtmle_one_wrong import CubicLeastSquares
# 3: treatment part of D and C, by enumeration
v=np.zeros((2,2))
for e0,g0 in((.1,.3),(-.1,.5)):
    e1=-3*e0
    for a,p in((0,g0),(1,.3),(2,.7-g0)): z0=(a==0)/g0-1;z1=(a==1)/.3-1;x=np.array([e1*z1-e0*z0,-e0*z0]);v+=p/2*np.outer(x,x)
print("3: Var D, Cov, Var C",v[0,0].round(5),v[0,1].round(5),v[1,1].round(5),"| Var(D-C)-Var D",(v[1,1]-2*v[0,1]).round(5))
# 5: two folds, constant treated reduction with the sign of the other fold's excess
z=np.random.default_rng(0).normal(size=(10**6,2));s=(z[:,0]*np.sign(z[:,1])+z[:,1]*np.sign(z[:,0]))/2**.5;print("5: variance",s.var().round(3),"1+2/pi",round(1+2/np.pi,3))
# 8
n=1000;z=np.tile([1.,-1.],n//2);H=np.c_[np.ones(n),1+1e-10*z];d=np.linalg.svd(H/np.sqrt((H**2).mean(0)),compute_uv=False);y=np.r_[np.repeat([[1.,0.]],n//4,0).ravel(),np.repeat([[1.,1.]],n//8,0).ravel(),np.repeat([[0.,0.]],n//8,0).ravel()]
print("8: singular ratio %.1e"%(d[1]/d[0]),"event rate by z",y[z>0].mean(),y[z<0].mean(),"dropped-direction score %.1e"%abs((H[:,1]-H[:,0])@(y-.5)/n))
# 6: classes and today's label
sp=lambda k:make_pipeline(SplineTransformer(knots=np.linspace(.3,.7,k+1)[:,None],extrapolation="continue",degree=0),LinearRegression(fit_intercept=False))
print("6: classes",{a:nuisance_class(m) for a,m in dict(linear=LinearRegression(),cubic=CubicLeastSquares(),poly=make_pipeline(PolynomialFeatures(3),LinearRegression()),bins5=sp(5),bins100=sp(100)).items()})
def run(f,red,guard,q=None,probs={0:"q",1:"p"}):
    return DRTMLE(outcome_learner=q or LogisticRegression(C=np.inf),reduced_outcome_learner=red,reduced_treatment_learner=LogisticRegression(C=np.inf),reduced_mechanism_residual_learner=LinearRegression(),guard=guard,effect_modification=EffectModification(Linear(["v"]),Modifiers(["v"]),"difference"),cross_fit=False,random_state=1,simultaneous=False).fit(f,outcome="y",treatment="a",covariates=["v","w"],treatment_probabilities=probs).single()
r=np.random.default_rng(1);n=500;C={}
for i in range(150):
    g=r.uniform(.3,.7,n);f=pd.DataFrame(dict(v=r.normal(size=n),w=r.normal(size=n),a=(r.random(n)<g)*1.,y=(r.random(n)<.5)*1.,p=g,q=1-g))
    for nm,m,gd in(("tmle",None,()),("bins100",sp(100),("Q",)),("bins5",sp(5),("Q",)),("cubic",CubicLeastSquares(),("Q",))):
        E=list(run(f,m,gd).estimates.values());C.setdefault(nm,[]).append([abs(e.psi)<1.96*e.plugin_std_error for e in E]);
        if i==0: print("  today",nm,E[0].inference,str(getattr(E[0],"support",None))[:260])
print("  today's coverage, 150 draws",{k:np.mean(x,0).round(3).tolist() for k,x in C.items()})
# 4: a false declaration
class Off(RegressorMixin,BaseEstimator):
    def fit(self,X,y,sample_weight=None): self.f_=LinearRegression().fit(np.asarray(X,float)[:,-1:],y);return self
    def predict(self,X): x=np.asarray(X,float)[:,-1:];return self.f_.predict(x)+.5*self.f_.coef_[0]*x[:,0]   # truth .5+.2W, error .1W
r=np.random.default_rng(2);n=4000;B={}
for i in range(60):
    w=r.choice([-1.,1.],n);a=(r.random(n)<.5+.25*w)*1.;f=pd.DataFrame(dict(v=r.normal(size=n),w=w,a=a,y=.5+.2*w+r.normal(0,.2,n),p=.5,q=.5))
    for gd in((),("Q",),("g",),("Q","g")): e=list(run(f,LinearRegression(),gd,Off()).estimates.values())[0];B.setdefault(gd,[]).append((e.psi,e.plugin_std_error,e.inference))
for k,x in B.items(): b=np.array([t[0] for t in x]);print("4: guard",k,"mean contrast (truth 0) %.4f"%b.mean(),"spread %.4f"%b.std(),"SE %.4f"%np.mean([t[1] for t in x]),x[0][2])
# 8: target_weights on a projection
f=f.assign(y=(r.random(n)<.5)*1.)
for basis in(["v"],):
    try: print("8: target_weights",DRTMLE(target_weights=True,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression(),effect_modification=EffectModification(Linear(basis),Modifiers(basis),"difference"),cross_fit=False,random_state=1).fit(f,outcome="y",treatment="a",covariates=["v","w"]).single().estimates.keys())
    except Exception as z: print("8: target_weights",type(z).__name__,str(z)[:200])
