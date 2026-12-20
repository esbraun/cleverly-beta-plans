"""One fixed sample per design. Observe public placebo decisions and the refits behind them."""
import json
import math
import sys
import warnings
from collections import Counter

from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly.interventions import Support
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE
from cleverly.validation import refute
from tests.studies import refuter_calibration_band as band


def original(point, frame, route, published, seed):
    learner = (band.QuadraticLogistic("point" if point else "panel") if published
               else LogisticRegression(max_iter=2000))
    options = dict(treatment_learner=learner, ratio=route, n_folds=5,
                   simultaneous=False, random_state=seed)
    if point:
        model = TMLE(policies=[band.NATURAL, band.POINT_POLICY], cross_fit=True,
                     outcome_learner=LinearRegression(), q_bounds=band.P_Q_BOUNDS, **options)
        return model.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"],
                         treatment_support=Support(band.point_lower, band.point_upper)).single()
    model = LTMLE(band.REGIMENS, reference="natural", outcome_learner=GLM(),
                  pseudo_learner=GLM(), **options)
    return model.fit(frame, continuous_treatment=band.PANEL_SUPPORTS, **band.PANEL_COLUMNS)


def number(x):
    if x is None:
        return None
    return float(x) if math.isfinite(float(x)) else str(x)


def messages(records):
    return [dict(category=k[0], message=k[1], count=n)
            for k, n in Counter((w.category.__name__, str(w.message)) for w in records).items()]


def observe(fit, target, count, seed, row):
    # Observe Python returns. No patch, replacement estimator or private verdict calculation.
    draws = row["refits"] = []
    calls = Counter()
    modules = {"cleverly.estimators.tmle", "cleverly.longitudinal.estimator"}
    paths = {"fit_conditional_density": "cleverly.learners.density",
             "classifier_ratio": "cleverly.learners.density_ratio"}

    def watch(frame, event, value):
        if event != "return":
            return
        name = frame.f_code.co_name
        if name in paths and frame.f_globals.get("__name__") == paths[name]:
            if value is not None:
                calls[name] += 1
        elif name == "refit" and frame.f_globals.get("__name__") in modules:
            record = dict(calls)
            calls.clear()
            draws.append(record)
            try:
                estimate = value[target]
                record.update(route=value.config.ratio_route.route, psi=number(estimate.psi),
                              se=number(estimate.plugin_std_error))
            except Exception as exc:
                record["trace_error"] = repr(exc)

    previous = sys.getprofile()
    try:
        sys.setprofile(watch)
        report = refute(fit, tests=("placebo",), estimand=target,
                        n_replicates=count, random_state=seed)
    finally:
        sys.setprofile(previous)
        row["unassigned_returns"] = dict(calls)
    test = report["placebo"]
    values = [number(x) for x in test.values]
    errors = [number(x) for x in test.standard_errors]
    row.update(target_returned=test.estimand, original=number(test.original),
               values=values, standard_errors=errors, failures=len(test.failures),
               paired=(len(draws) == len(values) == len(errors) == count and
                       all((d.get("psi"), d.get("se")) == (x, y)
                           for d, x, y in zip(draws, values, errors))),
               t=number(test.statistic), p=number(test.statistic_pvalue), rung=test.rung,
               verdict=test.verdict, passed=test.passed, report_passed=report.passed,
               scope=test.scope_sentence, detail=test.detail, conditions=test.conditions,
               evidence=test.evidence, withheld=test.withheld,
               refit_warnings=[dict(category=w.category, message=w.message, count=w.count)
                               for w in report.refit_warnings])
    try:
        row["truth_value"] = bool(report)
    except TypeError as exc:
        row["undefined"] = str(exc)
    row["summary"] = report.summary().as_text()
    row["full"] = report.summary(detail="full").as_text()
    row["table"] = report.to_frame()[["rung", "verdict", "passed"]].to_dict("records")


def emit(row):
    print(json.dumps(row, allow_nan=False, default=str, sort_keys=True), flush=True)


def main():
    for point, data_seed, fit_seed, refute_seed in (
        (True, 4103, 4201, 4303), (False, 5101, 5209, 5303)
    ):
        n = 2400 if point else 2800
        data = (band.draw_point if point else band.draw_panel)(n, seed=data_seed)
        target = "ate_policy[up vs natural course]" if point else "ate_regimen[up vs natural]"
        for route, published in (("classifier", True), ("classifier", False), ("density", False)):
            base = dict(cell="PJ1" if point else "LJ1", target=target, n=n, folds=5,
                        data_seed=data_seed, fit_seed=fit_seed, refute_seed=refute_seed,
                        minority=None if point else int(data["Y"].value_counts().min()),
                        requested_route=route, published_learner=published)
            with warnings.catch_warnings(record=True) as seen:
                warnings.simplefilter("always")
                try:
                    fit = original(point, data.copy(deep=True), route, published, fit_seed)
                    est = fit[target]
                    base.update(route=fit.config.ratio_route.route, estimate=number(est.psi),
                                original_se=number(est.plugin_std_error),
                                inference=est.inference, support=est.support.label,
                                reason=est.support.reason)
                except Exception as exc:
                    emit(dict(base, fit_error=repr(exc), fit_warnings=messages(seen)))
                    continue
                base["fit_warnings"] = messages(seen)
            for count in ((20, 19) if route == "density" else (20,)):
                expected = ("descriptive" if route == "density" else
                            "L2" if published else "conditional L2 per limitations")
                row = dict(base, count=count, expected=expected)
                with warnings.catch_warnings(record=True) as seen:
                    warnings.simplefilter("always")
                    try:
                        observe(fit, target, count, refute_seed, row)
                    except Exception as exc:
                        row["error"] = repr(exc)
                    row["warnings"] = messages(seen)
                emit(row)


if __name__ == "__main__":
    main()
