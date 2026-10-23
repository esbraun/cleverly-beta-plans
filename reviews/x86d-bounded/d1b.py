import warnings; warnings.filterwarnings("ignore")
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import LogisticRegression
from cleverly.datasets import navigation_data
from cleverly import CausalStudy, PointTreatment, RegimeContrast, CrossFitting, ModelSpec, Runtime, Targeting, TMLEMethod
from cleverly.interventions import Rule, Static
from cleverly.validation import BoundedAdjustmentOutcome
import cleverly.validation.refute as _r; import sys; R = sys.modules["cleverly.validation.refute"]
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

from cleverly.validation._point_generated import arm_means, held_weights, held_mixture
from cleverly.validation.outcome_processes import arm_term
data=res.data
t=R._validate_generated_eligibility(res, SCREEN, P, "simulated_outcome")
print(t.kind, t.outcome_bounds, sorted(vars(t).keys()) if hasattr(t,"__dict__") else t)
X=np.asarray(data.covariates,float)
terms=arm_term(P, data.treatment, arm_codes=data.arm_codes, levels=data.treatment_levels)
obs=P.mean(X, terms, bounds=t.outcome_bounds)
rng=np.random.default_rng(0)
acc=np.zeros_like(obs); K=2000
for k in range(K): acc+=P.sample(rng, obs, bounds=t.outcome_bounds)
dev=acc/K-obs
print("draw mean - mu: max |z|", np.max(np.abs(dev)/np.sqrt(obs*(1-obs)/(21*K))), "mean dev", dev.mean())
means=arm_means(P, X, t.codes, data, bounds=t.outcome_bounds, intermediate=t.intermediate, doses=t.doses)
w=held_weights(t,data); mix=held_mixture(t,data)
T=t.truth(means,w,mix)
d=(frame["discharge_risk"].to_numpy()>0).astype(float)
mu1=means[1.0]; mu0=means[0.0]
hand=np.mean(np.where(d==1,mu1,mu0)-mu0)
print("target truth",T,"hand",hand, "codes", t.codes, "covcols", data.covariate_names if hasattr(data,"covariate_names") else None)
print("mean obs", obs.mean(), "Y range", obs.min(), obs.max())
