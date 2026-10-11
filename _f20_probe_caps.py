import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.estimators import TMLE
from tests.unit.test_attributable_mar_stack import _frame

assert "beta-f20" in cleverly.__file__
warnings.simplefilter("ignore")


def fit(estimands, arms=2, **kw):
    return (
        TMLE(
            outcome_learner=LogisticRegression(),
            treatment_learner=LogisticRegression(),
            missingness_learner=LogisticRegression(),
            estimands=estimands,
            cross_fit=False,
            random_state=1,
            **kw,
        )
        .fit(_frame(arms=arms), outcome="Y", treatment="A", covariates=("W1", "W2"), delta="Delta")
        .single()
    )


res = fit(("ey_obs", "ey0", "par", "paf"))
print(type(res.diagnostics).__name__, type(res.sensitivity).__name__)
for label, call in [
    ("support", lambda: res.diagnostics.support()),
    ("score", lambda: res.diagnostics.score_equations()),
    ("nuisance", lambda: res.diagnostics.nuisance_models()),
    ("trunc", lambda: res.diagnostics.truncation_curve()),
    ("trunc_mech", lambda: res.diagnostics.truncation_curve(mechanism=True)),
    ("evalue_par", lambda: res.sensitivity.evalue("par")),
    ("ovb_par", lambda: res.sensitivity.omitted_confounding("par")),
    ("ovb_ey0", lambda: res.sensitivity.omitted_confounding("ey0")),
    ("tilt", lambda: res.sensitivity.missingness()),
    ("tilt_par", lambda: res.sensitivity.missingness(estimands=["par", "ey0"])),
    ("tipping", lambda: res.sensitivity.tipping_gamma()),
    ("simconf", lambda: res.sensitivity.simulated_confounding("par")),
    ("refute", lambda: res.diagnostics.refute(estimand="par", tests=("placebo", "subset"), n_replicates=2, random_state=1)),
]:
    try:
        out = call()
        print("OK", label, type(out).__name__, str(out)[:300].replace("\n", " | "))
    except Exception as e:  # noqa: BLE001
        print("ERR", label, type(e).__name__, str(e)[:400])
caps = {c.operation: c for c in res.capabilities()} if hasattr(res, "capabilities") else {}
for op in ("missingness", "tipping_gamma", "support", "evalue"):
    c = caps.get(op)
    if c is not None:
        print(op, c.status, c.available, c.reason, "|", c.interpretation)
