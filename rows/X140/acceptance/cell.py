"""One run of one acceptance cell of X140 plan section 5, in its own process.

usage: PYTHONPATH=<checkout>/src python cell.py CELL OUT.json [--scale F] [--trace]

The checkout on PYTHONPATH decides the code. Fixtures come from ``../probes`` unchanged.
``--scale`` multiplies n (a smoke, or the half-size rule of the plan); ``--trace`` records the
tracemalloc peak in place of a time (the slope runs).
"""

import argparse
import ast
import json
import os
import resource
import sys
import time
import tracemalloc
import warnings
from pathlib import Path

for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"):
    assert os.environ.get(f"{name}_NUM_THREADS") == "1", "one BLAS thread"
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.longitudinal import LongitudinalData, SurvivalCTMLE
from cleverly.longitudinal import collaborative as C

PROBES = Path(__file__).resolve().parent.parent / "probes"
sys.path.insert(0, str(PROBES))

POINT = {
    # name: (n, p, strategy)
    "A-ordered": (100_000, 100, "ordered"),
    "A-ordered-300k": (300_000, 50, "ordered"),
    "A-lasso": (100_000, 20, "lasso"),
    "A-greedy": (20_000, 20, "greedy"),
    "A-oat": (100_000, 100, "oat"),
    "A-small-ordered": (1_000, 5, "ordered"),
    "A-small-lasso": (1_000, 5, "lasso"),
    "A-slope-n1p1": (20_000, 25, "ordered"),
    "A-slope-n2p1": (40_000, 25, "ordered"),
    "A-slope-n1p2": (20_000, 50, "ordered"),
    "A-slope-n2p2": (40_000, 50, "ordered"),
}
SURVIVAL = {
    # name: (n, w, T, horizon, make settings, selection folds)
    "B-main": (4_000, 20, 20, 10, {}, 5),
    "B-overlap": (4_000, 10, 20, 10, {"strong": 5.0}, 5),
    "B-uncensored": (4_000, 10, 20, 10, {"cens": False}, 5),
    "B-redundant": (4_000, 10, 20, 10, {"mode": "scaled"}, 5),
    "B-large": (30_000, 5, 20, 10, {}, 2),
    "B-small": (500, 3, 5, 3, {}, 5),
}
WIDE = (100_000, 100, 20)


def survival_make():
    """``make`` of ``rule_common.py`` alone: the rest of that file patches library internals."""
    tree = ast.parse((PROBES / "rule_common.py").read_text())
    (node,) = [x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "make"]
    space = {"np": np, "pd": pd, "LongitudinalData": LongitudinalData}
    exec(compile(ast.Module([node], []), "rule_common.make", "exec"), space)
    return space["make"]


def exact(value):
    """A JSON value that compares bit for bit."""
    if isinstance(value, np.ndarray):
        return [exact(v) for v in value.tolist()]
    if isinstance(value, (float, np.floating)):
        return float(value).hex()
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (list, tuple)):
        return [exact(v) for v in value]
    return None if value is None else str(value)


def frame(result):
    numbers = result.to_frame().select_dtypes("number")
    return {c: exact(numbers[c].to_numpy()) for c in numbers.columns}


def status(field):
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith(field + ":"):
            return int(line.split()[1]) / 1024.0
    raise KeyError(field)


def measured(run, trace):
    """``(result, numbers)``: the wall time and the peak above the memory held before it."""
    out = {}
    before = status("VmRSS")
    try:
        Path("/proc/self/clear_refs").write_text("5")
        out["peak_reset"] = abs(status("VmHWM") - before) < 64
    except OSError:
        out["peak_reset"] = False
    if trace:
        tracemalloc.start()
    start = time.perf_counter()
    result = run()
    out["wall"] = time.perf_counter() - start
    if trace:
        out["traced_mb"] = tracemalloc.get_traced_memory()[1] / 2**20
        tracemalloc.stop()
    peak = status("VmHWM") if out["peak_reset"] else resource.getrusage(
        resource.RUSAGE_SELF).ru_maxrss / 1024.0
    out["rss_input_mb"], out["rss_peak_mb"] = before, peak
    out["rss_above_mb"] = peak - before
    return result, out


def point(name, scale, trace):
    from prof_point_common import L0, make

    from cleverly.estimators import CTMLE
    from cleverly.learners import GLM

    n, p, strategy = POINT[name]
    n = max(int(n * scale), min(n, 500))
    data = make(n, p, seed=1)
    learners = {"outcome_learner": LogisticRegression(), "treatment_learner": L0()}
    if strategy == "oat":
        learners = {"outcome_learner": GLM(family="binomial"), "treatment_learner": GLM(family="binomial")}
    options = {"ordering": [f"w{i}" for i in range(p)]} if strategy == "ordered" else {}
    estimator = CTMLE(strategy=strategy, random_state=0, estimands=["ate"], **learners, **options)
    fitted, out = measured(lambda: estimator.fit(data), trace)
    result = fitted.single()
    selection = result.extra.get("ctmle")
    if hasattr(selection, "cv_risk"):
        out["cv_risk"] = exact(np.asarray(selection.cv_risk))
        out["selection"] = {
            f: exact(getattr(selection, f)) for f in ("path", "labels", "selected", "final", "n_steps")
        }
    out["estimates"] = frame(result)
    return out


def survival(name, scale, trace):
    n, w, times, horizon, settings, folds = SURVIVAL[name]
    data = survival_make()(max(int(n * scale), min(n, 500)), w, times, horizon, 1, **settings)
    estimator = SurvivalCTMLE({"a1": 1, "a0": 0}, reference="a0", outcome_learner=LogisticRegression(),
                              horizons=[horizon], selection_folds=folds, random_state=0)
    result, out = measured(lambda: estimator.fit(data), trace)
    out["cv_risk"], out["selection"] = {}, {}
    for key, record in result.selection.items():
        out["cv_risk"][str(key)] = exact(record.cv_risk)
        out["selection"][str(key)] = {
            f: exact(getattr(record, f))
            for f in ("moves", "n_steps", "selected", "train_loss", "train_penalty", "clipped", "converged")
        }
    out["estimates"] = frame(result)
    return out


class Captured(Exception):
    pass


def wide_selector(scale):
    """The selector that a fit of the wide panel builds, without its search."""
    n, w, times = WIDE
    data = survival_make()(max(int(n * scale), min(n, 500)), w, times, 10, 1)

    def stop(selector, horizons):
        raise Captured(selector)

    C.run_selection = stop
    try:
        SurvivalCTMLE({"a1": 1, "a0": 0}, reference="a0", outcome_learner=LogisticRegression(),
                      horizons=[10], selection_folds=2, random_state=0).fit(data)
    except Captured as caught:
        return caught.args[0]
    raise AssertionError("the fit made no selector")


def wide_terms(selector):
    """The accepted sets, and the 20 censoring and 20 treatment moves beside them."""
    cov = selector.mechanisms.covariates
    g1, g2 = cov[:5], (C.TREATMENT_TERM, *cov[:29])
    trials = [(g1, (*g2, cov[29 + i])) for i in range(20)]
    trials += [((*g1, cov[5 + i]), g2) for i in range(20)]
    return (g1, g2), trials


def wide_fit(scale):
    selector = wide_selector(scale)
    _, trials = wide_terms(selector)
    fit, out = measured(
        lambda: selector.mechanisms._fit_retention("full", None, trials[0][1]), False)
    out["estimates"] = [exact(part[2].coef) for part in fit.parts]
    return out


def wide_trials(scale):
    """Shipped trials against exact ones, both by this checkout: ``position`` is unchanged."""
    selector = wide_selector(scale)
    accepted, trials = wide_terms(selector)
    plan = next(p for p in selector.plans if p.label == "a1")
    m, weights = selector.mechanisms, selector.data.weights
    start = time.perf_counter()
    for g1, g2 in [accepted, *trials]:
        m.treatment("full", None, g1)
        m._retention_fits("full", None, g2)
    out = {"mechanism_fits_s": time.perf_counter() - start, "horizons": {}}

    def whole(terms, horizon):
        return selector.position(plan, "full", None, terms, None, selector.start, horizon, weights, 0)

    for horizon in (5, 10, 20):
        rows = []
        for repeat in range(3):
            def shipped():
                return [whole(t, horizon).risk for t in trials]

            def cut():
                engine = C._Trials(selector, plan, horizon, "full", None, weights)
                engine.begin(selector.start, accepted)
                risks = [engine.score(t).risk for t in trials]
                whole(trials[0], horizon)
                return risks

            taken, risks = {}, {}
            for which in ((shipped, cut) if repeat % 2 == 0 else (cut, shipped)):
                begin = time.perf_counter()
                risks[which.__name__] = which()
                taken[which.__name__] = time.perf_counter() - begin
            rows.append({**taken, "ratio": taken["cut"] / taken["shipped"],
                         "equal": risks["cut"] == risks["shipped"]})
            print(horizon, rows[-1], flush=True)
        out["horizons"][str(horizon)] = rows
    out["rss_peak_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("cell")
    parser.add_argument("out", type=Path)
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    if args.cell in POINT:
        out = point(args.cell, args.scale, args.trace)
    elif args.cell in SURVIVAL:
        out = survival(args.cell, args.scale, args.trace)
    else:
        out = {"B-wide-fit": wide_fit, "B-wide-trials": wide_trials}[args.cell](args.scale)
    out |= {"cell": args.cell, "scale": args.scale, "code": str(Path(cleverly.__file__).parent),
            "numpy": np.__version__}
    args.out.write_text(json.dumps(out))


if __name__ == "__main__":
    main()
