import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.estimators.tmle import TMLE
import cleverly.plotting as P
rng=np.random.default_rng(1); n=400
W=rng.normal(size=(n,2)); A=rng.binomial(1,1/(1+np.exp(-W[:,0]))); 
Y1=rng.binomial(1,0.5,n); 
Y2=rng.binomial(1,0.985,n)   # few non-events
m=lambda y:TMLE(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=False).fit(pd.DataFrame(dict(y=y,a=A,w1=W[:,0],w2=W[:,1])),outcome="y",treatment="a",covariates=["w1","w2"])
r1,r2=[list(m(y).values())[0] if hasattr(m(y),"values") else m(y)[0] for y in (Y1,Y2)]
for r in(r1,r2): print({k:[(c.code,c.count,c.non_events) for c in e.cautions] for k,e in r.estimates.items()})
f=P.forest(r2["ate"],r1["ate"],labels=["survived","other"]); 
print("FOREST",*P.notes(f),sep="\n  ")
f=P.forest(r2,r1); print("FOREST list",*P.notes(f),sep="\n  ")

f=P.forest(r2["ate"],r1["ate"]); print("FOREST unlabelled",*P.notes(f),sep="\n  ")
c=r2.sensitivity.truncation_curve() if hasattr(r2.sensitivity,"truncation_curve") else r2.diagnostics.truncation_curve()
fr=c.to_frame(); print([x for x in fr.columns]); 
f=P.truncation(c); print("TRUNC",*P.notes(f),sep="\n  ")
print(r2.summary())
