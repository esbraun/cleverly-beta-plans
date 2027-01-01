"""Additional inactive controls and sparse attributable contrasts."""

import json

from matrix import TMLE, LogisticRegression, digest, dumps, frame, loads, np, read, tree
from sklearn.linear_model import LinearRegression

for route in [
    "weights",
    "stacked",
    "fold",
    "gaussian",
    "mar",
    "strata",
    "rare",
    "rare-mar",
    "rare-repeat",
]:
    rare = route.startswith("rare")
    d = frame(False, False)
    if rare:
        d.A = (d.index % 49 == 0).astype(int)
        d.Y = ((d.index * 29 % 97 < 5) & (d.A == 0)).astype(float)
    cont = route == "gaussian"
    if cont:
        d.Y = d.Y + d.V * 0.1
    options = {}
    settings = {}
    if route == "weights":
        d["weight"] = d.V + 1
        options.update(weights="weight")
    if route == "strata":
        options.update(strata="W")
    if route in ("mar", "rare-mar"):
        d["R"] = (d.index % 19 != 0).astype(int)
        d.loc[d.R == 0, "Y"] = np.nan
        options.update(delta="R")
        settings.update(missingness_learner=LogisticRegression())
    if cont:
        settings.update(q_bounds=(-1.0, 3.0))
    f = (
        TMLE(
            outcome_learner=LinearRegression() if cont else LogisticRegression(),
            treatment_learner=LogisticRegression(),
            random_state=8,
            simultaneous=False,
            cross_fit=route in ("stacked", "fold", "rare-repeat"),
            cv_evaluation=route == "fold",
            n_folds=5,
            repeats=3 if route == "rare-repeat" else 1,
            estimands=("ey0", "ey_obs", "par", "paf")
            if rare
            else ("ey0", "ey1", "ate"),
            **settings,
        )
        .fit(d, outcome="Y", treatment="A", covariates=["W", "V"], **options)
        .single()
    )

    def values(f, cont=cont, route=route):
        rows = f.estimates if cont or route == "strata" else read(f)
        return {k: digest(e) for k, e in rows.items()}

    a = values(f)
    assert a == values(loads(dumps(f)))
    if rare and tree != "x385":
        for k in ("par", "paf"):
            e = f[k]
            assert e._added > 0 or e._split_added
            np.testing.assert_allclose(e.std_error**2, e.variance + e._added)
    print(json.dumps([route, a]), flush=True)
