import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import DEFAULT_GAMMA_GRID, marginal_sensitivity_bounds
import cleverly.sensitivity.marginal as M
print("exported", DEFAULT_GAMMA_GRID, "marginal's", M.DEFAULT_GAMMA_GRID)
rng=np.random.default_rng(0); n=1000; w=rng.normal(size=n); a=(rng.random(n)<1/(1+np.exp(-w))).astype(float)
f=pd.DataFrame({"W":w,"A":a,"Y":a+w+rng.normal(size=n)})
r=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=3,random_state=0,q_bounds=(-30.,30.)).fit(f,outcome="Y",treatment="A").single()
try: print(marginal_sensitivity_bounds(r, gamma=DEFAULT_GAMMA_GRID))
except Exception as e: print(type(e).__name__, str(e)[:200])
