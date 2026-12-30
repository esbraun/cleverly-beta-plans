"""Current main, repeats=3, cross-fitted TMLE projection (guard-free): the intercept of a repeated fit under an origin shift of 2, mapped back. The coordinatewise median is a rule of every projection, not of DR-TMLE."""
import warnings,numpy as np,pandas as pd;warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.tree import DecisionTreeRegressor
from cleverly.estimators import TMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
r=np.random.default_rng(3);n=600;z=r.normal(size=n);W=r.normal(size=n);A=(r.random(n)<1/(1+np.exp(-.5*z-.5*W)))*1.;Y=z+W+A*(1+z)+r.normal(size=n);o=[]
for c in(0,20):
    f=pd.DataFrame(dict(Y=Y,A=A,V=z+c,W=W));x=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(C=np.inf,tol=1e-12,max_iter=5000),n_folds=3,q_bounds=(-30.,30.),repeats=3,simultaneous=False,random_state=0,effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),"difference")).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
    e=list(x.estimates.values());o.append((e[0].psi+c*e[1].psi,e[1].psi,e[0].plugin_std_error if c==0 else 0));print(c,o[-1])
print("move of the intercept in SE",abs(o[1][0]-o[0][0])/o[0][2])
