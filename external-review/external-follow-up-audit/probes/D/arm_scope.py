"""Preassigned single public fits. No registered runs, cell changes or regrading."""
import json
import math
from pathlib import Path
import sys
import warnings

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / "src")]

from sklearn.linear_model import LogisticRegression
from cleverly.estimators import CTMLE, TMLE
from tests.studies import canonical_ctmle_derivative as derivative
from tests.studies import ctmle_derivative_properties as props
from tests.studies import canonical_stratified_tmle as stratified
from tests.studies import stratified_incremental_msm_properties as natural
from tests.studies.support_cases import frame

SEED = 78021


def num(x):
    return float(x) if math.isfinite(x) else str(x)


def run(row, request, anchor, fit, *, n=2000, boundary="experimental, refusal or qualification for other targets", **flags):
    record = dict(expected_row=row, request=request, compared_with=anchor, expected=boundary,
                  n=n, seed=SEED, flags=flags)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            record["phase"] = "fit"
            result = fit()
            record["phase"] = "read"
            record["estimates"] = {}
            for key, est in result.estimates.items():
                s = est.support
                issued = bool(est.supplies_inference)
                record["estimates"][key] = dict(row=s.row, label=s.label, evidence=s.evidence,
                    limits=s.limits, reason=s.reason, inference=est.inference, issued=issued,
                    psi=num(est.psi), alpha=num(est.alpha), scale=est.scale,
                    ci=[num(x) for x in est.ci] if issued else None)
            record["phase"] = "returned"
        except Exception as exc:
            record.update(error=type(exc).__name__, message=str(exc))
        record["warnings"] = [[w.category.__name__, str(w.message)] for w in seen]
    print(json.dumps(record, allow_nan=False), flush=True)


def check_derivative(cell, request):
    # Rebuild the public constructor with the study's inbuilt lasso CV path.
    law = cell.law
    roles = dict(outcome="Y", treatment="A", covariates=list(derivative.laws.COVARIATES))
    if law.response is not None:
        roles["delta"] = "Delta"
    if law.clusters is not None:
        roles["id"] = "cluster"
    model = CTMLE(strategy="derivative", lambdas=None, learner_folds=derivative.LEARNER_FOLDS,
        outcome_learner=derivative.outcome_learner(), treatment_learner=LogisticRegression(max_iter=1000),
        missingness_learner=None if law.response is None else LogisticRegression(max_iter=1000),
        cross_fit=cell.cross_fit, n_folds=5, estimands=request, reference=0.0 if law.k > 2 else None,
        simultaneous=False, g_bounds=derivative.laws.G_BOUNDS, alpha=derivative.ALPHA,
        stratify_folds=derivative.STRATIFY_FOLDS, max_iter=100, tol=1e-10, random_state=0)
    return model.fit(law.sample(cell.n, SEED), **roles).single()


def simple(request, clustered=False, **settings):
    data = frame(300 if clustered else 1000, seed=SEED, clusters=30 if clustered else None)
    return TMLE(estimands=request, outcome_learner=LogisticRegression(max_iter=2000),
        treatment_learner=LogisticRegression(max_iter=2000), simultaneous=False,
        random_state=0, **settings).fit(data, outcome="Y", treatment="A",
            covariates=["W1", "W2"], **({"id": "cluster"} if clustered else {})).single()


def mar(request):
    return TMLE(estimands=request, outcome_learner=natural.logistic(), treatment_learner=natural.logistic(),
        missingness_learner=natural.logistic(), cross_fit=True, n_folds=natural.NATURAL_COURSE_FOLDS,
        simultaneous=False, max_iter=100, tol=1e-10, random_state=0).fit(
        natural.law.missing_sample(2000, SEED), outcome="Yobs", treatment="A", covariates=["W","V"],
        delta="Delta", strata=["V"]).single()


def main():
    cells = {c.cell: c for c in props.cells() if c.family in ("interval_calibration", "clustered_inference")}
    for suffix, key in (("multi_arm", "multi_arm"), ("in_sample", "in_sample"),
                        ("stacked", "cross_fitted"), ("missing_outcome", "missing_outcome"),
                        ("clustered", "cluster_robust")):
        cell = cells[key]
        assert cell.outcome == "correct"
        requests = [("ate", "ey")]
        if suffix == "multi_arm":
            requests.extend([("rr",), ("or",)])
        for request in requests:
            run("C10."+suffix, request, cell.estimand, lambda: check_derivative(cell, request),
                n=cell.n, cell=key)
    settings = dict(cross_fit=True, cv_evaluation=True, n_folds=2, targeting_scheme="fold")
    run("T04", ("ate","ey"), "ate", lambda: simple(("ate","ey"), **settings), n=1000)
    run(None, ("rr",), "T04 excludes P2", lambda: simple(("rr",), **settings),
        boundary="refusal or experimental", n=1000)
    for suffix, cross, cv in (("in_sample",False,False), ("stacked",True,False),
                              ("fold_evaluated",True,True)):
        run("T11."+suffix, ("ate","ey"), "ate",
            lambda: simple(("ate","ey"), clustered=True, cross_fit=cross, cv_evaluation=cv,
                           n_folds=5), n=300, J=30)
    for request in [("ey_obs",), ("par",), ("paf",)]:
        run("T16.natural_course", request, "ey_obs and its strata", lambda: mar(request))
    for row, cross in (("T13",False), ("T14",True)):
        run(row, ("ey","ate"), "in-sample primary vs stacked joint control",
            lambda: stratified.fit_cleverly(
                stratified.draw_from_seed(stratified.SCENARIO, 2000, SEED)[0], cross_fit=cross),
            boundary="check row and label only, shared target names")


if __name__ == "__main__":
    main()
