import warnings,numpy as np,pandas as pd
from cleverly.estimators.tmle import TMLE
from cleverly.validation.score import score_check
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
for binary in [True,False]:
 for stopping in ["scaled_var","sample_size","relative"]:
  for seed in range(4):
   g=np.random.default_rng(seed)
   a=g.binomial(1,.5,1000)
   y=a*g.binomial(1,.4,len(a)) if binary else np.where(a,g.normal(40,8,len(a)),0.)
   f=pd.DataFrame(dict(A=a,W=g.normal(size=len(a)),Y=y))
   try:
    r=TMLE(estimands=["ey"],targeting_scheme="fold",stopping=stopping,n_folds=2,
     q_bounds=None if binary else (0,100),random_state=0,
     outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()
    ).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()
   except Exception as e:print(str(e)[:110]);break
   t=r.repeats[0].fluctuations["mean"]
   b=score_check(r).rows[0]
   span=r.repeats[0].nuisance.scaler.range
   q=np.array([abs(j.score)*span/np.maximum(j.thresholds if j.thresholds is not None else b.threshold,1e-300) for j in t.folds])
   print(binary,stopping,seed,r["ey[1]"].support.label,t.names,b.passed,round(b.score/b.threshold,4),q.round(5).tolist())
