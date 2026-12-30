import warnings,numpy as np,pandas as pd
from collections import Counter
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
rng=np.random.default_rng(743)
N=400
for m,H,c,wt in [(1,4,0,1),(2,4,5,1),(2,1,5,3),(2,1,0,3)]:
 w=np.repeat([0,1],[N+N//H,m*(H+1)])
 a=(np.arange(len(w))%(H+1)==H).astype(int)
 f=pd.DataFrame(dict(W=w,A=a,id=np.arange(len(w)),wt=1+(wt-1)*w))
 rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
 k=rng.binomial(N,.5,5000)
 j=rng.binomial(m,.1,5000)
 mu=(N*5+m*H*wt*(c+50))/(N+m*H*wt)
 rows=[]
 for (x,b),freq in Counter(zip(k,j)).items():
  if b not in [0,m]: continue
  y=np.full(len(w),3.)
  y[np.flatnonzero(w+a==0)[:x]]=7
  y[w*a==1]=c+500*b/m
  f["Y"]=y
  r=LTMLE({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,q_bounds=(-1,1000)).fit(f if wt==1 else pd.concat([f,f],ignore_index=True),outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]],**({} if wt==1 else dict(id="id",weights="wt")))
  e=next(iter(r.estimates.values()))
  lo,hi=e.plugin_interval
  rows.extend([(e.supplies_inference,lo<=mu<=hi)]*freq)
 shown,hit=np.array(rows).T
 p=hit[shown].mean()
 print(m,H,c,wt,len(rows),shown.sum(),p,np.sqrt(p*(1-p)/shown.sum()),flush=True)
