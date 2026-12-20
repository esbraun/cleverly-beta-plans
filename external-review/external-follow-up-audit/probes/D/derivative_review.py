"""Single-sample support witnesses for the C-TMLE0 calibration designs. No study imports."""
import json
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit, softmax
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression

from cleverly import (
    ATE, CausalStudy, CollaborativeTMLEMethod, CounterfactualMean, CrossFitting,
    Inference, ModelSpec, OddsRatio, PointTreatment, RiskRatio, Targeting,
)

W = ("W1", "W2", "W3", "W4")
N = 2000
BOUNDS = (0.025, 0.975)


def sample(row, seed):
    # Reconstruct the law from tests/studies/ctmle_derivative_laws.py:3-29,211-241.
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((N, 4))
    frame = pd.DataFrame(w, columns=W)
    if row == "clustered":
        frame["cluster"] = np.repeat(np.arange(100), 20)

    def uniform():
        if row != "clustered":
            return rng.uniform(size=N)
        shared = np.repeat(rng.standard_normal(100), 20)
        return norm.cdf((shared + rng.standard_normal(N)) * np.sqrt(0.5))

    if row == "multi_arm":
        scores = [[0.5, 0.4, -0.3, 0], [-0.4, 0.3, 0.3, 0]]
    else:
        scores = [[0.6, 0.5, -0.4, 0]]
    g = softmax(np.column_stack((np.zeros(N), w @ np.array(scores).T)), axis=1)
    a = (uniform()[:, None] > g.cumsum(axis=1)[:, :-1]).sum(axis=1)
    q = expit(np.array([-0.3, 0.2, 0.5])[a] + w[:, 1:] @ [0.6, 0.5, 0.7])
    frame["A"] = a.astype(float)
    y = (uniform() < q).astype(float)
    if row == "missing_outcome":
        observed = rng.uniform(size=N) < expit(1.2 - 0.3*a + 0.4*w[:, 1] + 0.3*w[:, 3])
        frame["Delta"] = observed.astype(float)
        y[~observed] = np.nan
    frame["Y"] = y
    return frame


def method(row, bounds):
    return CollaborativeTMLEMethod(
        strategy="derivative", lambdas=None,
        models=ModelSpec(
            outcome_learner=LogisticRegression(C=1e6, max_iter=2000, tol=1e-10),
            missingness_learner=LogisticRegression(max_iter=1000)
            if row == "missing_outcome" else None,
        ),
        cross_fitting=CrossFitting(
            enabled=row in ("stacked", "clustered"), n_folds=5, learner_folds=10,
        ),
        targeting=Targeting(g_bounds=bounds, submodel_alpha=0.995, max_iter=100, tol=1e-10),
        inference=Inference(simultaneous=False),
    )


def capture(estimate, expected):
    support = estimate.support
    record = dict(
        name=estimate.name, expected=expected, label=support.label, row=support.row,
        evidence=support.evidence, limits=support.limits, reason=support.reason,
        psi=float(estimate.psi), inference=estimate.inference, n=int(estimate.n),
    )
    try:
        record.update(ci=list(map(float, estimate.ci)), interval_scale=estimate.interval_scale)
    except Exception as exc:
        record["interval_error"] = f"{type(exc).__name__}: {exc}"
    return record


def check(row, seed):
    frame = sample(row, seed)
    study = CausalStudy(frame, design=PointTreatment(
        outcome="Y", treatment="A", adjustment=W,
        missingness="Delta" if "Delta" in frame else None,
        cluster="cluster" if "cluster" in frame else None,
    ))
    multi = row == "multi_arm"
    ref = 0.0 if multi else None
    jobs = [("ATE", ATE(reference=ref), BOUNDS)]
    if multi:
        jobs += [
            ("RR", RiskRatio(reference=ref), BOUNDS),
            ("OR", OddsRatio(reference=ref), BOUNDS),
            ("narrow RR control", RiskRatio(reference=ref), (0.1, 0.9)),
        ]
    elif row == "in_sample":
        jobs.append(("binary RR control", RiskRatio(), BOUNDS))
    jobs.append(("means", CounterfactualMean(), BOUNDS))
    for call, target, bounds in jobs:
        event = dict(design="C10." + row, seed=seed, call=call, g_bounds=bounds,
                     arm_n=frame.groupby("A").size().tolist(), observed=int(frame.Y.count()))
        estimates = []
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                fit = study.identify(target).estimate(method=method(row, bounds), random_state=0)
                for name, estimate in fit.items():
                    measured = call == "ATE" and name in ("ate", "ate[1.0 vs 0.0]", "ate[1 vs 0]")
                    estimates.append(capture(estimate, "supported" if measured else "experimental"))
                if multi and call == "means":
                    keys = {float(k[3:-1]): k for k in fit if k.startswith("ey[")}
                    for kind in ("rr", "or"):
                        try:
                            derived = fit.ratio(keys[1.0], keys[0.0], kind=kind)
                            estimates.append(dict(capture(derived, "experimental"), via="ratio"))
                        except Exception as exc:
                            event[kind + "_derived_error"] = f"{type(exc).__name__}: {exc}"
            except Exception as exc:
                event["error"] = f"{type(exc).__name__}: {exc}"
        event["warnings"] = sorted({f"{x.category.__name__}: {x.message}" for x in caught})
        print(json.dumps(dict(event, estimates=estimates), default=str), flush=True)


if __name__ == "__main__":
    for case, data_seed in (
        ("multi_arm", 420613), ("in_sample", 420614), ("stacked", 420614),
        ("missing_outcome", 420615), ("clustered", 420616),
    ):
        check(case, data_seed)
