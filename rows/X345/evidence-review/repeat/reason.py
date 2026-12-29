import warnings,numpy as np,pandas as pd
from cleverly.estimators.tmle import TMLE
from cleverly.validation.score import score_check
from cleverly._support import score_reason
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(0)
a=g.binomial(1,.5,1000)
f=pd.DataFrame(dict(A=a,Y=a*g.binomial(1,.4,len(a)),W=g.normal(size=len(a))))
r=TMLE(estimands=["ey"],targeting_scheme="fold",stopping="scaled_var",
 n_folds=2,random_state=0,outcome_learner=LinearRegression(),
 treatment_learner=LogisticRegression()).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()
t=r.repeats[0].fluctuations["mean"]
q=np.array([abs(j.score)/j.thresholds for j in t.folds])
e=r["ey[1]"]
print(t.names,r["ey[0]"].inference,e.support.label,"not fully targeted" in e.support.reason)
print(score_reason(score_check(r)).split(". The estimate")[0])
print("retained",q[:,1],"pass",bool(q[:,1].max()<=1))
