import warnings, numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
from cleverly.interventions import Incremental, Stochastic
frame, _ = make_longitudinal(1500, seed=4, censoring=False)
roles = dict(outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]])
half = Stochastic(lambda h: np.full((len(h), 2), 0.5), "half", density_kind="known")
third = Stochastic(lambda h: np.tile([0.3,0.7],(len(h),1)), "third", density_kind="known")
regs = {"always": 1, "never": 0, "half": half, "third": third}
for v in ("influence_curve", "policy_weighted"):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = LTMLE(regs, reference="always", outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
                  treatment_learner=LogisticRegression(), n_folds=1, simultaneous=False, random_state=0, variance=v).fit(frame, **roles)
    for n, e in r.estimates.items():
        extra = "" if e.policy is None else f" ic={e.policy.influence_variance*1500:.4f} pw={e.policy.policy_variance*1500:.4f} {e.variance_source}"
        print(v, n, round(e.psi,5), extra)
    if v == "policy_weighted":
        print(e.policy.covariance.names); print(e.policy.covariance.matrix*1500)
