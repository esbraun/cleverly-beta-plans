"Which errors a refit raises when an arm has 1 to 4 people, and whether the library's own filter records them."
import warnings, collections, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression as LR, LinearRegression as O
from cleverly.estimators import TMLE, DRTMLE
from cleverly.validation._failures import recordable
L=lambda: LR(C=1e6,max_iter=500)
for name,C,kw in (("TMLE in-sample",TMLE,dict(cross_fit=False)),("TMLE 5 folds",TMLE,dict(cross_fit=True,n_folds=5)),("TMLE fold-evaluated",TMLE,dict(cross_fit=True,n_folds=5,cv_evaluation=True)),
  ("DRTMLE 5 folds",DRTMLE,dict(cross_fit=True,n_folds=5,reduced_outcome_learner=O(),reduced_mechanism_residual_learner=O()))):
  c=collections.Counter()
  for k in (1,2,3,4):
    for s in range(4):
      r=np.random.default_rng([k,s]); n=200; d=pd.DataFrame(dict(X=r.normal(size=n),A=(np.arange(n)<k).astype(int),Y=r.integers(2,size=n)))
      try: e=C(estimands=("ate",),outcome_learner=L(),treatment_learner=L(),random_state=s,**kw).fit(d,outcome="Y",treatment="A",covariates=["X"]).single()["ate"]; c[f"{k} people: "+("shown" if e.supplies_inference else "withheld")]+=1
      except Exception as x: c[f"{k} people: {type(x).__name__} recorded={recordable(x)} {str(x)[:80]}"]+=1
  print("==",name); [print("  ",v,a) for a,v in c.items()]
