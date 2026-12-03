import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import TMLE
rng=np.random.default_rng(1); n=3000
W1=rng.normal(size=n); A=rng.choice([0,1,2],size=n)
Y=W1+A+rng.normal(size=n)
# missingness depends on arm strongly: arm2 recorded rarely
p=np.where(A==0,0.9,np.where(A==1,0.8,0.3)); D=rng.random(n)<p
Y=np.where(D,Y,np.nan)
f=pd.DataFrame(dict(W1=W1,A=A.astype(float),Y=np.where(D,Y,0.0),R=D.astype(float)))
try:
    r=TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), missingness_learner=LogisticRegression(), q_bounds=(-20.0,20.0)).fit(f,treatment="A",outcome="Y",covariates=["W1"],delta="R")
except TypeError as e:
    print("kw",e); raise
print(type(r)); print(list(r.results)); r=list(r.results.values())[0]; print(type(r)); nu=r.nuisance
print("arms",nu.propensity.arms, "miss shape",np.shape(nu.missingness))
from cleverly.validation.nuisance import _at_realised_treatment
bad=_at_realised_treatment(r.data,nu.missingness); good=nu.missingness_at_realised_arm(r.data.treatment)
m=r.data.treatment==2
print("arm2 rows mean bad",bad[m].mean(),"good",good[m].mean(),"observed",r.data.observed[m].mean())
d=r.diagnostics.nuisance_models()
for mod in d.models: print(mod.name, {k:round(v,3) for k,v in mod.metrics.items() if k in("calibration_slope","calibration_slope_se")})
print(d.findings)
