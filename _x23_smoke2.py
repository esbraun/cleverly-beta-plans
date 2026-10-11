"""X23 smoke 2: compositions and post-fit readers on composite fits."""

import traceback
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.estimators import DRTMLE, TMLE

assert "beta-x23" in cleverly.__file__
warnings.simplefilter("ignore")

rng = np.random.default_rng(2)
n = 1500
W = rng.normal(size=n)
A3 = rng.choice(["a", "b", "c"], size=n)
Y = 1.0 + (A3 == "b") + 2 * (A3 == "c") + W + rng.normal(size=n)
dA = (rng.uniform(size=n) < 0.8).astype(float)
dY = (rng.uniform(size=n) < 1 / (1 + np.exp(-(1.0 - 0.5 * W)))).astype(float)
frame = pd.DataFrame(
    {
        "Y": np.where(dY == 1, Y, np.nan),
        "A": np.where(dA == 1, A3, None),
        "W": W,
        "dA": dA,
        "dY": dY,
        "wt": rng.uniform(0.5, 1.5, n),
        "cid": rng.integers(0, 150, n),
        "S": (W > 0).astype(int),
    }
)
kw = dict(
    outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000),
    missingness_learner=LogisticRegression(max_iter=1000),
    cross_fit=False,
    random_state=0,
    estimands=["ey", "ate"],
)
roles = dict(outcome="Y", treatment="A", covariates=["W", "S"], delta="dY", treatment_delta="dA")


def run(label, fn):
    try:
        out = fn()
        print("OK   ", label, out if not hasattr(out, "estimates") else {k: round(v.psi, 3) for k, v in out.estimates.items()})
        return out
    except Exception as e:  # noqa: BLE001
        print("FAIL ", label, type(e).__name__, str(e)[:300])
        traceback.print_exc(limit=3)


r_t = run("tmle K3", lambda: TMLE(**kw).fit(frame, **roles).single())
r_d = run("drtmle K3", lambda: DRTMLE(**kw).fit(frame, **roles).single())
run("drtmle K3 biv", lambda: DRTMLE(reduction="bivariate", **kw).fit(frame, **roles).single())
run("tmle weights", lambda: TMLE(**kw).fit(frame, weights="wt", **roles).single())
run("drtmle weights", lambda: DRTMLE(**kw).fit(frame, weights="wt", **roles).single())
run("tmle id", lambda: TMLE(**kw).fit(frame, id="cid", **roles).single())
run("drtmle id", lambda: DRTMLE(**kw).fit(frame, id="cid", **roles).single())
run("tmle strata", lambda: TMLE(**kw).fit(frame, strata=["S"], **roles).single())
run("drtmle strata (refused)", lambda: DRTMLE(**kw).fit(frame, strata=["S"], **roles).single())
run("tmle boot", lambda: TMLE(n_bootstrap=3, **kw).fit(frame, **roles).single().bootstrap)
run("tmle screen", lambda: TMLE(screen_treatment=True, **kw).fit(frame, **roles).single())
run("tmle default estimands", lambda: TMLE(**{**kw, "estimands": None}).fit(frame, **roles).single())
run("tmle att refused", lambda: TMLE(**{**kw, "estimands": ["att"]}).fit(frame, **roles).single())
run("tmle cross_fit refused", lambda: TMLE(**{**kw, "cross_fit": True}).fit(frame, **roles).single())
run("drtmle randomized refused", lambda: DRTMLE(randomized=True, **kw).fit(frame, **roles).single())

for label, res in (("tmle", r_t), ("drtmle", r_d)):
    if res is None:
        continue
    run(f"{label} summary", lambda res=res: res.summary()[:80])
    run(f"{label} positivity", lambda res=res: res.diagnostics.support().summary()[-900:])
    run(f"{label} nuisance", lambda res=res: [m.name for m in res.diagnostics.nuisance_models().models])
    run(f"{label} truncation", lambda res=res: res.diagnostics.truncation_curve(bounds=[0.01, 0.05]).shape)
    run(f"{label} truncation mech", lambda res=res: res.diagnostics.truncation_curve(bounds=[0.01, 0.05], mechanism=True).shape)
    run(f"{label} tilt", lambda res=res: cleverly.sensitivity.missingness_tilt(res, gamma=[0.0, 0.5]).shape)
    run(f"{label} evalue", lambda res=res: cleverly.sensitivity.evalue(res, "ate[b vs a]"))
    run(f"{label} ovb (refused)", lambda res=res: cleverly.sensitivity.omitted_variable_bounds(res))
    run(f"{label} refute placebo", lambda res=res: cleverly.validation.refute(res, tests=["placebo"], n_replicates=2, estimand="ate[b vs a]").passed)
    run(f"{label} score_check", lambda res=res: cleverly.validation.score_check(res).summary()[-300:])
    run(f"{label} save/load", lambda res=res: cleverly.load(res.save("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x23_tmp.joblib") or "C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x23_tmp.joblib").data.treatment_observed.sum())
if r_d is not None:
    from cleverly.validation.drtmle import correction_check
    run("drtmle correction_check", lambda: correction_check(r_d, tolerance=1e-6).summary()[-400:])
