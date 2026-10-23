import warnings; warnings.filterwarnings("ignore")
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import LogisticRegression
from sklearn.base import BaseEstimator, RegressorMixin
class FracLogit(BaseEstimator, RegressorMixin):
    def fit(self, X, y, sample_weight=None):
        X=np.asarray(X,float); y=np.clip(np.asarray(y,float),0,1); n=len(y)
        self.m_=LogisticRegression(C=1e8,max_iter=5000).fit(np.vstack([X,X]), np.r_[np.ones(n),np.zeros(n)], sample_weight=np.r_[y,1-y]); return self
    def predict(self, X): return self.m_.predict_proba(np.asarray(X,float))[:,1]
from cleverly.datasets import navigation_data
from cleverly import CausalStudy, PointTreatment, RegimeContrast, CrossFitting, ModelSpec, Runtime, Targeting, TMLEMethod
from cleverly.interventions import Rule, Static
from cleverly.validation import BoundedAdjustmentOutcome
from cleverly.validation import refute as R
from cleverly.validation.outcome_processes import arm_term, standardized_sum
frame, truth = navigation_data(n=3_000, seed=31)
study = CausalStudy(frame, design=PointTreatment(outcome="transition_score", treatment="transition_navigation",
    adjustment=("discharge_risk", "prior_utilization", "medication_burden", "age")))
plans = (Static(0, name="offer to none"), Static(1, name="offer to all"),
    Rule(lambda d: (d["discharge_risk"] > 0).astype(float), name="screen on risk", rule_kind="known"))
regimes = study.identify(RegimeContrast(plans, reference="offer to none"))
method = TMLEMethod(models=ModelSpec(outcome_learner=HistGradientBoostingRegressor(random_state=31),
    treatment_learner=make_pipeline(StandardScaler(), PolynomialFeatures(2), LogisticRegression(C=1000.0, max_iter=5000))),
    cross_fitting=CrossFitting(n_folds=3), targeting=Targeting(q_bounds=(0.0, 1.0)), runtime=Runtime(random_state=31, n_jobs=1))
res = regimes.estimate(method=method)
SCREEN = "ate_regime[screen on risk vs offer to none]"
P = BoundedAdjustmentOutcome(effect=0.5)

import os, time
t0=time.time()
x=R(res, estimand=SCREEN, tests=("simulated_outcome",), simulated_outcome=P, n_replicates=int(os.environ.get("REPS","400")), random_state=int(os.environ.get("SEED","0")))["simulated_outcome"]
print("time", time.time()-t0, "declared", x.declared_effect)
for rd in x.readings: print(rd)
