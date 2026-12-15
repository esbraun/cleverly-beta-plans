import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import AdaptiveIPTWMethod
from cleverly.estimators import AdaptiveIPTW
from cleverly.interventions import Stochastic
from cleverly.datasets import make_linear_ate
from tests.unit import _capability_sweep_support as sweep
from scipy.special import expit

# R12
check("R12 estimator_kwargs(longitudinal=True)", lambda: AdaptiveIPTWMethod().estimator_kwargs(longitudinal=True), "MethodConfigurationError","api_redirection","SequentialIPW|longitudinal")
# R12 longitudinal data via study
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast
from cleverly.datasets import make_longitudinal
frame,_ = make_longitudinal(n=300, seed=12)
design = LongitudinalTreatment(outcome="Y", treatment=("A1","A2"), baseline=("W1","W2"), time_varying=((),("L2",)), censoring=("C1","C2"))
eff = CausalStudy(frame, design=design).identify(RegimeContrast({"always":1,"never":0}, reference="never"))
check("R12 longitudinal study estimate(method='adaptive_iptw')", lambda: eff.estimate(method="adaptive_iptw"), "CapabilityError", None, "longitudinal")
try:
    eff.estimate(method="adaptive_iptw")
except Exception as e:
    print("   actual", type(e).__name__, e.refusal.reason, "| R12 row says MethodConfigurationError")

# R19
frame = sweep._linear_frame()
def stoch():
    return Stochastic(lambda d: np.column_stack([np.full(len(d),0.7), np.full(len(d),0.3)]), name="tilt", density_kind="known")
est = AdaptiveIPTW(treatment_learner=LogisticRegression(max_iter=1000), reduced_outcome_learner=LogisticRegression(max_iter=1000), interventions=[stoch()], cross_fit=False, simultaneous=False, random_state=0)
check("R19 classifier reduced learner of stochastic regime", lambda: est.fit(frame, outcome="Y", treatment="A", covariates=["W1","W2"]), "MethodConfigurationError","invalid_declaration","not binary|binary")

# R20
fm = sweep._with_missing_treatment(frame)
est = AdaptiveIPTW(treatment_learner=LogisticRegression(max_iter=1000), reduced_outcome_learner=LinearRegression(), cross_fit=False, simultaneous=False, random_state=0)
check("R20 known mechanism + missing treatment", lambda: est.fit(fm, outcome="Y", treatment="A", covariates=["W1","W2"], treatment_delta="DeltaA", treatment_probabilities=np.full((len(fm),2),0.5)), None, "invalid_declaration", "cancel|known")
try:
    est.fit(fm, outcome="Y", treatment="A", covariates=["W1","W2"], treatment_delta="DeltaA", treatment_probabilities=np.full((len(fm),2),0.5))
except Exception as e: print("   class", type(e).__name__, "|", str(e)[:400])

# range rule
rng = np.random.default_rng(105); n=120
w = rng.normal(size=n); a=(rng.random(n)<expit(0.8*w)).astype(float)
y = np.where(a==1.0,(rng.random(n)<0.6).astype(float),0.0)
fr = pd.DataFrame({"W":w,"A":a,"Y":y})
def rr():
    AdaptiveIPTW(treatment_learner=LogisticRegression(C=100), reduced_outcome_learner=LogisticRegression(), cross_fit=False, simultaneous=False, random_state=0, estimands=["rr"], g_bounds=(0.001,0.999)).fit(fr, outcome="Y", treatment="A", covariates=["W"])
check("range rule rr", rr, "DataError","invalid_declaration","range")
