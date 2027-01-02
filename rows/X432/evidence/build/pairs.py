"""Fixed scope samples. Run on either source tree, never on study records."""

import warnings, json, hashlib
from pathlib import Path
from battery import _fit, _excluded_doses
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.longitudinal import LTMLE, SDR


def draw(seed, n=600):
    r = np.random.default_rng([990421, seed])
    w = r.normal(size=n)
    a = 2.5 + 0.5 * w + r.normal(size=n)
    b = 2 + 0.3 * a + r.normal(size=n)
    y = r.binomial(1, 1 / (1 + np.exp(0.8 - 0.3 * a - 0.3 * w)))
    return pd.DataFrame(dict(Y=y, A=a, B=b, W=w, wt=1.05 + 0.3 * (np.arange(n) % 3)))


def fit(d, panel, folds=1):
    kw = dict(outcome_learner=lr, treatment_learner=lr, random_state=3, simultaneous=False)
    if panel:
        return (SDR if panel == "SDR" else LTMLE)(
            {"n": Shift(0.0, cap=None), "u": Shift(0.3, cap=None)},
            reference="n",
            n_folds=folds,
            pseudo_learner=LinearRegression(),
            **kw,
        ).fit(
            d,
            outcome="Y",
            treatment=["A", "B"],
            baseline=["W"],
            time_varying=[[], []],
            continuous_treatment=["A", "B"],
            weights="wt",
        )
    return (
        TMLE(
            policies=[Shift(0.3, cap=None), Shift(-0.2, cap=None)],
            cross_fit=folds > 1,
            n_folds=max(5, folds),
            **kw,
        )
        .fit(
            d,
            outcome="Y",
            treatment="A",
            covariates=["W"],
            treatment_kind="continuous",
            weights="wt",
        )
        .single()
    )


lr = LogisticRegression(C=np.inf, solver="newton-cholesky", max_iter=200, tol=1e-12)


def sig(f):
    records = []
    for name, x in f.estimates.items():
        buf = np.r_[x.psi, x.std_error, x.ci, x.influence_curve]
        records.append(
            [
                str(name),
                hashlib.sha256(buf.tobytes()).hexdigest(),
                x.support.label,
                str(x.inference),
            ]
        )
    return records


def run(key, fn):
    with warnings.catch_warnings(record=True) as notices:
        warnings.simplefilter("always")
        result = fn()
    print(
        json.dumps(
            [
                key,
                sig(result),
                [(v.category.__name__, str(v.message)) for v in notices],
                [[float(x.psi), float(x.std_error)] for x in result.estimates.values()],
            ]
        ),
        flush=True,
    )


if __name__ == "__main__":
    for panel in (False, "LTMLE", "SDR"):
        for seed in range(4):
            d = draw(seed)
            r = np.random.default_rng(seed)
            e = d.iloc[:70].assign(wt=0.0)
            far = e.assign(A=r.uniform(-9, 14, 70), B=r.uniform(-9, 14, 70))
            lo, hi = d.A.quantile([0.02, 0.98])
            cut = d.assign(wt=d.wt.where(d.A.between(lo, hi), 0.0))
            for label, frame in [
                ("positive", d),
                ("copies", pd.concat([d, e], ignore_index=True)),
                ("far", pd.concat([d, far], ignore_index=True)),
                ("trim", cut),
                ("deleted", cut[cut.wt > 0].reset_index(drop=True)),
                ("folds", d),
            ]:
                run(
                    f"{panel or 'TMLE'} {seed} {label}",
                    lambda: fit(frame, panel, 5 if label == "folds" else 1),
                )
    for route in (
        "policy",
        "atoms",
        "joint",
        "LTMLE",
        "SDR",
        "panel",
        "curve",
        "curve_strata",
        "msm",
    ):
        for i, frame in enumerate(_excluded_doses()):
            run(f"{route} {i} density", lambda: _fit(frame, route, "density"))
            if route in ("joint", "atoms", "panel", "policy", "LTMLE", "SDR") and (
                not i or route == "joint"
            ):
                run(f"{route} {i} classifier", lambda: _fit(frame, route))
