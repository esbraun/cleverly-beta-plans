import warnings; warnings.simplefilter("ignore")
import mut, numpy as np, pandas as pd
from cleverly import *
from sklearn.linear_model import *
rng=np.random.default_rng(0); n=400
f=pd.DataFrame({"W1":rng.normal(size=n),"A1":rng.integers(0,2,n)*1.,"E1":rng.binomial(1,.1,n)*1.})
f["A2"]=np.where(f.E1==1,np.nan,rng.integers(0,2,n)); f["E2"]=np.where(f.E1==1,1.,rng.binomial(1,.3,n))
out=["E1","E2"]
s=CausalStudy(f,design=LongitudinalTreatment(outcome=out,treatment=["A1","A2"],baseline=["W1"],time_varying=[[],[]]))
print(type(s.design.outcome)); r=s.identify(RegimeMean({"a":[1,1],"b":[0,0]})).estimate(outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=2,random_state=0,simultaneous=False)
h=str(s.summary()); out.pop(); print('after pop:',s.design.outcome,'| summary same:',h==str(s.summary()))
