"""One numerical thread. Hash public scalars, status, support, curves and whole bands."""

import sys, warnings, hashlib
from pathlib import Path
import numpy as np
import cleverly
from tests.unit.test_constant_level import (
    fit,
    panel,
    DynamicRegimen,
    LTMLE,
    LogisticRegression,
    MSM,
)
from tests.unit.test_hidden_variance_refits import _point_fit
from cleverly.estimators import TMLE
from cleverly.interventions import Static, Rule

warnings.filterwarnings("ignore")
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")


def record(label, result):
    h = hashlib.sha256()

    def put(x):
        h.update(np.array(x, dtype="<f8").tobytes())

    def add(e):
        h.update(
            repr((e.name, e.inference, e.interval_scale, e.variance_source, e.support)).encode()
        )
        put([e.psi, e.variance, e.plugin_std_error, *e.plugin_interval])
        put(e.influence_curve)
        if e.supplies_inference:
            put([e.std_error, *e.ci, e.pvalue])

    names = []
    for e in result.estimates.values():
        if (
            label in ("binary", "point", "mixed")
            and e.scale == "difference"
            and ("[r" in e.name or " vs r" in e.name)
        ):
            continue
        if e.scale == "level":
            names.append(e.name)
        add(e)
    if label in ("binary", "point"):
        for k in ("rr", "or"):
            for pair in [names, names[::-1]]:
                add(result.ratio(*pair, kind=k))
    band = result.simultaneous
    if band:
        put([band.critical_value, *[v for limits in band.bands.values() for v in limits]])
        h.update(repr(tuple(band.bands)).encode())
    print(label, len(names), len(band.bands) if band else 0, h.hexdigest(), flush=True)


d = panel(0, True)
record("binary", fit(d, binary=True, reference="never"))
record("cost", fit(panel(), reference="never"))
record("median", fit(d, binary=True, folds=5, repeats=3))
record("ordinary", _point_fit()[1])
plans = {
    "rule": DynamicRegimen("rule", (lambda h: np.asarray(h["W"]),), rule_kind="known"),
    "never": 0,
    "always": 1,
}
opts = {
    "random_state": 0,
    "outcome_learner": LogisticRegression(),
    "treatment_learner": LogisticRegression(),
}
for label, g in [("cluster", 5), ("singleton", 1), ("mixed", 0), ("coefficient", 0)]:

    def design(plan, t, h):
        return np.tile([1.0, float(plan == "rule"), float(plan == "always")], (len(h["W"]), 1))

    msm = (
        MSM(design=design, terms=("base", "rule", "always"), link="identity", design_kind="known")
        if label == "coefficient"
        else None
    )
    r = LTMLE(plans, n_folds=1, reference=None if msm else "never", msm=msm, **opts).fit(
        d.assign(group=d.index // max(g, 1)),
        treatment=["A"],
        baseline=["W", "V"],
        outcome="Y",
        id="group" if g else None,
    )
    record(label, r)
for label, repeats in [("point", 1), ("split", 3)]:
    r = (
        TMLE(
            interventions=[Static(0), Rule(lambda h: h["W"], "r", rule_kind="known")],
            estimands=None,
            cross_fit=repeats > 1,
            repeats=repeats,
            n_folds=3,
            **opts,
        )
        .fit(d, treatment="A", covariates=["W", "V"], outcome="Y")
        .single()
    )
    record(label, r)
