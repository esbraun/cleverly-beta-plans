import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
rng=np.random.default_rng(0); n=500
W=rng.normal(size=(n,3)); A=rng.binomial(1,1/(1+np.exp(-W[:,0]))); Y=W[:,0]+A+rng.normal(size=n)
df=pd.DataFrame(W,columns=["w1","w2","w3"]); df["A"]=A; df["Y"]=Y
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=("w1","w2","w3")))
r=st.identify(ATE(reference=0)).estimate(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=1)
print(type(r)); print([a for a in dir(r) if not a.startswith('_')])
e=r["ate"]; print(type(e)); print([a for a in dir(e) if not a.startswith('_')])
