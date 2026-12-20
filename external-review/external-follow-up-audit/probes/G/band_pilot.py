"""Phase-zero records only. Invoked by band_pilot_watch.py on the reviewed worker."""
from time import monotonic

START = monotonic()

from collections import Counter
from contextlib import ExitStack, contextmanager
from dataclasses import asdict, replace
from pathlib import Path
from statistics import mean
import json
import math
import os
import sys
import traceback
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression

import cleverly
from cleverly.estimators import TMLE
from cleverly.interventions import Support
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE
from cleverly.validation import refute
from cleverly.validation._interpretation import fit_configuration, resolve
from tests.studies import refuter_calibration_band as fixture

from band_pilot_checks import (close, decision_ok, eligible_count, pilot_gate, reading,
                               require, tripwires)
from band_pilot_draws import N, Observe, Oracle, digest

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
ROOT = Path("runs/G-band-pilot")
CASES = ("PJ1", "LJ1")
TARGETS = {"PJ1": "ate_policy[up vs natural course]", "LJ1": "ate_regimen[up vs natural]"}
RENAMED = "ate_policy[up_renamed vs natural course]"
PREPARED = monotonic()


def seed_for(cell, i):
    require(cell in CASES and i in range(3), "excluded pilot indices only")
    return 812000000 + CASES.index(cell) * 1000000 + 100 * i


def sample(cell, seed):
    rng = np.random.default_rng(seed)
    w = rng.uniform(-1., 1., N)
    if cell == "PJ1":
        w2 = rng.uniform(-1., 1., N)
        position = rng.random(N)
        error = rng.uniform(-math.sqrt(3), math.sqrt(3), N)
        lower, width = w + .5*w2, 2 + .75*w
        a = lower + width * position
        y = a - (lower + width/2) + .6*w - .3*w2 + error
        require(np.max(abs(y)) < 15, "point outcome bounds")
        return pd.DataFrame(dict(W1=w, W2=w2, A=a, Y=y)), position
    data, lag_l, lag_a = {"W": w}, 0., 6.
    paths = []
    for j in (1, 2, 3):
        lag_l = rng.binomial(1, expit(.3 + .6*w + .8*lag_l)).astype(float)
        u = rng.random(N)
        paths.append(u)
        lower, width = 2 + lag_l + .5*lag_a, 2 + lag_l
        lag_a = lower + width * u
        data[f"L{j}"], data[f"A{j}"] = lag_l, lag_a
    data["Y"] = rng.binomial(1, expit(-2*(lag_a - lower - width/2))).astype(float)
    return pd.DataFrame(data), np.column_stack(paths)


def build(frame, cell, seed, renamed):
    options = dict(ratio="classifier", n_folds=5, simultaneous=False, random_state=seed)
    if cell == "PJ1":
        policy = fixture.POINT_POLICY
        if renamed:
            policy = replace(policy, name="up_renamed")
        return TMLE(policies=[fixture.NATURAL, policy], outcome_learner=LinearRegression(),
                    treatment_learner=fixture.QuadraticLogistic("point"), cross_fit=True,
                    q_bounds=(-15., 15.), **options).fit(
            frame, outcome="Y", treatment="A", covariates=["W1", "W2"],
            treatment_support=Support(fixture.point_lower, fixture.point_upper)).single()
    return LTMLE(fixture.REGIMENS, reference="natural", outcome_learner=GLM(),
                 pseudo_learner=GLM(), treatment_learner=fixture.QuadraticLogistic("panel"),
                 **options).fit(frame, continuous_treatment=fixture.PANEL_SUPPORTS,
                                **fixture.PANEL_COLUMNS)


def inspect(fit, target, panel):
    est = fit[target]
    route = getattr(fit.config.ratio_route, "route", None)
    cfg = fit_configuration(fit, target)
    expected = (("GLM()", "GLM()", "QuadraticLogistic(law='panel')") if panel
                else ("LinearRegression()", "QuadraticLogistic()"))
    require(route == "classifier" and cfg.learners == expected, f"route or learner: {route}, {cfg}")
    require(est.name == target and est.scale == "difference" and
            math.isfinite(est.psi) and math.isfinite(est.plugin_std_error), "estimate or scale")
    require(len(fit.repeats) == 1 and fit.repeats[0].folds.n_folds == 5, "outer split")
    return dict(folds=digest(fit.repeats[0].folds.assignment), route=route,
                support=est.support.label, inference=est.inference,
                psi=float(est.psi), se=float(est.plugin_std_error))


def validate_axes(cfg, cell, target, frame):
    panel = cell == "LJ1"
    events = int(frame.Y.sum()) if panel else None
    expected = dict(method="LTMLE" if panel else "TMLE", n=N,
                    estimand_kind="ate_regimen" if panel else target,
                    treatment_kind="continuous", cross_fitting="folds=5",
                    outcome_family="binomial" if panel else "gaussian",
                    inference="influence_curve", known_mechanism=False, clusters=None,
                    nodes=3 if panel else None, targeting=None if panel else "pooled",
                    arms=1, weighted=False, coarsened=False, in_sample_adaptive=False,
                    covariates_per_row=.002 if panel else .001,
                    min_event_count=min(events, N-events) if panel else None)
    for field, value in expected.items():
        require(getattr(cfg, field) == value, f"{field} differs: {cfg}")
    require(not panel or cfg.min_event_count >= 688, "panel event floor")


@contextmanager
def stage(row):
    before = monotonic()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            yield
        finally:
            row["seconds"] = monotonic() - before
            counts = Counter((x.category.__name__, str(x.message)) for x in caught)
            row["warnings"] = [[kind, msg, count] for (kind, msg), count in counts.items()]


def public_check(fit, target, label, oracle, base, cell, calls, baseline=None):
    r = 19 if label == "short" else 20
    independent = label == "draw"
    eligible = label in ("clean", "stale")
    require((baseline is not None) == (label == "stale"), "plant pairing")
    draw = "band_markov" if oracle.panel else "band_draw" if independent else "band_permute"
    row = calls[label] = dict(target=target, requested=r, expected_draw=draw,
                              expected_eligible=eligible, complete=False)
    obs = Observe(oracle, r, independent, baseline, base, row,
                  lambda result: inspect(result, target, oracle.panel))
    with stage(row):
        try:
            with ExitStack() as stack:
                obs.bind(stack, fit.estimator)
                report = refute(fit, tests=("placebo",), estimand=target, n_replicates=r,
                                random_state=base + 2, placebo_mode="draw" if independent else None)
        finally:
            obs.record()
        test = report["placebo"]
        row.update(values=test.values, ses=test.standard_errors, failures=len(test.failures),
                   expectation=test.expectation, scope=test.scope_sentence, evidence=test.evidence,
                   conditions=test.conditions, detail=test.detail, withheld=test.withheld,
                   passed=test.passed, verdict=test.verdict, rung=test.rung,
                   t=test.statistic, p=test.statistic_pvalue, mean=test.mean,
                   refit_warnings=[[w.category, w.message, w.count] for w in report.refit_warnings])
        obs.finish()
        cfg = replace(fit_configuration(fit, target), replicates=r, placebo_draw=draw)
        lookup = resolve("placebo", "t", cfg)
        row.update(study=None if lookup.evidence is None else lookup.evidence.study,
                   original_support=fit[target].support.label)
        require(lookup.licensed == eligible and lookup.rung == test.rung, "scope mismatch")
        if eligible:
            require(row["study"] == ("refuter-calibration-band", f"refuter_size/{cell}__placebo",
                                     f"refuter_power/{cell}__placebo_stale_rows"), "registry row")
        require(test.estimand == target and test.name == "placebo" and test.expectation == "~ 0"
                and test.mean_kind == "arithmetic" and test.statistic_name == "t"
                and "declared band" in test.detail and test.original == fit[target].psi,
                "public placebo declaration")
        require(len(test.values) == len(test.standard_errors) == r and not test.failures,
                "refit cardinality")
        for j, record in enumerate(obs.actual):
            require(record["psi"] == test.values[j] and record["se"] == test.standard_errors[j],
                    f"public values differ from actual refit {j}")
        kind, score, p, reject = reading(test.values, fit[target].plugin_std_error, test.original)
        row.update(expected_t=score, expected_p=p, kind=kind)
        require(close(test.mean, mean(test.values)) and close(test.statistic, score)
                and close(test.statistic_pvalue, p), "reading")
        require(decision_ok(test.rung, test.passed, test.verdict, eligible, reject), "decision")
        if eligible:
            opposite = "failed" if test.passed else "passed"
            require(not decision_ok(test.rung, not test.passed, opposite, eligible, reject),
                    "public decision mutation")
            row["flipped_rejected"] = True
        row["complete"] = True
    return obs


def pair(row, cell, i):
    base = seed_for(cell, i)
    row.update(seed=base, fit_seed=base+1, refute_seed=base+2, calls={}, fits={},
               mask_seeds=[base+j for j in range(10, 30)])
    frame, truth = sample(cell, base)
    oracle = Oracle(frame, cell == "LJ1")
    row["position_error"] = float(np.max(abs(truth - oracle.u)))
    require(row["position_error"] <= 1e-10, "recorded position inversion")

    def original(renamed=False):
        target = RENAMED if renamed else TARGETS[cell]
        rec = row["fits"][target] = {}
        with stage(rec):
            fit = build(frame.copy(deep=True), cell, base+1, renamed)
            cfg = fit_configuration(fit, target)
            rec.update(axes=asdict(cfg), support_reason=fit[target].support.reason,
                       support_row=fit[target].support.row, **inspect(fit, target, oracle.panel))
            validate_axes(cfg, cell, target, frame)
            require(np.array_equal(fit.data.treatment, oracle.own), "original treatment order")
        return fit

    fit = original()
    args = oracle, base, cell, row["calls"]
    clean = public_check(fit, TARGETS[cell], "clean", *args)
    public_check(fit, TARGETS[cell], "stale", *args, baseline=clean)
    if i == 0:
        public_check(fit, TARGETS[cell], "short", *args)
        if cell == "PJ1":
            public_check(fit, TARGETS[cell], "draw", *args)
            public_check(original(True), RENAMED, "renamed", *args)
    row["complete"] = True


def summarize(row):
    results = row["laws"] = {}
    totals = Counter()
    for cell in CASES:
        planted = []
        costs = []
        for i in range(3):
            path = ROOT / cell / f"{i}.jsonl"
            packet, = [json.loads(line) for line in path.read_text().splitlines()]
            require(path.with_suffix(".status").read_text().strip() == "0"
                    and packet["resource_ok"] and packet["child_status"] == 0, "resource check")
            trial = packet["result"]
            base = seed_for(cell, i)
            require(packet["revision"] == row["revision"] and packet["cell"] == cell
                    and packet["index"] == i and trial["phase"] == "excluded_pilot"
                    and trial["pin"] == PIN and trial["revision"] == row["revision"]
                    and trial["fit_seed"] == base + 1 and trial["refute_seed"] == base + 2
                    and trial["mask_seeds"] == list(range(base + 10, base + 30))
                    and trial["seed"] == base and trial["cell"] == cell and trial["index"] == i
                    and trial["complete"] and trial["checks"] == row["checks"], "index metadata")
            labels = {"clean", "stale"}
            if i == 0:
                labels.add("short")
                if cell == "PJ1":
                    labels.update(("draw", "renamed"))
            calls = trial["calls"]
            require(set(calls) == labels and len(trial["fits"]) == (2 if "renamed" in labels else 1),
                    "fit or scope inventory")
            totals.update(fits=len(trial["fits"]), calls=len(calls))
            for label, obs in calls.items():
                r = 19 if label == "short" else 20
                licensed = label in ("clean", "stale")
                require(obs["complete"] and obs["verified_refits"] == r
                        and obs["draws_seen"] == obs["verified_assignments"] == 2*r
                        and obs["draw_digest"] == obs["replay_digest"]
                        and obs["swapped_rejected"] and obs["route"] == "classifier"
                        and obs["administered_masks"] == (2*r if label == "stale" else 0),
                        "draw accounting")
                expected = reading(obs["values"], trial["fits"][obs["target"]]["se"],
                                   trial["fits"][obs["target"]]["psi"])
                require(decision_ok(obs["rung"], obs["passed"], obs["verdict"], licensed, expected[3])
                        and (not licensed or obs["flipped_rejected"]), "verdict accounting")
                totals.update(refits=r)
            planted.append(calls["stale"])
            costs.append(dict(index=i, import_s=trial["import_s"], peak_kib=packet["peak_kib"],
                              total_s=packet["elapsed_s"],
                              fit_s=trial["fits"][TARGETS[cell]]["seconds"],
                              clean_s=calls["clean"]["seconds"], plant_s=calls["stale"]["seconds"],
                              audit_s=sum(c["audit_seconds"] for c in calls.values()),
                              scope_s=sum(c["seconds"] for k, c in calls.items()
                                          if k not in ("clean", "stale"))
                              + trial["fits"].get(RENAMED, {}).get("seconds", 0)))
        sign = 1 if cell == "PJ1" else -1
        hits = sum(not c["passed"] and sign*c["mean"] > 0 for c in planted)
        wrong = sum(not c["passed"] and sign*c["mean"] < 0 for c in planted)
        valid = eligible_count(planted)
        results[cell] = dict(complete=valid, signed=hits, wrong_sign=wrong,
                             gate=pilot_gate(hits, wrong, valid), timings=costs)
    require(totals == dict(fits=7, calls=16, refits=318), "pilot totals")
    row.update(totals=dict(totals), complete=True,
               eligible_for_review=all(law["gate"] for law in results.values()))


def safe(value):
    if isinstance(value, dict):
        return {k: safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [safe(v) for v in value]
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return "NaN" if math.isnan(value) else ("+Inf" if value > 0 else "-Inf")
    return value


def main():
    cell, index, revision, root = sys.argv[1:]
    row = dict(pin=PIN, revision=revision, cell=cell, index=int(index), complete=False,
               import_s=PREPARED-START, phase="excluded_pilot")
    try:
        require(os.environ.get("G_BAND_WATCH") == revision, "use guarded pilot launcher")
        require(Path(cleverly.__file__).resolve().is_relative_to(Path(root).resolve()/"src") and
                Path(fixture.__file__).resolve().is_relative_to(Path(root).resolve()/"tests"),
                "library source root")
        row["checks"] = tripwires()
        if cell == "summary" and index == "0":
            summarize(row)
        else:
            pair(row, cell, int(index))
    except Exception as exc:
        row.update(error=type(exc).__name__, message=str(exc)[:1500], complete=False)
        traceback.print_exc()
    row["elapsed_s"] = monotonic() - START
    print(json.dumps(safe(row), sort_keys=True, allow_nan=False), flush=True)
    return 0 if row["complete"] else 1


if __name__ == "__main__":
    sys.exit(main())
