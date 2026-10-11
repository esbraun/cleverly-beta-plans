"""X8 review: would the cross-fitted natural-course mean fit strata if the refusal were lifted?

Monkeypatches the data's has_strata check only around the refusal by wrapping
_resolve_natural_course_contract.  Read-only on the repo.
"""
import warnings

import numpy as np

warnings.simplefilter("ignore")
from cleverly.estimators import TMLE
import importlib; tmle_module = importlib.import_module("cleverly.estimators.tmle")
from tests.unit.test_stratified_drtmle_exact import ArmOutcome, FixedResponse, WOnlyTreatment, rows

original = tmle_module.TMLE._resolve_natural_course_contract


def patched(self, data):
    from dataclasses import replace

    if data.has_strata:
        hidden = replace(data, strata=None, strata_names=(), strata_levels=())
        try:
            return original(self, hidden)
        except Exception:
            raise
    return original(self, data)


tmle_module.TMLE._resolve_natural_course_contract = patched
f = rows(3000, 11)
try:
    r = (
        TMLE(
            estimands=("ey_obs",),
            outcome_learner=ArmOutcome(2),
            treatment_learner=WOnlyTreatment(2),
            missingness_learner=FixedResponse(),
            cross_fit=True,
            n_folds=5,
            simultaneous=False,
            random_state=0,
        )
        .fit(f, outcome="Yobs", treatment="A", covariates=["W", "V"], delta="Delta", strata=["V"])
        .single()
    )
    for name, e in r.estimates.items():
        ic = np.asarray(e.influence_curve)
        print(name, round(e.psi, 5), "se", round(e.std_error, 6), "mean IC", f"{ic.mean():.2e}",
              "raw2/n", f"{np.sqrt(np.mean(ic**2)/len(ic)):.6f}")
except Exception as error:  # noqa: BLE001
    print("FAILED:", type(error).__name__, str(error)[:400])
