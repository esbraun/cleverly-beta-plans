"""A contrast-only survival fit, followed by the suggested E-value call and a risk-only control."""
import numpy as np, pandas as pd, cleverly as c
from sklearn.linear_model import LogisticRegression,LinearRegression
g=np.random.default_rng(11)
n=750
a=g.integers(2,size=n)
t=g.geometric(.25-.1*a)
f=pd.DataFrame(dict(a=a,t=np.minimum(4,t),j=(t<=4).astype(int),x=g.normal(size=n)))
s=c.CausalStudy(f,design=c.TimeToEvent(time='t',event='j',treatment='a',baseline=('x',),grid=(1,2,3,4)))
arms={'treated':1,'control':0}
for target in (c.RegimeContrast(arms,reference='control',horizons=(4,)),c.RegimeMean(arms,horizons=(4,))):
    r=s.estimate(target,outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),
        random_state=11,cross_fit=False)
    print('reported keys',r.parameter_keys)
    for pair in (None,('risk_regimen[treated @ t=4]','risk_regimen[control @ t=4]')):
        try:
            print('expect selection only for reported risks',r.sensitivity.evalue(pair).summary())
        except Exception as exc: print(type(exc).__name__,str(exc)[:380])
