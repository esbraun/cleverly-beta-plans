"""Review probe: does an in-sample delta= fit with estimands='all' and n_bootstrap>0 fail (D7)?"""

import warnings

import cleverly
from cleverly.estimators import TMLE
from tests import discrete_law_mar as law
from tests.conftest import OracleMissingness, OracleOutcome, OracleTreatment

assert "beta-f20" in cleverly.__file__, cleverly.__file__
dgp = law.DiscreteLaw()
frame = law.frame()
est = TMLE(
    outcome_learner=OracleOutcome(dgp),
    treatment_learner=OracleTreatment(dgp),
    missingness_learner=OracleMissingness(dgp),
    cross_fit=False,
    estimands="all",
    n_bootstrap=3,
    simultaneous=False,
    random_state=0,
)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    try:
        res = est.fit(frame, outcome="Y", treatment="A", covariates=["W"], delta="Delta")
        print("fit ok, estimates:", sorted(res.estimates))
        print("bootstrap:", getattr(res, "bootstrap", None))
    except Exception as e:  # noqa: BLE001
        print("ERROR", type(e).__name__, str(e)[:300])
