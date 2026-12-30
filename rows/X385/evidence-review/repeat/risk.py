import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
from collections import Counter
warnings.simplefilter("ignore")
g=np.random.default_rng(345)
for n in (18000,2400):
 size=(n//6+4)*7
 j=np.arange(size)
 l=(j>=size-28).astype(int); a=(j%7==6).astype(int); w=(j//7%100==1).astype(int)
 f=pd.DataFrame(dict(L2=np.tile(l,2),A=np.tile(a,2),W=np.tile(w,2),B=np.repeat([1,0],size),C1=1,C2=1))
 f.loc[2*size-1,'C2']=0
 cells=[np.where((a+l==0)&(w==k))[0] for k in (0,1)]
 hot=np.where(a*l)[0]
 m=g.binomial(4,.5,12000)
 u=m[m%4==0]
 freq=Counter(zip(u,*[g.binomial(len(i),42/n,len(u)) for i in cells]))
 hits=shown=supp=0
 for (v,b,c),count in freq.items():
  y=np.zeros(size*2); y[-1]=np.nan
  y[hot]=v/4; y[cells[0][:b]]=1; y[cells[1][:c]]=1
  d=DynamicRegimen('r',(1,lambda h:h["L2"]),rule_kind='known')
  e=LTMLE({'r':d},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
    censoring_learner=LogisticRegression(),random_state=0,n_folds=1).fit(
    f.assign(Y=y),outcome="Y",treatment=["B","A"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]]).estimate
  hits+=count*(e.ci[0]<=54/(n+24)<=e.ci[1]);shown+=count*e.supplies_inference
  supp+=count*(e.support.label=="supported")
 print(n,len(u),shown,supp,hits,hits/len(u),flush=True)
