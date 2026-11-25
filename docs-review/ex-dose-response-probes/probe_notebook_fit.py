"""Refit the dose-response notebook's configuration (copied settings) and read the assessment."""

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression

from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE


def renewal_chance(discount, usage, tenure):
    lift = 1.6 * (1.0 - np.exp(-discount / 8.0))
    return 1.0 / (1.0 + np.exp(-(-1.2 + 0.9 * usage + 0.4 * tenure + lift)))


def simulate_renewals(n, seed):
    rng = np.random.default_rng(seed)
    usage = rng.normal(size=n)
    tenure = rng.normal(size=n)
    score = -0.3 - 0.45 * usage - 0.25 * tenure + rng.normal(scale=0.8, size=n)
    discount = 40.0 / (1.0 + np.exp(-score))
    renewed = rng.binomial(1, renewal_chance(discount, usage, tenure))
    return pd.DataFrame(
        {"usage": usage, "tenure": tenure, "discount": discount, "renewed": renewed}
    )


frame = simulate_renewals(n=4_000, seed=2)
curve = DoseResponse(doses=(5, 10, 15, 20, 25, 30), bandwidths=(2.5, 5), support=(2, 32))
print("default nodes_per_piece:", DoseResponse.__dataclass_fields__["nodes_per_piece"].default)
estimator = DoseResponseTMLE(
    curve,
    outcome_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=100, random_state=0),
    treatment_learner=LogisticRegression(max_iter=1000),
    density_bins=12,
    random_state=0,
)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result = estimator.fit(
        frame, outcome="renewed", treatment="discount", covariates=["usage", "tenure"]
    )
print(result.to_frame()[["bandwidth", "dose", "estimate", "kish"]].round(3).to_string())
print("--- validate")
print(result.validate().summary())
print("--- support report frame")
print(result.diagnostics.support().to_frame().round(2).to_string())
print("--- score equations")
print(result.diagnostics.score_equations().to_frame().round(6).to_string())
print("--- nuisance_models")
nuis = result.diagnostics.nuisance_models()
print(nuis)
try:
    print(nuis.to_frame().round(3).to_string())
except Exception as exc:  # noqa: BLE001
    print("to_frame failed", type(exc).__name__, exc)
try:
    print(nuis.summary())
except Exception as exc:  # noqa: BLE001
    print("summary failed", type(exc).__name__, exc)
for w in getattr(nuis, "warnings", ()):
    print("warning:", w)
print("--- influence")
try:
    infl = result.diagnostics.influence()
    print(infl)
except Exception as exc:  # noqa: BLE001
    print(type(exc).__name__, str(exc)[:300])
print("--- save/load")
import tempfile, pathlib
import cleverly

with tempfile.TemporaryDirectory() as d:
    p = result.save(pathlib.Path(d) / "dose.joblib")
    back = cleverly.load(p)
    print(type(back).__name__, back.to_frame().shape)
print("--- influence frame")
print(infl.to_frame().round(3).to_string())
