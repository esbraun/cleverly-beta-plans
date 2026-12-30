import cleverly as c, sys, numpy as np, pandas as pd
from pathlib import Path
from sklearn.linear_model import LogisticRegression
assert Path(c.__file__).parents[2].name == sys.argv[1]
r=np.random.default_rng(7)
f=pd.DataFrame(dict(w=r.normal(size=200),a=r.integers(2,size=200),y=r.normal(size=200)))
d=c.LongitudinalTreatment("y",("a",),("w",),((),))
e=c.CausalStudy(f,design=d).identify(c.RegimeMean({"on":1}))
x=e.estimate(method="ipw",cross_fit=True,n_folds=2,random_state=4,
             treatment_learner=LogisticRegression())
print(x.config.n_folds,list(x.estimates.values())[0].psi)
