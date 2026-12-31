import warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression as LR, LinearRegression as O
from cleverly.estimators import DRTMLE
from cleverly.validation._failures import recordable
r=np.random.default_rng(412)
d=pd.DataFrame(dict(S=np.arange(200)<12,X=r.normal(size=200),
 A=np.arange(200)%2,Y=r.integers(2,size=200)))
f=DRTMLE(cross_fit=True,n_folds=5,estimands=("ate",),random_state=1,
 reduced_outcome_learner=O(),reduced_mechanism_residual_learner=O(),
 outcome_learner=LR(),treatment_learner=LR()).fit(d,outcome="Y",
 treatment="A",covariates=["X","S"],strata=["S"]).single()
a=d.A.to_numpy().copy()
a[:12]=0
a[0]=1
try: f.estimator.refit(f.data.with_treatment(a))
except Exception as e:
 print(f["ate"].supplies_inference,type(e).__name__,recordable(e),str(e).split(' for a')[0])
 print("record after translation",recordable(__import__("cleverly").exceptions.DataError(str(e))))
g=f.nuisance.propensity.values[:,1]
u=g[:12].sum()/200
p=200*u*((1-u)**199-.94**199)
print(round(p,5),round(1-(1-p)**400,5))
