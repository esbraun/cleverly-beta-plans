import numpy as np, pandas as pd, warnings, time, sys
from cleverly.data import CausalData
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from sklearn.linear_model import LogisticRegression, LinearRegression
warnings.simplefilter("ignore")

def d1(n, seed):
    r = np.random.default_rng(seed)
    W = r.standard_normal((n,4)); B = r.integers(0,2,n).astype(float)
    mu = 0.6*W[:,0]-0.5*W[:,1]+0.4*B+0.5*W[:,2]*B
    A = mu + r.standard_normal(n)
    Y = A*(1+0.4*W[:,0]) - 0.15*A**2 + 0.5*W[:,0]**2 + 0.8*W[:,1]*W[:,2] + B + (0.6+0.4*abs(W[:,0]))*r.standard_normal(n)
    f = pd.DataFrame(W, columns=["W1","W2","W3","W4"]); f["B1"]=B; f["A"]=A; f["Y"]=Y
    return f, mu

if __name__ == "__main__":
    f, mu = d1(1000, 1)
    cov = ["W1","W2","W3","W4","B1"]
    data = CausalData.from_frame(f, outcome="Y", treatment="A", covariates=cov, treatment_kind="continuous")
    for ratio in (None, "density"):
        t=time.time()
        res = TMLE(policies=[Shift(0.5, cap=None)], outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=2000), ratio=ratio, cross_fit=True, n_folds=5, random_state=0, q_bounds=(-40.0,40.0)).fit(data).single()
        print(ratio, "est.ratio=", res.estimator.ratio, getattr(res.estimator, "_resolved_reason", None), res.config.ratio_route, time.time()-t)
        nu = res.nuisance
        print(type(nu.density), nu.policies.ratio.shape if nu.policies is not None else None)
        print([a for a in dir(nu) if not a.startswith("_")][:60])
