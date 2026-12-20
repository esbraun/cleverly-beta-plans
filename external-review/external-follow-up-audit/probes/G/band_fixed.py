"""Two fixed samples for scope inspection only. No calibration study or verdict mutation."""
import json
import math
import warnings
from collections import Counter
from dataclasses import asdict, replace

from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly.interventions import Support
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE
from cleverly.validation import refute
from cleverly.validation._interpretation import fit_configuration, resolve
from tests.studies import refuter_calibration_band as fixture


def build(name, frame, variant):
    point = name == "PJ1"
    learner = (fixture.QuadraticLogistic("point" if point else "panel")
               if variant == "published" else LogisticRegression(max_iter=2000))
    settings = dict(ratio="density" if variant == "density" else "classifier",
                    treatment_learner=learner, n_folds=5, simultaneous=False, random_state=8)
    if point:
        return TMLE(policies=[fixture.NATURAL, fixture.POINT_POLICY],
                    outcome_learner=LinearRegression(), cross_fit=True,
                    q_bounds=(-15.0, 15.0), **settings).fit(
            frame, outcome="Y", treatment="A", covariates=["W1", "W2"],
            treatment_support=Support(fixture.point_lower, fixture.point_upper)).single()
    return LTMLE(fixture.REGIMENS, reference="natural", outcome_learner=GLM(),
                 pseudo_learner=GLM(), **settings).fit(
        frame, continuous_treatment=fixture.PANEL_SUPPORTS, **fixture.PANEL_COLUMNS)


def messages(caught):
    return [{"category": key[0], "message": key[1], "count": count}
            for key, count in Counter((w.category.__name__, str(w.message))
                                      for w in caught).items()]


def error(exc):
    return {"type": type(exc).__name__, "message": str(exc)}


def emit(row):
    print(json.dumps(row, sort_keys=True, allow_nan=False, default=str), flush=True)


def scalar(x):
    if x is None:
        return None
    return float(x) if math.isfinite(float(x)) else str(x)


def observe(fit, base, count, mode=None):
    target = base["target"]
    draw = "band_markov" if base["cell"] == "LJ1" else "band_" + (mode or "permute")
    if count != 20 or mode == "draw" or base["variant"] == "density":
        expected = "descriptive"
    elif base["variant"] == "published":
        expected = "L2 verdict"
    else:
        expected = "descriptive in validation methods, conditionally eligible on evidence page"
    row = dict(base, stage="refute", requested=count, requested_mode=mode,
               expected_draw=draw, expected=expected)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            # The public call supplies all observed verdict fields.
            report = refute(fit, estimand=target, tests=("placebo",), n_replicates=count,
                            random_state=11, placebo_mode=mode)
            test = report["placebo"]
            row["reported_refit_warnings"] = [
                dict(category=w.category, message=w.message, count=w.count)
                for w in report.refit_warnings
            ]
            row.update(returned_name=test.estimand, received=len(test.values),
                       failures=len(test.failures), finite=sum(math.isfinite(x) for x in test.values),
                       finite_ses=sum(math.isfinite(x) for x in test.standard_errors),
                       values=[scalar(x) for x in test.values], expectation=test.expectation,
                       t=scalar(test.statistic), p=scalar(test.statistic_pvalue),
                       passed=None if test.passed is None else bool(test.passed),
                       verdict=test.verdict, rung=test.rung, scope=test.scope_sentence,
                       detail=test.detail, evidence=test.evidence,
                       conditions=test.conditions, withheld=test.withheld)
        except Exception as exc:
            row["refute_error"] = error(exc)
        row["refute_warnings"] = messages(caught)
    # Separate read-only diagnostic. A predicted rung is never counted as a public verdict.
    try:
        cfg = replace(fit_configuration(fit, target), replicates=count, placebo_draw=draw)
        lookup = resolve("placebo", "t", cfg)
        row.update(configuration=asdict(cfg), predicted_rung=lookup.rung,
                   predicted_licensed=lookup.licensed,
                   predicted_study=None if lookup.evidence is None else lookup.evidence.study)
    except Exception as exc:
        row["lookup_error"] = error(exc)
    emit(row)


def main():
    for name, n, generator in (("PJ1", 2000, fixture.draw_point),
                               ("LJ1", 3000, fixture.draw_panel)):
        data = generator(n, seed=7)
        target = fixture.CELLS[name].estimand
        for variant in ("published", "user", "density"):
            row = dict(cell=name, n=n, variant=variant, sample_seed=7, fit_seed=8,
                       refute_seed=11, target=target, stage="fit",
                       requested_route="density" if variant == "density" else "classifier")
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                try:
                    fit = build(name, data.copy(deep=True), variant)
                    est = fit[target]
                    route = fit.config.ratio_route
                    row.update(name=est.name, actual_route=getattr(route, "route", None),
                               route_record=str(route), inference=est.inference,
                               support=est.support.label, support_reason=est.support.reason,
                               support_row=est.support.row, psi=scalar(est.psi))
                except Exception as exc:
                    row.update(fit_error=error(exc), fit_warnings=messages(caught))
                    emit(row)
                    continue
                row["fit_warnings"] = messages(caught)
            observe(fit, row, 20)
            observe(fit, row, 4)
            if name == "PJ1" and variant == "published":
                observe(fit, row, 20, "draw")


if __name__ == "__main__":
    main()
