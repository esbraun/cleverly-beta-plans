import sys, warnings, hashlib, pickle
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.neighbors import KNeighborsRegressor
import cleverly
from cleverly.estimators import TMLE
from cleverly import sensitivity as sens
from cleverly._warnings import recording
jobs = int(sys.argv[1]); print(cleverly.__file__, jobs)
n=1500
rng = np.random.default_rng(1)
w = rng.normal(size=(n, 2)); a = rng.binomial(1, expit(0.3*w[:,0]))
y = 0.4*a + 0.3*w[:,0] + rng.normal(size=n)
f = pd.DataFrame(dict(Y=y, A=a, W0=w[:,0], W1=w[:,1], sw=rng.uniform(0.5, 2, n)))
r = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=3, cross_fit=False, simultaneous=False, random_state=3, n_jobs=jobs).fit(f, outcome="Y", treatment="A", covariates=["W0","W1"], weights="sw").single()
with warnings.catch_warnings(record=True) as wl, recording() as rec:
    warnings.simplefilter("always")
    b = sens.marginal_sensitivity_bounds(r, gamma=(1.0, 2.0), pseudo_outcome_learner=KNeighborsRegressor())
print("python warnings:", len(wl), sorted({(x.category.__name__, str(x.message)[:50], x.filename.split('/')[-1]) for x in wl}))
print("recorded:", [(x.category, x.message[:50], x.count) for x in rec])
fr = b.to_frame(); print(hashlib.sha256(pickle.dumps(fr.to_dict())).hexdigest()[:12])
