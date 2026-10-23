import warnings; warnings.filterwarnings("ignore")
import time, numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import LogisticRegression
from sklearn.base import BaseEstimator, RegressorMixin
class FracLogit(BaseEstimator, RegressorMixin):
    def fit(self, X, y, sample_weight=None):
        X=np.asarray(X,float); y=np.clip(np.asarray(y,float),0,1); n=len(y)
        self.m_=LogisticRegression(C=1e8,max_iter=5000).fit(np.vstack([X,X]), np.r_[np.ones(n),np.zeros(n)], sample_weight=np.r_[y,1-y]); return self
    def predict(self, X): return self.m_.predict_proba(np.asarray(X,float))[:,1]
from cleverly.datasets import navigation_data, nonlinear_bounded_dgp
from sklearn.base import ClassifierMixin
_g = nonlinear_bounded_dgp().propensity
class OracleG(BaseEstimator, ClassifierMixin):
    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0]); return self
    def predict_proba(self, X):
        p = _g(np.asarray(X, float)); return np.column_stack([1 - p, p])
from cleverly import CausalStudy, PointTreatment, IncrementalEffect, CrossFitting, ModelSpec, Runtime, Targeting, TMLEMethod
from cleverly.interventions import Incremental
from cleverly.validation import BoundedAdjustmentOutcome, refute
frame, truth = navigation_data(n=3_000, seed=31)
study = CausalStudy(frame, design=PointTreatment(outcome="transition_score", treatment="transition_navigation",
    adjustment=("discharge_risk","prior_utilization","medication_burden","age")))
eff = study.identify(IncrementalEffect((Incremental(1.0,name="current odds"),Incremental(2.0,name="double odds"))))
method = TMLEMethod(models=ModelSpec(outcome_learner=FracLogit(),
    treatment_learner=OracleG()),
    cross_fitting=CrossFitting(n_folds=3), targeting=Targeting(q_bounds=(0.0,1.0)), runtime=Runtime(random_state=31, n_jobs=1))
res = eff.estimate(method=method)
NUDGE="ate_ipsi[double odds vs current odds]"
t0=time.time()
x=refute(res, estimand=NUDGE, tests=("plasmode",), simulated_outcome=BoundedAdjustmentOutcome(effect=0.5), n_replicates=400, random_state=0)["plasmode"]
print("time", time.time()-t0, "declared", x.declared_effect, "mean", np.mean(x.values))
for rd in x.readings: print(rd)
