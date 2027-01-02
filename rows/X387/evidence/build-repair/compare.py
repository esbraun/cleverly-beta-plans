"""Run with each checkout's source and test paths. Compare stdout byte for byte."""

import json
import warnings
import numpy as np
import pandas as pd
from tests.unit.test_level_mean import example, fit, point, dumps, loads
from tests.unit.test_constant_level import _transform_fit, _level_pair
from cleverly.inference.multiplier import band_member
from cleverly.longitudinal.estimator import _refit_bound


def record(e):
    numbers = [e.psi, e.variance, e.plugin_std_error, e._added]
    if e.supplies_inference:
        numbers.extend([e.std_error, *e.ci])
    return [
        np.asarray(numbers, dtype="<f8").tobytes().hex(),
        e.inference,
        e.support.label,
        e.support.reason,
        band_member(e),
        bool(e._level_source),
    ]


def snapshot(name, estimates):
    print(json.dumps([name, {k: record(v) for k, v in estimates.items()}]), flush=True)


def compare(name, r, engine=None):
    for saved in (False, True):
        if saved:
            r = loads(dumps(r))
        label = name + (" saved" if saved else "")
        snapshot(label, r.estimates)
        for i, draw in enumerate(r.repeats):
            snapshot(f"{label} draw {i}", draw.estimates)
            if engine == "point":
                again, _ = r.estimator.retarget(
                    r.data, draw.nuisance, estimands=["ey_regime"]
                )
                snapshot(f"{label} retarget {i}", again)
            elif engine:
                snapshot(
                    f"{label} replay {i}", _refit_bound(r, draw, (0.05, 1.0)).estimates
                )
    print(
        json.dumps([name, [[w.category.__name__, str(w.message)] for w in caught]]),
        flush=True,
    )
    caught.clear()


with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    compare("pair", _level_pair()[0])
    for route in ("rule", "coin", "long"):
        for hit in (True, False):
            compare(route + str(hit), _transform_fit(route, hit))
from tests.unit.test_level_mean import (
    example,
    TMLE,
    LTMLE,
    Rule,
    Static,
    DynamicRegimen,
    LinearRegression,
    LogisticRegression,
    loads,
    dumps,
)


def run(engine, mode):
    f = example()
    f["V"] = f.index % 2
    fit = {}
    options = dict(
        random_state=918267,
        n_bootstrap=0,
        simultaneous=True,
        treatment_learner=LogisticRegression(),
        outcome_learner=LinearRegression(),
    )
    if mode == "weights":
        f["H"] = 1.0 + f.V
        fit["weights"] = "H"
    if mode == "strata":
        fit["strata"] = "V"
    if mode == "cluster":
        f["G"] = f.index // 5
        fit["id"] = "G"
    if mode == "missing":
        f["C"] = (f.index % 10 != 0).astype(int)
        f.loc[f.C == 0, "Y"] = np.nan
        if engine == "point":
            fit["delta"] = "C"
            options["missingness_learner"] = LogisticRegression()
        else:
            fit["censoring"] = ["C"]
            options["censoring_learner"] = LogisticRegression()
    split = mode in ("repeats", "folds")
    if mode == "repeats":
        options.update(repeats=2, simultaneous=False, n_bootstrap=0)

    def decide(h):
        return (h["W"] > 0.98).astype(int)

    if engine == "point":
        key = "ey_regime[rule]"
        options["outcome_learner"] = LogisticRegression()
        est = TMLE(
            interventions=[Rule(decide, name="rule", rule_kind="known"), Static(0)],
            cross_fit=split,
            n_folds=5,
            **options,
        )
        r = est.fit(
            f, outcome="Y", treatment="A", covariates=["W", "V"], **fit
        ).single()
    elif engine == "two":
        key = "ey_regimen[rule]"
        g = np.random.default_rng(918277)
        f["B"] = f.A
        f["A"] = g.binomial(1, 0.5, len(f))
        f["L"] = g.binomial(1, 0.5, len(f))
        if mode == "missing":
            f["D"] = 1.0
            f.loc[f.C == 0, ["L", "B", "D"]] = np.nan
            fit["censoring"] = ["C", "D"]
        plan = DynamicRegimen("rule", (1, decide), rule_kind="known")
        est = LTMLE({"rule": plan}, n_folds=5 if split else 1, **options)
        r = est.fit(
            f,
            outcome="Y",
            treatment=["A", "B"],
            baseline=["W", "V"],
            time_varying=[[], ["L"]],
            **fit,
        )
    else:
        key = "ey_regimen[rule]"
        plan = DynamicRegimen("rule", (decide,), rule_kind="known")
        est = LTMLE({"never": 0, "rule": plan}, n_folds=5 if split else 1, **options)
        r = est.fit(
            f,
            outcome="Y",
            treatment=["A"],
            baseline=["W", "V"],
            time_varying=[[]],
            **fit,
        )
    compare(engine + " " + mode, r, engine)


with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    for engine in ("point", "long", "two"):
        for mode in (
            "raw",
            "weights",
            "missing",
            "folds",
            "cluster",
            "repeats",
            "strata",
        ):
            if mode != "strata" or engine == "point":
                run(engine, mode)


def sparse(case):
    """The allowance adds to the interval the same fit reports without the level check."""
    n, q, o, a = (60, 0.3, 0.3, 0.4) if case == "small" else (400, 0.02, 0.4, 0.4)
    g = np.random.default_rng(387)
    while True:
        w, t = g.uniform(size=n), g.binomial(1, a, n)
        rule = (w > 1 - q).astype(int)
        y = np.where((t == 1) & (rule == 1), 0, g.binomial(1, o, n))
        if ((t == 1) & (rule == 1)).sum() >= 3:
            break
    f = pd.DataFrame({"W": w, "A": t, "Y": y, "H": 1.0})
    if case == "heavy":
        f.loc[f.index[(f.W < 0.5) & (f.A == 0)][0], "H"] = 40.0

    def run():
        return (
            TMLE(
                interventions=[
                    Rule(
                        lambda d: (d["W"] > 1 - q).astype(int),
                        name="rule",
                        rule_kind="known",
                    ),
                    Static(0),
                ],
                outcome_learner=LogisticRegression(),
                treatment_learner=LogisticRegression(),
                cross_fit=False,
                random_state=1,
            )
            .fit(f, outcome="Y", treatment="A", covariates=["W"], weights="H")
            .single()
        )

    result = run()
    e = result["ey_regime[rule]"]
    compare("sparse " + case, result, "point")


with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    sparse("small")
    sparse("heavy")
