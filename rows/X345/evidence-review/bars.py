import numpy as np,pandas as pd,warnings
from cleverly.estimators.tmle import TMLE
from cleverly.validation.score import score_check
from sklearn.linear_model import LogisticRegression,LinearRegression
from dataclasses import replace
warnings.filterwarnings("ignore"); counts=np.zeros(4,int)
for seed in range(100):
 g=np.random.default_rng(seed); a=g.binomial(1,.5,1000)
 f=pd.DataFrame(dict(A=a,W=g.normal(size=len(a)),Y=np.where(a,g.normal(40,8,len(a)),5.)))
 r=TMLE(estimands=["ey"],q_bounds=(0,100),n_folds=2,stopping="scaled_var",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()
 t=r.repeats[0].fluctuations["mean"]
 row=score_check(r).rows[0]
 counts[0]+=abs(t.score[1])*100>row.threshold
 for j,b in enumerate([.5,2.],1):
  ratios=np.array([3.,b])
  changed=replace(t,score=t.thresholds*ratios/100,rule_ratio=3.)
  rep=replace(r.repeats[0],fluctuations={"mean":changed})
  check=score_check(replace(r,repeats=(rep,)))
  bar=check.rows[0].threshold
  literal=abs(changed.score[1])*100/bar
  fixed=abs(changed.score[1])*100/t.thresholds[1]
  counts[j]+=(literal>1)!=(b>1)
  counts[3]+=(fixed>1)!=(b>1)
  if seed==0:print(t.thresholds,bar,literal,fixed)
print(counts)
