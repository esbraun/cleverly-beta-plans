import numpy as np,pandas as pd,warnings
from cleverly.estimators.tmle import TMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings('ignore')
g=np.random.default_rng(345)
a=np.tile([0,0,1,1],200)
w=g.normal(size=len(a))
def fit(y,lo,hi):
 r=TMLE(estimands=["ey0"],q_bounds=(lo,hi),outcome_learner=LinearRegression(),
  treatment_learner=LogisticRegression(),random_state=1,n_folds=2).fit(
   pd.DataFrame(dict(A=a,W=w,Y=y)),outcome="Y",treatment="A",covariates=["W"]).single()
 v=r.data.outcome
 gap=np.ptp(v[a==0])
 bar=8*np.finfo(float).eps*max(abs(v))
 print(y[:2],gap,bar,gap<=bar,r["ey0"].inference,r["ey0"].plugin_std_error)
for d,scale in [(0,1),(0,100),(10**15,1),(2**53,1)]:
 try:fit(np.tile([0,1,4,9],200)*scale+d,d-20*scale,d+20*scale)
 except Exception as e:print(type(e).__name__,str(e)[:80])
for x in [[.1+.2,.3,1,2],[0,1,10**15,3],[99.1+1.1+.1,100.3,101,105],[5.001,5.004,12,15]]:
 v=np.array(x)
 for t in [v,v-np.min(v),v*100,v.round(2)]:
  print(x[:2],np.ptp(t[:2]),8*np.finfo(float).eps*max(abs(t)))
