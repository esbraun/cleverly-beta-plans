from common import *
import tests.unit.test_outcome_floor_routes as R
from tests.unit.test_outcome_floor_fits import costs, fit
from sklearn.linear_model import *
from cleverly.estimators import DRTMLE, targeting as T
from cleverly.fluctuation import InitialFit
o=T._solve_missing_outcome_reduction
def w(*a,**k): print("reached the missing-outcome loop"); return o(*a,**k)
T._solve_missing_outcome_reduction=w
seen=[]; s=InitialFit.started
def st(self,f): seen.append(f); return s(self,f)
InitialFit.started=st
for kw in (dict(),dict(estimands=["ate"])):
    seen.clear()
    r=fit(R.missing(costs(800)),DRTMLE,q_bounds=R.RANGE,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),fit_with={"covariates":["w","s"],"delta":"d"},missingness_learner=LogisticRegression(),reduced_outcome_learner=LinearRegression(),cross_fit=False,**kw)
    print([f.clip_start for f in seen], r.fluctuations["mean"].n_iter, r.fluctuations["mean"].converged, type(r.nuisance.reduced).__name__)
