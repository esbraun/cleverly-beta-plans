"""Read-only, deterministic exploratory assessment probes; stdout is JSONL."""
import argparse
import json
import resource
import time
import traceback

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly import sensitivity as sens
from cleverly import validation as val


class CountLogistic(LogisticRegression):
    calls = 0

    def fit(self, *args, **kwargs):
        type(self).calls += 1
        return super().fit(*args, **kwargs)


class CountLinear(LinearRegression):
    calls = 0

    def fit(self, *args, **kwargs):
        type(self).calls += 1
        return super().fit(*args, **kwargs)


def emit(**row):
    row["rss_peak_mib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(json.dumps(row, default=str), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case")
    parser.add_argument("n", type=int)
    args = parser.parse_args()
    n, case = args.n, args.case
    rng = np.random.default_rng(4715)
    if case == "targeting_masks":
        from cleverly.targeting_curves import _masks
        start = time.perf_counter()
        inverse, masks = _masks(np.arange(n), 2000, rng)
        emit(case=case, n=n, stage="default_mask_primitive", seconds=time.perf_counter()-start, units=n, draws=2000, mask_shape=masks.shape, mask_nbytes=masks.nbytes, inverse_nbytes=inverse.nbytes, exact_half_sample_counts=bool(np.all(masks.sum(axis=1) == n//2)), minimum_simultaneous_array_bytes=24*2000*n)
        return
    start = time.perf_counter()
    w = rng.normal(size=(n, 2))
    a = rng.binomial(1, expit(0.3 * w[:, 0] - 0.2 * w[:, 1]))
    continuous = case.startswith("continuous")
    y = (0.4 * a + 0.3 * w[:, 0] + rng.normal(size=n)) if continuous else rng.binomial(1, expit(-0.5 + 0.4 * a + 0.3 * w[:, 0]))
    frame = pd.DataFrame(dict(Y=y, A=a, W0=w[:, 0], W1=w[:, 1]))
    missing = case == "missingness"
    options = {}
    if missing:
        delta = rng.binomial(1, expit(0.7 + 0.15 * a + 0.2 * w[:, 1]))
        frame["delta"] = delta
        frame.loc[delta == 0, "Y"] = np.nan
        options["delta"] = "delta"
    est = TMLE(outcome_learner=CountLinear() if continuous else CountLogistic(max_iter=200), treatment_learner=CountLogistic(max_iter=200), missingness_learner=CountLogistic(max_iter=200), cross_fit=not continuous, n_folds=5, simultaneous=False, random_state=4715)
    if case in ("generated", "continuous_generated_all", "continuous_generated_default", "simulated"):
        from cleverly import ATE, CausalStudy, PointTreatment
        fitted = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W0", "W1"))).identify(ATE()).estimate(outcome_learner=CountLinear() if continuous else CountLogistic(max_iter=200), treatment_learner=CountLogistic(max_iter=200), cross_fit=not continuous, n_folds=5, simultaneous=False, random_state=4715)
    elif case == "future":
        from cleverly.longitudinal import LTMLE
        l2 = rng.normal(size=n) + 0.3*w[:, 0] + 0.3*a
        a2 = rng.binomial(1, expit(0.4*l2))
        y2 = rng.binomial(1, expit(-0.5 + 0.4*a2 + 0.3*l2 + 0.2*y))
        panel = pd.DataFrame(dict(W=w[:,0], A1=a, Y1=y, L2=l2, A2=a2, Y2=y2))
        fitted = LTMLE({"always":1,"never":0}, outcome_learner=CountLogistic(max_iter=200), pseudo_learner=CountLinear(), treatment_learner=CountLogistic(max_iter=200), n_folds=2, simultaneous=False, random_state=4715).fit(panel, outcome="Y2", treatment=["A1","A2"], baseline=["W"], time_varying=[[],["Y1","L2"]])
    else:
        fitted = est.fit(frame, outcome="Y", treatment="A", covariates=["W0", "W1"], **options).single()
    emit(case=case, n=n, stage="fixture", seconds=time.perf_counter() - start, learner_fits=CountLogistic.calls, linear_learner_fits=CountLinear.calls, cross_fit=not continuous, folds=2 if case == "future" else (5 if not continuous else 1), covariates=2, split_repeats=1, targets=len(fitted.estimates), time_nodes=2 if case == "future" else 1)

    refit_counts = [0]
    original_refit = TMLE.refit

    def counted_refit(self, *a, **kw):
        refit_counts[0] += 1
        return original_refit(self, *a, **kw)

    TMLE.refit = counted_refit
    if case == "future":
        from cleverly.longitudinal import LTMLE
        original_longitudinal_refit = LTMLE.refit

        def counted_longitudinal_refit(self, *a, **kw):
            refit_counts[0] += 1
            return original_longitudinal_refit(self, *a, **kw)

        LTMLE.refit = counted_longitudinal_refit
    auxiliary_fits = {}
    if case == "continuous_marginal":
        from sklearn.ensemble import HistGradientBoostingRegressor
        from sklearn.linear_model import QuantileRegressor
        for cls in (LinearRegression, QuantileRegressor, HistGradientBoostingRegressor):
            old = cls.fit
            name = cls.__name__

            def auxiliary_counted(self, *a, _old=old, _name=name, **kw):
                auxiliary_fits[_name] = auxiliary_fits.get(_name, 0)+1
                return _old(self, *a, **kw)

            cls.fit = auxiliary_counted

    def run(name, fn, **metadata):
        fit0, refit0 = CountLogistic.calls, refit_counts[0]
        linear0 = CountLinear.calls
        t0 = time.perf_counter()
        emit(case=case, n=n, stage=name, status="started", unix_time=time.time(), **metadata)
        try:
            result = fn()
            shape = getattr(result, "shape", None)
            if auxiliary_fits:
                metadata["auxiliary_candidate_fits"] = dict(auxiliary_fits)
            if isinstance(result, sens.SimulatedConfoundingResult):
                metadata["returned_cells"] = len(result.cells)
                metadata["failed_cells"] = sum(cell.failure is not None for cell in result.cells)
            if isinstance(result, val.RefutationResult):
                metadata["completed_test_draws"] = {test.name: len(test.values) for test in result.tests}
                metadata["failed_test_draws"] = {test.name: len(test.failures) for test in result.tests}
                metadata["reading_rungs"] = {test.name: test.rung for test in result.tests}
                metadata["test_verdicts"] = {test.name: test.passed for test in result.tests}
            emit(case=case, n=n, stage=name, status="ok", seconds=time.perf_counter() - t0, learner_fits=CountLogistic.calls-fit0, linear_learner_fits=CountLinear.calls-linear0, full_refits=refit_counts[0]-refit0, result_type=type(result).__name__, shape=shape, **metadata)
            return result
        except Exception as error:
            emit(case=case, n=n, stage=name, status="error", seconds=time.perf_counter() - t0, learner_fits=CountLogistic.calls-fit0, full_refits=refit_counts[0]-refit0, error_type=type(error).__name__, error=str(error), **metadata)
            traceback.print_exc()

    if case == "diagnostics":
        for name, fn in (("score", lambda: val.score_check(fitted)), ("nuisance", lambda: val.nuisance_diagnostics(fitted)), ("positivity", lambda: sens.positivity_report(fitted)), ("balance", lambda: sens.covariate_balance(fitted)), ("evalue", lambda: sens.evalue(fitted)), ("elements", lambda: sens.sensitivity_elements(fitted)), ("omitted_bounds", lambda: sens.omitted_variable_bounds(fitted)), ("robustness", lambda: sens.robustness_value(fitted)), ("contour", lambda: sens.contour_data(fitted)), ("marginal_binary", lambda: sens.marginal_sensitivity_bounds(fitted)), ("truncation", lambda: sens.truncation_curve(fitted)), ("validate", fitted.validate), ("assess", fitted.assess), ("assess_cached", fitted.assess)):
            run(name, fn)
    elif case == "refute_small":
        for test in val.DEFAULT_TESTS:
            run(test, lambda test=test: val.refute(fitted, tests=[test], n_replicates=2, random_state=4715), replicates=2)
    elif case == "facade":
        run("assess_cold", fitted.assess)
        run("assess_cached", fitted.assess)
    elif case == "refute_default":
        run("default", lambda: val.refute(fitted, random_state=4715), replicates=20, tests=val.DEFAULT_TESTS)
    elif case in ("bootstrap", "bootstrap_default"):
        count = None if case == "bootstrap_default" else 10
        run("bootstrap_stability", lambda: val.refute(fitted, tests=["bootstrap_stability"], n_replicates=count, random_state=4715), replicates=100 if count is None else count, repeat_budget_source="default" if count is None else "explicit")
        if case == "bootstrap_default":
            run("bootstrap_measurement_error", lambda: val.refute(fitted, tests=["bootstrap_measurement_error"], bootstrap_measurement_error=val.BootstrapMeasurementError(variables=("W0",)), random_state=4715), replicates=100, repeat_budget_source="default")
    elif case == "controls":
        run("negative_control_outcome", lambda: val.refute(fitted, tests=["negative_control_outcome"], negative_control_outcome=rng.binomial(1, expit(0.2 * w[:, 0])), random_state=4715))
    elif case == "generated":
        run("simulated_outcome", lambda: val.refute(fitted, tests=["simulated_outcome"], simulated_outcome=val.BernoulliAdjustmentOutcome(intercept=0.4, effect=0.1, adjustment_scale=0.2, link="identity"), n_replicates=10, random_state=4715), replicates=10)
    elif case in ("continuous_generated_all", "continuous_generated_default"):
        count = None if case == "continuous_generated_default" else 10
        meta = dict(replicates=400 if count is None else count, repeat_budget_source="default" if count is None else "explicit")
        run("dummy_outcome", lambda: val.refute(fitted, tests=["dummy_outcome"], dummy_outcome=val.GaussianIndependentOutcome(), n_replicates=count, random_state=4715), **meta)
        run("simulated_outcome", lambda: val.refute(fitted, tests=["simulated_outcome"], simulated_outcome=val.GaussianAdjustmentOutcome(effect=.4, adjustment_scale=.3), n_replicates=count, random_state=4715), **meta)
        run("plasmode", lambda: val.refute(fitted, tests=["plasmode"], n_replicates=count, random_state=4715), **meta)
    elif case == "measurement":
        run("bootstrap_measurement_error", lambda: val.refute(fitted, tests=["bootstrap_measurement_error"], bootstrap_measurement_error=val.BootstrapMeasurementError(variables=("W0",)), n_replicates=40, random_state=4715), replicates=40)
    elif case == "future":
        run("future_treatment", lambda: val.refute(fitted, estimand="ate_regimen[never vs always]", tests=["future_treatment"], future_treatment_control=l2 + rng.normal(size=n), random_state=4715), additional_full_estimator_fits=1, fit_note="future-treatment creates one point TMLE via .fit rather than .refit")
        run("longitudinal_default_tests", lambda: val.refute(fitted, estimand="ate_regimen[never vs always]", n_replicates=2, random_state=4715), replicates=2)
    elif case == "benchmark":
        run("benchmark", lambda: sens.benchmark(fitted, covariates=["W0"], random_state=4715))
    elif case == "simulated":
        run("simulated", lambda: sens.simulated_confounding(fitted, grid=sens.ConfounderStrengthGrid(treatment=(0., .1), outcome=(0., .1)), random_state=4715), grid_cells=4)
    elif case == "missingness":
        run("missingness_tilt", lambda: sens.missingness_tilt(fitted))
        run("tipping_gamma", lambda: sens.tipping_gamma(fitted))
    elif case == "continuous_marginal":
        run("continuous_marginal_default", lambda: sens.marginal_sensitivity_bounds(fitted), gamma=(1., 1.5, 2.))
    else:
        raise ValueError(case)


if __name__ == "__main__":
    main()
