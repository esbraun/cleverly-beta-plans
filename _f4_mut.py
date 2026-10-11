import pytest
from tests.unit import test_drtmle_missing_multi_arm as t
mp = pytest.MonkeyPatch()
for tag, apply in {
  "W5": lambda: mp.setattr(t.targeting, "_missing_treatment_covariate", t._rolled_covariate),
  "W7Y": lambda: mp.setattr(t.targeting, "missing_outcome_outcome_submodel", t._rolled_r_delta(t.targeting.missing_outcome_outcome_submodel)),
}.items():
    apply()
    print("=====", tag)
    print(t._live_fit().diagnostics.corrections().summary())
    mp.undo()
