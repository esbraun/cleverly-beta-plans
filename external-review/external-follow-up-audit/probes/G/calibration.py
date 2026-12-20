"""G pilot. Run one named cell per fresh process from the audit directory.

Reads the pinned library. All positive controls that change code use temporary
in-process patches. The CLI exposes only the pilot, never an inferential run.
"""

import argparse
from collections import Counter
from dataclasses import replace
import importlib
import json
import math
import os
import time
from unittest.mock import patch
import warnings

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm, t
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.longitudinal import SDR
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly.validation import (
    BootstrapMeasurementError, GaussianAdjustmentOutcome, ReassignmentLaw,
    RelativeGaussianNoise, refute,
)
from cleverly.validation._markov_placebo import MarkovKernel

MODULE = importlib.import_module("cleverly.validation.refute")
SURV = importlib.import_module("cleverly.validation._continuous_survival_refute")
CELLS = ("continuous", "binary", "panel", "descriptive", "dummy_outcome",
         "simulated_outcome", "plasmode", "reassignment", "survival")
PILOT = 7121901
BANDS = {"bias": (-0.2, 0.2), "se_ratio": (0.85, 1.15), "coverage": (0.88, 0.99)}


class IncompleteStage(RuntimeError):
    """The incomplete record was flushed before stopping this cell."""


def safe_record(value, problems, path="stage"):
    if isinstance(value, dict):
        return {k: safe_record(v, problems, f"{path}.{k}") for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [safe_record(v, problems, f"{path}[{i}]") for i, v in enumerate(value)]
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        problems.append(f"nonfinite {path}")
        return {"nonfinite": "NaN" if math.isnan(value) else ("+Inf" if value > 0 else "-Inf")}
    return value


class ObservedDesign:
    """Observe the actual IID rows consumed by _CopyFolds.sample without redrawing."""

    def __init__(self, design, log):
        self.original = design
        self.log = log

    def __getattr__(self, name):
        return getattr(self.original, name)

    def indices(self, data, draw):
        rows, codes = self.original.indices(data, draw)
        self.log.append((draw.replicate, draw.seed, rows.tobytes(), codes is None))
        return rows, codes


def signs(rng, n):
    return rng.choice([-1.0, 1.0], n)


def error(rng, n):
    return rng.uniform(-np.sqrt(3), np.sqrt(3), n)


def logit():
    return LogisticRegression(max_iter=1000)


def point(frame, seed, *, binary=False, cross=True):
    design = PointTreatment(outcome="Y", treatment="A",
                            adjustment=tuple(c for c in frame if c.startswith("W")))
    options = {"n_folds": 5} if cross else {}
    if cross and not binary:
        options["q_bounds"] = (-6.0, 6.0)
    return CausalStudy(frame, design=design).identify(ATE(reference=0)).estimate(
        outcome_learner=logit() if binary else LinearRegression(),
        treatment_learner=logit(), cross_fit=cross, random_state=seed, **options)


def stale_patch(cell, hits):
    """Only the treatment replacement changes. Preserve shuffled arm counts."""
    def stale(a, rng):
        hits["stale"] += 1
        out = np.array(a, copy=True)
        moved = rng.permutation(len(out))[len(out) // 2:]
        out[moved] = rng.permutation(out[moved])
        return out

    if cell == "survival":
        return patch.object(SURV, "_placebo_treatment", lambda treatment, rng, mode:
                            stale(treatment, rng))
    if cell == "panel":
        original = MarkovKernel.placebo

        def trajectories(self, data, rng):
            hits["stale"] += 1
            out = np.array(original(self, data, rng), copy=True)
            keep = rng.permutation(len(out))[:len(out) // 2]
            out[keep] = np.asarray(data.treatment)[keep]
            return out

        return patch.object(MarkovKernel, "placebo", trajectories)
    return patch.object(MODULE, "_permuted_treatment", lambda data, rng:
                        stale(data.treatment, rng))


def two_tail(rho):
    x = 19 * rho**2
    return float(2 * min(chi2.cdf(x, 19), chi2.sf(x, 19)))


def trial(cell, base, index, controls=True):
    """One independent outer sample. controls=False omits costly planted refits."""
    n = 2000 if cell in ("continuous", "binary") else 1000
    streams = np.random.SeedSequence([base, CELLS.index(cell), index]).spawn(2)
    rng = np.random.default_rng(streams[0])
    seeds = [int(x) for x in streams[1].generate_state(12)]
    start = time.monotonic()
    hits = Counter()
    stable_draws = []

    def leak(data, rng, index, nodes):
        hits["leak"] += 1
        return data.with_extra_covariate(data.outcome + 0.2 * rng.normal(size=data.n),
                                         f"_noise_{index}")

    def emit(problems=(), **data):
        issues = list(problems)
        record = safe_record(dict(base=base, cell=cell, index=index, n=n,
                                  seconds=round(time.monotonic() - start, 4), **data), issues)
        record.update(complete=not issues, problems=issues)
        print(json.dumps(record, allow_nan=False), flush=True)
        if issues:
            raise IncompleteStage(f"{record['stage']} incomplete: {issues}")

    def fit_record(fit, key, truth, which="base"):
        est = fit[key]
        valid = (est.supplies_inference and math.isfinite(est.psi)
                 and math.isfinite(est.plugin_std_error) and est.plugin_std_error > 0)
        problems = [] if valid else ["missing inference or invalid estimate or SE"]
        emit(stage=which, key=key, truth=truth, estimate=float(est.psi), problems=problems,
             se=float(est.plugin_std_error), inference=est.inference,
             support=est.support.label, row=est.support.row, seed=seeds[0],
             interval=list(est.ci) if valid else None)

    def run(name, case, seed, expected, **kwargs):
        before = time.monotonic()
        problems = []
        draws = []
        design = MODULE._bootstrap_design

        def observed(*args, **options):
            return ObservedDesign(design(*args, **options), draws)

        def request():
            return refute(fit, estimand=key, tests=(name,), random_state=seeds[seed],
                          **kwargs)[name]

        try:
            if name.startswith("bootstrap_"):
                with patch.object(MODULE, "_bootstrap_design", observed):
                    test = request()
            else:
                test = request()
        except Exception as exc:
            emit(stage=name, case=case, seed=seeds[seed], expected=expected,
                 mutation_hits=hits[case], bootstrap_calls=len(draws),
                 problems=[type(exc).__name__], error=str(exc)[:800])
        v = np.asarray(test.values, dtype=float)
        out = dict(stage=name, case=case, seed=seeds[seed], expected=expected,
                   duration=round(time.monotonic() - before, 4), draws=len(v),
                   failed_draws=len(test.failures), verdict=test.verdict, rung=test.rung,
                   p=test.statistic_pvalue, statistic=test.statistic,
                   tail=test.empirical_pvalue, declared=test.declared_effect,
                   mean=float(v.mean()) if v.size else None,
                   sd=float(v.std(ddof=1)) if v.size > 1 else None,
                   withheld=test.withheld)
        if base == PILOT or name == "reassignment":
            out.update(evidence=test.evidence, detail=test.detail, scope=test.scope_sentence)
        target = kwargs.get("n_replicates", 1)
        if len(v) != target or test.failures:
            problems.append("incomplete refits")
        if len(v) and not np.isfinite(v).all():
            out["nonfinite_estimates"] = {int(i): v[i] for i in np.flatnonzero(~np.isfinite(v))}
        errors = np.asarray(test.standard_errors, dtype=float)
        if not np.isfinite(errors).all():
            out["nonfinite_errors"] = {int(i): errors[i] for i in np.flatnonzero(~np.isfinite(errors))}
        if case in ("stale", "leak", "bias", "small_se"):
            out["mutation_hits"] = hits[case]
            if hits[case] != (20 if case in ("stale", "leak") else 1):
                problems.append("mutation count mismatch")
        if name.startswith("bootstrap_"):
            ids = [(i, s) for i, s, _, _ in draws]
            out["observed_draws"] = len(draws)
            if ([i for i, _ in ids] != list(range(target)) or test.resampling != "iid"
                    or not all(d[3] for d in draws)):
                problems.append("incomplete or non-IID bootstrap design")
            if name == "bootstrap_stability":
                stable_draws.extend(draws)
            else:
                out["same_replicates_seeds_rows"] = draws == stable_draws
                out["same_record_ids"] = ids == [(r.replicate, r.seed) for r in test.records]
                if not out["same_replicates_seeds_rows"] or not out["same_record_ids"]:
                    problems.append("bootstrap draw identities differ")
                if test.empirical_pvalue is None:
                    problems.append("missing rank tail")
        descriptive = (cell == "descriptive" or name == "future_treatment"
                       or (name == "subset" and cell != "survival"))
        if descriptive:
            if test.verdict != "descriptive":
                problems.append("unexpected verdict")
        elif test.rung != "L2" or test.verdict == "descriptive":
            problems.append("intended verdict missing")
        if name == "reassignment":
            out.update(selection=dict(test.extras), fail_only=test.fail_only)
            if not test.fail_only or test.verdict == "passed" or "yours tied" not in out["selection"]:
                problems.append("missing fail-only status or selection information")
        if name in ("placebo", "subset", "negative_control_outcome", "future_treatment"):
            if test.statistic is None or test.statistic_pvalue is None:
                problems.append("missing statistic or p-value")
            elif not descriptive and (test.verdict == "failed") != (test.statistic_pvalue < 0.05):
                problems.append("verdict and p-value disagree")
        if name == "random_common_cause" and test.statistic is None:
            problems.append("missing paired shift")
        if name == "placebo" and len(v) == 20 and out["sd"] > 0:
            z = abs(v.mean()) * np.sqrt(20) / out["sd"]
            out["check_p"] = float(2 * t.sf(z, 19))
        if name in ("negative_control_outcome", "future_treatment") and test.statistic is not None:
            out["normal_tail_for_displayed_z"] = float(2 * norm.sf(abs(test.statistic)))
        if name == "subset" and len(v) == 20:
            rho = out["sd"] / (fit[key].plugin_std_error *
                              np.sqrt((n / int(0.7 * n) - 1) * n / (n - 1)))
            out.update(check_p=two_tail(rho), half_se_p=two_tail(2 * rho),
                       double_se_p=two_tail(0.5 * rho))
        if "check_p" in out and test.statistic_pvalue is not None:
            if not math.isclose(out["check_p"], test.statistic_pvalue, abs_tol=1e-10):
                problems.append("recomputed p-value mismatch")
        if name in ("dummy_outcome", "simulated_outcome", "plasmode", "reassignment"):
            truth = 0.0 if name in ("dummy_outcome", "reassignment") else 0.5
            if test.declared_effect is None or abs(test.declared_effect - truth) > 1e-10:
                problems.append("declared truth mismatch")
            if len(test.records) != target or len(errors) != target:
                problems.append("missing empirical records or standard errors")
            out["readings"] = {
                r.name: dict(estimate=r.estimate, lower=r.lower, upper=r.upper,
                             band=r.band, inside=r.inside, carries_verdict=r.carries_verdict,
                             note=r.note) for r in test.readings}
            if {r.name: tuple(r.band) for r in test.readings} != BANDS:
                problems.append("missing or changed bands")
            if name == "reassignment" and not all(r.carries_verdict for r in test.readings):
                problems.append("missing reassignment verdict eligibility")
        if test.failures:
            out["first_failure"] = str(test.failures[0])[:400]
        emit(problems=problems, **out)
        return test

    key = "ate"
    w, u = signs(rng, n), signs(rng, n)
    a = rng.binomial(1, 0.5 + 0.1 * w + 0.25 * u)
    y = 0.6 * a + 0.6 * w + error(rng, n)
    c = 0.6 * w + error(rng, n)
    pair = (c, c + u)
    if cell == "panel":
        key = "ate_regimen[always vs never]"
        l = 2 * rng.binomial(1, 0.4 + 0.2 * a) - 1
        v = signs(rng, n)
        b = rng.binomial(1, 0.5 + 0.1 * l + 0.25 * v)
        y = 0.5 * (a + b + w + l) + error(rng, n)
        later = 0.6 * l + error(rng, n)
        fit = SDR({"always": 1, "never": 0}, reference="never", n_folds=5,
                  outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
                  treatment_learner=logit(), q_bounds=(-6., 6.), simultaneous=False,
                  random_state=seeds[0]).fit(
                      pd.DataFrame(dict(W=w, A1=a, L2=l, A2=b, Y=y)), outcome="Y",
                      treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]])
        fit_record(fit, key, 1.2)
        run("future_treatment", "null", 1, "descriptive, p against 0",
            future_treatment_control=later)
        if controls:
            run("future_treatment", "hidden", 1, "descriptive, small p",
                future_treatment_control=later + v)
    elif cell == "survival":
        key = "ate_regimen[treated vs control, first @ t=0.8]"
        a = rng.binomial(1, 0.5, n)
        time_event, censor = rng.exponential(1, n), rng.exponential(5, n)
        cause = np.where(rng.random(n) < 0.25 + 0.5 * a, 1, 2)
        frame = pd.DataFrame(dict(A=a, W=rng.normal(size=n), T=np.minimum(time_event, censor),
                                  D=np.where(time_event <= censor, cause, 0)))
        fit = ContinuousSurvivalTMLE(
            [0.8], arms={"treated": 1, "control": 0}, reference="control",
            causes={1: "first", 2: "second"}, n_folds=10, learner_folds=5,
            variance="switched", random_state=seeds[0]).fit(
                frame, time="T", event="D", treatment="A", baseline=["W"])
        fit_record(fit, key, 0.5 * (1 - np.exp(-0.8)))
    elif cell == "reassignment":
        x, uniform, e = signs(rng, n), rng.random(n), error(rng, n)
        for case, z in [("null", w), ("interaction", w * x)][:2 if controls else 1]:
            frame = pd.DataFrame(dict(W=w, W2=x, A=(uniform < 0.5 + 0.25*z).astype(int),
                                      Y=z + e))
            fit = point(frame, seeds[0])
            fit_record(fit, key, 0.0, case)
            run(cell, case, 2, "no confident fail" if case == "null" else "confident fail",
                n_replicates=400, reassignment=ReassignmentLaw(effect=0.0))
        return
    else:
        binary = cell == "binary"
        if binary:
            y = rng.binomial(1, 0.4 + 0.1*w + 0.2*a)
            r = rng.random(n)
            pair = tuple((r < 0.5 + 0.1*w + d*u).astype(int) for d in (0, 0.28))
        fit = point(pd.DataFrame(dict(W=w, A=a, Y=y)), seeds[0], binary=binary,
                    cross=cell in ("continuous", "binary"))
        fit_record(fit, key, 0.2 if binary else 0.6)

    if cell in ("continuous", "binary", "panel", "survival"):
        if cell != "survival":
            run("negative_control_outcome", "null", 3, "L2, p against 0",
                negative_control_outcome=pair[0])
            if controls:
                run("negative_control_outcome", "hidden", 3, "L2, small p",
                    negative_control_outcome=pair[1])
        run("placebo", "null", 4, "L2, p against 0", n_replicates=20)
        run("subset", "null", 5, "L2" if cell == "survival" else "descriptive",
            n_replicates=20, subset_fraction=0.7)
        if controls:
            with stale_patch(cell, hits):
                run("placebo", "stale", 6, "L2, small p", n_replicates=20)
    elif cell == "descriptive":
        run("random_common_cause", "null", 7, "descriptive, near original", n_replicates=20)
        with patch.object(MODULE, "_noise_data", leak):
            run("random_common_cause", "leak", 7, "descriptive, toward 0", n_replicates=20)
        stable = run("bootstrap_stability", "null", 8, "descriptive, spread", n_replicates=100)
        for scale in (0.0, 4.0):
            noisy = run("bootstrap_measurement_error", f"sd={scale}", 8,
                        "same draws" if scale == 0 else "toward 0.84", n_replicates=100,
                        bootstrap_measurement_error=BootstrapMeasurementError(
                            variables=("W",), numeric_noise=RelativeGaussianNoise(scale)))
            delta = np.subtract(noisy.values, stable.values)
            discrepancy = float(np.abs(delta).max())
            emit(stage="paired", scale=scale, max_abs=discrepancy, drift=float(delta.mean()),
                 problems=["zero-noise difference"] if not scale and discrepancy >= 1e-10 else [])
    else:
        opts = {"n_replicates": 400}
        truth = 0.0 if cell == "dummy_outcome" else 0.5
        if cell != "dummy_outcome":
            opts["simulated_outcome"] = GaussianAdjustmentOutcome(effect=truth)
        clean = run(cell, "null", 9, f"L2 equivalence, truth {truth}", **opts)
        if controls:
            # Re-score altered copies of exactly the same records, never re-fit.
            for case in ("bias", "small_se"):
                records = tuple(replace(r, estimate=r.estimate + 0.3) if case == "bias"
                                else replace(r, std_error=r.std_error / 2) for r in clean.records)

                def replay(result, *, test, draws, **kwargs):
                    hits[case] += 1
                    if test != cell or tuple(draws) != tuple((r.replicate, r.seed) for r in records):
                        raise ValueError("generated record identity mismatch")
                    return records, ()

                with patch.object(MODULE, "_run_empirical_refits", replay):
                    run(cell, case, 9, "L2, failed", **opts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("cell", choices=CELLS)
    cell = parser.parse_args().cell
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        if os.environ.get(name) != "1":
            raise RuntimeError(f"{name} must equal 1")
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            trial(cell, PILOT, 0)
        except IncompleteStage:
            raise
        except Exception as exc:
            print(json.dumps(dict(stage="exception", cell=cell, base=PILOT, index=0,
                                  complete=False, error=type(exc).__name__,
                                  message=str(exc)[:800])), flush=True)
            raise
        finally:
            counts = Counter(w.category.__name__ for w in seen)
            print(json.dumps(dict(stage="warnings", cell=cell, counts=counts,
                                  first=[str(w.message)[:300] for w in seen[:3]])), flush=True)


if __name__ == "__main__":
    main()
