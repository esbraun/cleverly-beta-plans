import numpy as np
import cleverly
from cleverly.estimators import TMLE
from tests import discrete_law_mar as law
from tests.conftest import OracleMissingness, OracleOutcome, OracleTreatment

assert "beta-f20" in cleverly.__file__
dgp = law.DiscreteLaw()


def est(estimands, treat=True):
    return TMLE(
        outcome_learner=OracleOutcome(dgp),
        treatment_learner=OracleTreatment(dgp),
        missingness_learner=OracleMissingness(dgp),
        cross_fit=False,
        estimands=estimands,
        simultaneous=False,
        random_state=0,
        max_iter=100,
        tol=1e-12,
    )


res = est(("ey_obs", "ey0", "par", "paf")).fit(
    law.frame(), outcome="Y", treatment="A", covariates=["W"], delta="Delta"
).single()
print(sorted(res.estimates))
first = law.first_row_of()
for name in ("ey_obs", "ey0", "par", "paf"):
    print(name, res.psi(name), law.TRUTH[name])
    print(np.max(np.abs(np.asarray(res[name].influence_curve)[first] - law.eif(name))))
print(res.fluctuations.keys())
print(res["par"].inference if hasattr(res["par"], "inference") else "")
