import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from cleverly.estimators.tmle import TMLE
from cleverly.interventions import ModifiedPolicy
from cleverly.interventions.policy import policy_moves_dose
g=np.random.default_rng(87)
a=g.integers(2,size=500)
f=pd.DataFrame(dict(W=g.random(500),A=a,Y=np.where(a,0.,g.normal(size=500))))
p=ModifiedPolicy("stay",apply=lambda a,h:a,policy_kind="known")
kw=dict(outcome_learner=Lin(),treatment_learner=Log(),q_bounds=(-6,6),random_state=0)
r=TMLE(policies=[p],cross_fit=False,**kw).fit(f,outcome="Y",treatment="A",covariates=["W"])
l=LTMLE({"stay":p},n_folds=1,**kw).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
print([(k,e.supplies_inference,round(e.psi,6)) for k,e in r.single().estimates.items()])
flat=proto.constant_levels(l.data,next(iter(l.fits.values())))
print(l.estimate.supplies_inference,round(l.estimate.psi,6),round(f.Y.mean(),6),flat)
print(policy_moves_dose(p),np.any(p.apply(a,f)!=a))
