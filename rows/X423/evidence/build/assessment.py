"""Exercise assessment on a loaded zero-weight direct estimate."""
import warnings
import numpy as np
from tests.unit import test_riesz_direct as rd
from cleverly import plotting
from cleverly.estimators.serialize import dumps, loads
from cleverly.sensitivity.omitted_variable import sensitivity_elements
from cleverly.validation import BernoulliAdjustmentOutcome, refute
from cleverly.exceptions import CleverlyError

warnings.simplefilter("ignore")
f = rd._arm_law(600,17)[0]
f["wt"] = np.where(np.arange(len(f)) % 7, 1.2, -0.)
r = rd._fit(f, design={"weights":"wt"}, representer=rd.DirectRiesz(penalty=.75), n_folds=3)
z = loads(dumps(r))
for name, fn in [
    ("plot", lambda: len(plotting.weights(z).axes)),
    ("sensitivity", lambda: sensitivity_elements(z, "ate", nu2_estimator="doubly_robust").nu2),
    ("simulated", lambda: refute(z, tests=("simulated_outcome",), simulated_outcome=BernoulliAdjustmentOutcome(intercept=-.3, effect=1., adjustment_scale=1.5), n_replicates=10, random_state=0)),
    ("refute", lambda: refute(z, tests=("simulated_outcome", "plasmode"),
        simulated_outcome=BernoulliAdjustmentOutcome(intercept=-.3, effect=1., adjustment_scale=1.5),
        n_replicates=10, random_state=0)),
]:
    try:
        value = fn()
        if name == "simulated":
            value = bool(value["simulated_outcome"].readings)
            assert value
        if name == "refute":
            value = [bool(value[k].readings) for k in ("simulated_outcome","plasmode")]
            assert all(value)
        print(name, value, flush=True)
    except CleverlyError as error:
        print(name, type(error).__name__, str(error)[:200], flush=True)
