import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.longitudinal.estimator import _separated
from cleverly.longitudinal.sequential import constant_nodes
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
rng=np.random.default_rng(466)
counts=np.zeros(6,int)
rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
for j in range(100):
 a=rng.binomial(1,.5,400)
 w=rng.binomial(1,.1,400)
 y=rng.binomial(1,np.where(a,.05,.2))
 if not sum(a*w) or np.ptp(y[a*w==1]):continue
 f=pd.DataFrame(dict(A=a,W=w,Y=y))
 for i,bound in enumerate([None,{1:(.25,.9)}]):
  r=LTMLE({"mix":rule},node_bounds=bound,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
  fit=r.fits["mix"]
  t=fit.steps[0].fluctuation
  fail=t.failure=="bound_excludes_data"
  if counts[0]<=1:print(j,bound,constant_nodes(fit),t.failure,t.rooted,_separated(fit),r.estimate.inference)
  counts+=np.array([i==0,fail,_separated(fit),fail and r.estimate.supplies_inference,fail and not (_separated(fit) or fail),bool(constant_nodes(fit))])
print(counts)
