"""ATT/ATC of a cost when one arm costs nothing, on main. usage: repro.py SEED0 REPS"""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
s0, reps = map(int, sys.argv[1:])
for s in range(s0, s0+reps):
    rng = np.random.default_rng(s); n = 1000
    W = rng.normal(size=n); A = rng.binomial(1, 1/(1+np.exp(-.3*W)))
    y1 = rng.gamma(2, 2.5, n); y0 = np.where(rng.random(n) < .002, rng.gamma(4, 250, n), 0.)
    Y = np.where(A == 1, y1, y0); zero = int((Y[A == 0] == 0).all())
    try:
        r = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), estimands=("att","atc","ate","ey1","ey0"), q_bounds=(0, 3000), random_state=s).fit(pd.DataFrame(dict(W=W, A=A, Y=Y)), outcome="Y", treatment="A", covariates=["W"]).single()
        for k in [str(x) for x in r.estimates]:
            e = r[k]; print(s, zero, k, e.psi, e.plugin_std_error, *(e.ci if e.inference=="influence_curve" else (float("nan"),)*2), e.inference, sep=",")
    except Exception as x: print(s, zero, "ERR", type(x).__name__, str(x)[:150], sep=","); 
