import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.simplefilter("ignore")
for n,q,p,o in [(400,.1,.05,.2),(1000,.02,.1,.2),(1000,.02,.005,.4)]:
 rows=[]
 for i in range(1200):
  g=np.random.default_rng(i)
  w=g.random(n); a=g.binomial(1,.4,n); hot=(a==1)&(w>1-q)
  y=g.binomial(1,np.where(hot,p,o))
  if not hot.any() or np.ptp(y[hot]): continue
  d=DynamicRegimen('rule',(lambda h:1.*(h['W']>1-q),),rule_kind='known')
  r=LTMLE({'never':0,'rule':d},reference='never',n_folds=1,random_state=0,
   outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
   pd.DataFrame(dict(W=w,A=a,Y=y)),outcome='Y',treatment=['A'],baseline=['W'],time_varying=[[]])
  rows.append([e.ci[0]<=q*(p-o)+o*('vs' not in k)<=e.ci[1] for k,e in r.estimates.items() if 'rule' in k])
 print(q,p,len(rows),np.sum(rows,0),np.mean(rows,0).round(3),flush=True) 
