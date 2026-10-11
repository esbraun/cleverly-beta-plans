"""F20 review probe: which compositions do the two parents admit in sample today?"""

import warnings

import numpy as np

import cleverly
from cleverly.estimators import TMLE
from tests import discrete_law_mar as law
from tests.conftest import OracleMissingness, OracleOutcome, OracleTreatment

assert "beta-f20" in cleverly.__file__, cleverly.__file__
dgp = law.DiscreteLaw()
frame = law.frame().copy()
n = len(frame)
rng = np.random.default_rng(0)
frame["cl"] = np.arange(n) // 4
frame["wt"] = rng.uniform(0.5, 1.5, n)


def run(label, estimands, **fit_kw):
    est_kw = fit_kw.pop("est_kw", {})
    est = TMLE(
        outcome_learner=OracleOutcome(dgp),
        treatment_learner=OracleTreatment(dgp),
        missingness_learner=OracleMissingness(dgp),
        cross_fit=False,
        estimands=estimands,
        simultaneous=False,
        random_state=0,
        **est_kw,
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            res = est.fit(frame, outcome="Y", treatment="A", covariates=["W"], delta="Delta", **fit_kw)
            print(f"{label:40s} OK", {k: round(v.psi, 4) for k, v in res.estimates.items()})
        except Exception as e:  # noqa: BLE001
            print(f"{label:40s} {type(e).__name__}: {str(e)[:220]}")


for ests in (["ey0", "ey1"], ["ey_obs"]):
    tag = ests[0]
    run(f"{tag} plain", ests)
    run(f"{tag} id=", ests, id="cl")
    run(f"{tag} weights=", ests, weights="wt")
    run(f"{tag} n_bootstrap", ests, est_kw={"n_bootstrap": 3})
