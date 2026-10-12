# X29 rev 3 review probe: re-check the 1.1 table at main 287a1fb with status and shapes.
# Run from the cleverly-tmle clone: PYTHONPATH=. .venv/bin/python <this file>
import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

from cleverly.datasets import make_missing_outcome
from cleverly.estimators import CTMLE
from tests.studies.oat_per_arm_laws import cubic_logit_learner

warnings.simplefilter("ignore")
frame, _ = make_missing_outcome(n=600, seed=4)
rng = np.random.default_rng(0)
frame["S"] = rng.integers(0, 3, len(frame))
med = np.nanmedian(frame["Y"])
frame["Y"] = np.where(frame["Y"].isna(), np.nan, (frame["Y"] > med).astype(float))
full = frame.copy()
full["Y"] = full["Y"].fillna(0.0)


def fit(df, cf, roles, est=("ate", "ey1", "ey0"), **kw):
    try:
        res = (
            CTMLE(
                strategy="oat",
                outcome_learner=LogisticRegression(max_iter=1000),
                treatment_learner=cubic_logit_learner(),
                missingness_learner=LogisticRegression(max_iter=1000),
                cross_fit=cf,
                simultaneous=False,
                random_state=0,
                estimands=est,
                **kw,
            )
            .fit(df, outcome="Y", treatment="A", **roles)
        )
        r = res.single()
        nu = r.nuisance
        miss = None if nu.missingness is None else np.asarray(nu.missingness).shape
        keys = list(r.estimands) if hasattr(r, "estimands") else None
        return r, f"OK status={r.inference_status} missingness_shape={miss} keys={keys}"
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}: {str(e)[:400]}"


print("strata complete in-sample:", fit(full, False, {"strata": "S"})[1])
print("strata complete cf:", fit(full, True, {"strata": "S"})[1])
r, msg = fit(frame, False, {"delta": "Delta"})
print("delta in-sample:", msg)
if r is not None:
    from cleverly.sensitivity import missingness_tilt

    try:
        t = missingness_tilt(r, gamma=[-1.0, 1.0])
        print("  tilt on per-arm delta fit: OK", type(t).__name__)
    except Exception as e:  # noqa: BLE001
        print("  tilt:", type(e).__name__, str(e)[:200])
    print("  ci raises?", end=" ")
    try:
        r.ci()
        print("no")
    except Exception as e:  # noqa: BLE001
        print(type(e).__name__)
print("delta cf:", fit(frame, True, {"delta": "Delta"})[1])
print("delta in-sample ey_obs:", fit(frame, False, {"delta": "Delta"}, ("ey_obs",))[1])
print("delta+strata in-sample:", fit(frame, False, {"delta": "Delta", "strata": "S"})[1])
print("delta in-sample repeats=3:", fit(frame, False, {"delta": "Delta"}, repeats=3)[1])
f2 = frame.copy()
f2["DA"] = (rng.random(len(f2)) < 0.9).astype(int)
f2.loc[f2.DA == 0, "A"] = np.nan
print("treatment_delta in-sample:", fit(f2, False, {"delta": "Delta", "treatment_delta": "DA"})[1])
print(
    "shared design, treatment_delta in-sample:",
    fit(f2, False, {"delta": "Delta", "treatment_delta": "DA"}, oat_design="shared")[1],
)

# Does the shipped TMLE composite route admit strata= (the route a per-arm treatment_delta fit
# with strata would take)?
from cleverly.estimators import TMLE

try:
    res = (
        TMLE(
            outcome_learner=LogisticRegression(max_iter=1000),
            treatment_learner=LogisticRegression(max_iter=1000),
            missingness_learner=LogisticRegression(max_iter=1000),
            cross_fit=False,
            random_state=0,
            estimands=("ate", "ey1", "ey0"),
        )
        .fit(f2, outcome="Y", treatment="A", delta="Delta", treatment_delta="DA", strata="S")
        .single()
    )
    print("TMLE composite + strata in-sample: OK", res.inference_status, list(res.estimates)[:6])
except Exception as e:  # noqa: BLE001
    print("TMLE composite + strata in-sample:", type(e).__name__, str(e)[:300])
