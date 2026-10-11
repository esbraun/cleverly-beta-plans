"""F20 implementation review probes, part 2."""

from __future__ import annotations

import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.estimators import TMLE
from tests.unit.test_attributable_mar_stack import _frame

assert "cleverly-tmle-beta-f20" in cleverly.__file__
warnings.simplefilter("ignore")


def fit(estimands, *, frame=None, roles=None, **kw):
    settings = dict(
        outcome_learner=LogisticRegression(),
        treatment_learner=LogisticRegression(),
        missingness_learner=LogisticRegression(),
        estimands=estimands,
        cross_fit=False,
        random_state=1,
    )
    settings.update(kw)
    return TMLE(**settings).fit(
        _frame() if frame is None else frame,
        outcome="Y",
        treatment="A",
        covariates=("W1", "W2"),
        delta="Delta",
        **(roles or {}),
    )


def probe(label, thunk):
    try:
        print(f"[{label}] OK -> {thunk()}")
    except Exception as exc:  # noqa: BLE001
        print(f"[{label}] {type(exc).__name__}: {exc}")


probe("strata par", lambda: fit(("par",), roles={"strata": ["W2"]}))
probe("strata ey_obs", lambda: fit(("ey_obs",), roles={"strata": ["W2"]}))
r = fit(("ey0", "ey1")).single()
probe("tipping bare ey0 ey1 (no par)", lambda: r.sensitivity.tipping_gamma())
rj = fit(("ey_obs", "ey0", "ey1", "par")).single()
probe("tipping bare joint ey0 ey1 par", lambda: rj.sensitivity.tipping_gamma())
probe("tipping row joint", lambda: [
    (row.operation, row.available, getattr(row, "interpretation", None))
    for row in rj.sensitivity.capabilities if row.operation in ("tipping_gamma", "missingness")
])
fw = _frame().assign(w=np.linspace(0.5, 1.5, 400))
probe(
    "weights_estimated status",
    lambda: {k: v.inference for k, v in fit(("ey_obs", "ey0", "par"), frame=fw, roles={"weights": "w", "weights_estimated": True}).single().estimates.items()},
)
c = rj.diagnostics.truncation_curve(mechanism=True)
print(c.head(8).to_string())
f3 = _frame(arms=3)
probe(
    "stacked K3 band",
    lambda: fit(("ey_obs", "ey", "par", "paf"), frame=f3, cross_fit=True, n_folds=5, simultaneous=True).single().simultaneous is not None,
)
fcl = _frame().assign(c=np.arange(400) // 8)
probe(
    "clustered band",
    lambda: type(fit(("ey_obs", "ey0", "par", "paf"), frame=fcl, roles={"id": "c"}, simultaneous=True).single().simultaneous).__name__,
)
probe(
    "weighted band",
    lambda: type(fit(("ey_obs", "ey0", "par", "paf"), frame=fw, roles={"weights": "w"}, simultaneous=True).single().simultaneous).__name__,
)
probe("scalar weighted", lambda: fit(("ey_obs",), frame=fw, roles={"weights": "w"}).single()["ey_obs"].inference)
probe("scalar clustered", lambda: fit(("ey_obs",), frame=fcl, roles={"id": "c"}).single()["ey_obs"].inference)
probe("scalar K3 stacked", lambda: fit(("ey_obs",), frame=f3, cross_fit=True, n_folds=5).single().psi("ey_obs"))
