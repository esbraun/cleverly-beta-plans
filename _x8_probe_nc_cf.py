"""X8 remediation: the cross-fitted stratified natural course, against subset fits with the same folds."""
import warnings

import numpy as np

warnings.simplefilter("ignore")
from cleverly.estimators import TMLE
from tests.unit.test_stratified_drtmle_exact import ArmOutcome, FixedResponse, WOnlyTreatment, rows


def fit(frame, stratum=None):
    roles = {} if stratum is not None else {"strata": ["V"]}
    return (
        TMLE(
            estimands=("ey_obs",),
            outcome_learner=ArmOutcome(2, stratum),
            treatment_learner=WOnlyTreatment(2),
            missingness_learner=FixedResponse(stratum=stratum),
            cross_fit=True,
            n_folds=5,
            simultaneous=False,
            max_iter=100,
            tol=1e-10,
            random_state=0,
        )
        .fit(frame, outcome="Yobs", treatment="A", covariates=["W", "V"], delta="Delta", **roles)
        .single()
    )


f = rows(3000, 11)
r = fit(f)
v = f["V"].to_numpy()
for name, e in r.estimates.items():
    ic = np.asarray(e.influence_curve)
    print(name, round(e.psi, 6), "se", e.std_error, "meanIC", f"{ic.mean():.2e}",
          "raw2", np.sqrt(np.mean(ic**2) / len(ic)), getattr(e, "covariance_rule", None))
print("eps", r.fluctuations["natural_course"].epsilon)
for s in (0, 1, 2):
    sub = f[v == s].reset_index(drop=True)
    a = fit(sub, s)["ey_obs"]
    print(s, "subset psi", a.psi, "se", a.std_error)
