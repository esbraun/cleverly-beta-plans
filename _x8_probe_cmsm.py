import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LinearRegression
from cleverly.estimators import TMLE
from cleverly.msm import MSM
from tests.unit import _stratified_alternating_support as s
f = s.frame(2000)
r = TMLE(msm=MSM.linear(doses=s.GRID), density_bins=6, **s.settings(outcome_learner=LinearRegression())).fit(f, outcome="Yc", treatment="D", treatment_kind="continuous", covariates=["W","V"], strata=["V"]).single()
for k, e in r.estimates.items(): print(k, round(e.psi, 6), round(e.std_error, 6))
fl = r.fluctuations["msm"]
print("eps", fl.epsilon, "score", np.max(np.abs(fl.score)))
