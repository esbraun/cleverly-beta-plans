"""X178 probe 15 (findings review 1): DR-TMLE with CatBoost (reduced regressors declared, treatment slot falling back to CatBoost): learner fits of the fit and of a no-flag assess() (X178-F2)."""
import warnings, collections; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, catboost
from catboost import CatBoostClassifier, CatBoostRegressor
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.methods import DRTMLEMethod
rng=np.random.default_rng(0); n=600
W=rng.normal(size=(n,3)); A=rng.binomial(1,1/(1+np.exp(-W[:,0]))); Y=rng.binomial(1,1/(1+np.exp(-(W[:,1]+A))))
f=pd.DataFrame(W,columns=["W1","W2","W3"]); f["A"]=A; f["Y"]=Y
st=CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3")))
log=[]; orig=catboost.CatBoost._fit
def wrapped(self,X,*a,**k):
    log.append((type(self).__name__, np.shape(X))); return orig(self,X,*a,**k)
catboost.CatBoost._fit=wrapped
reg=lambda: CatBoostRegressor(iterations=20,depth=2,verbose=0,thread_count=1)
cb=lambda: CatBoostClassifier(iterations=20, depth=2, verbose=0, thread_count=1)
m=DRTMLEMethod(reduced_outcome_learner=reg(), reduced_mechanism_residual_learner=reg())
r=st.identify(ATE()).estimate(method=m, outcome_learner=cb(), treatment_learner=cb(), random_state=0)
print("folds", getattr(r,'folds',None) and len(set(np.asarray(r.folds.assignment if hasattr(r.folds,'assignment') else []))))
print("fit", collections.Counter((a,b[1]) for a,b in log)); 
print("fit row sizes", sorted(collections.Counter(b[0] for a,b in log).items())[:8])
log.clear(); r.sensitivity.evalue(); print("evalue", collections.Counter((a,b[1]) for a,b in log)); print(sorted(collections.Counter(b[0] for a,b in log).items())[:8])
