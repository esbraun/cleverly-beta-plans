"""X174 p03: refusals and edge inputs of the longitudinal refutation tests (tmle 4b50873d).

Each case calls refute() (and planned_refits for the same keywords) and prints the exception
type and the first 160 characters of its message, or OK with the reading's statistic.
A refusal must come before any refit and planned_refits must raise the same record.
"""
from __future__ import annotations

import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators.tmle import TMLE
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
from cleverly.validation import planned_refits, refute

COLS = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
            time_varying=[[], ["L2"]], censoring=["C1", "C2"])
C = "ate_regimen[never vs always]"


def ltmle(**kw):
    return LTMLE({"always": 1, "never": 0}, n_folds=1, random_state=3,
                 outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
                 treatment_learner=LogisticRegression(max_iter=1000),
                 censoring_learner=LogisticRegression(max_iter=1000), **kw)


def case(label, res, **kw):
    out = []
    for fn in (planned_refits, refute):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                r = fn(res, **kw)
            if fn is refute:
                rec = next(iter(r.values())) if hasattr(r, "values") else r
                out.append(f"OK stat={getattr(rec, 'statistic', None)} passed={getattr(rec, 'passed', None)}")
            else:
                out.append("OK")
        except Exception as e:  # noqa: BLE001
            out.append(f"{type(e).__name__}: {str(e)[:160]}")
    print(f"[{label}]\n  plan:   {out[0]}\n  refute: {out[1]}")


def main():
    frame = make_longitudinal(n=600, seed=11)[0]
    rng = np.random.default_rng(0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = ltmle().fit(frame, **COLS)
        n = len(frame)
        w = frame[["W1"]].to_numpy().ravel()
        pt = frame.assign(A=frame["A1"], Yp=frame["Y"]).dropna(subset=["Y"])
        pres = TMLE(outcome_learner=LogisticRegression(max_iter=1000) if set(pt["Yp"].unique()) <= {0, 1}
                    else LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
                    n_folds=2, random_state=1).fit(pt, outcome="Yp", treatment="A", covariates=["W1", "W2"])[None]
    one = dict(estimand=C)
    case("panel placebo_mode=permute", res, tests=("placebo",), placebo_mode="permute", **one)
    case("panel placebo_mode=draw", res, tests=("placebo",), placebo_mode="draw", **one)
    case("point placebo_mode=markov", pres, tests=("placebo",), placebo_mode="markov")
    case("point noise_nodes=True", pres, tests=("random_common_cause",), noise_nodes=True)
    case("point future_treatment", pres, tests=("future_treatment",),
         future_treatment_control=rng.normal(size=len(pt)))
    case("ft node out of range", res, tests=("future_treatment",), future_treatment_node=2,
         future_treatment_control=rng.normal(size=n), **one)
    case("ft node=0", res, tests=("future_treatment",), future_treatment_node=0,
         future_treatment_control=rng.normal(size=n), **one)
    case("ft node=-1", res, tests=("future_treatment",), future_treatment_node=-1,
         future_treatment_control=rng.normal(size=n), **one)
    case("ft wrong length", res, tests=("future_treatment",),
         future_treatment_control=rng.normal(size=n - 1), **one)
    bad = rng.normal(size=n); bad[0] = np.inf
    case("ft inf control", res, tests=("future_treatment",), future_treatment_control=bad, **one)
    case("ft control = L2", res, tests=("future_treatment",),
         future_treatment_control=frame["L2"].to_numpy(dtype=float), **one)
    case("ft control = W1 + L2", res, tests=("future_treatment",),
         future_treatment_control=w + frame["L2"].to_numpy(dtype=float), **one)
    case("ft constant control", res, tests=("future_treatment",),
         future_treatment_control=np.ones(n), **one)
    case("ft control missing", res, tests=("future_treatment",), **one)
    case("ft control = A1 (earlier treatment)", res, tests=("future_treatment",),
         future_treatment_control=frame["A1"].to_numpy(dtype=float), **one)
    case("ft string control", res, tests=("future_treatment",),
         future_treatment_control=np.array(["a"] * n), **one)
    case("ft bool node", res, tests=("future_treatment",), future_treatment_node=True,
         future_treatment_control=rng.normal(size=n), **one)
    case("ft float node 0.5", res, tests=("future_treatment",), future_treatment_node=0.5,
         future_treatment_control=rng.normal(size=n), **one)
    case("panel noise_nodes=True", res, tests=("random_common_cause",), noise_nodes=True,
         n_replicates=3, **one)
    case("placebo n_replicates=1", res, tests=("placebo",), n_replicates=1, **one)
    case("placebo n_replicates=2", res, tests=("placebo",), n_replicates=2, **one)
    case("placebo markov explicit", res, tests=("placebo",), placebo_mode="markov",
         n_replicates=3, **one)


if __name__ == "__main__":
    main()
