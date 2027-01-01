import warnings
from pathlib import Path

import cleverly
import numpy as np

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.simplefilter("ignore")

import hashlib
import sys

import pandas as pd
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression, LogisticRegression
from tests.unit.test_hidden_variance_refits import _point_fit


def record(label, r, extra=()):
    h = hashlib.sha256()

    def put(x):
        a = np.asarray(x, dtype="<f8")
        h.update(repr(a.shape).encode() + a.tobytes())

    for e in (*r.estimates.values(), *extra):
        h.update(
            repr(
                (
                    e.name,
                    e.inference,
                    e.design_status,
                    e.support,
                    e.interval_scale,
                    e.variance_source,
                    e.reference_df,
                    e.deciding_df,
                    e.bounds,
                )
            ).encode()
        )
        put([e.psi, e.variance, e.plugin_std_error, *e.plugin_interval, e.alpha])
        put(e.influence_curve)
        if e.supplies_inference:
            put([e.std_error, *e.ci, e.pvalue])
        if label.startswith("main"):
            for field in (
                "bound_ratio",
                "omission_error",
                "omission_reach",
                "omitted_curve",
                "first_order_curve",
            ):
                put(getattr(e, field))
        if label.startswith("x385"):
            put([e._added, e._hidden, e._restored])
    if r.simultaneous:
        h.update(repr(tuple(r.simultaneous.bands)).encode())
        put(r.simultaneous.critical_value)
        put(list(r.simultaneous.bands.values()))
    print(label, len(r.estimates) + len(extra), h.hexdigest(), flush=True)


def design(label, t, h):
    return np.tile([1.0, float(label == "rule")], (len(h), 1))


for repeats in (1, 3):
    record("point" + str(repeats), _point_fit(repeats)[1])
g = np.random.default_rng(726)
a, w = g.integers(2, size=(2, 800))
d = pd.DataFrame(
    {
        "A": a,
        "W": w,
        "X": g.normal(size=len(a)),
        "id": np.arange(len(a)) % 80,
        "Y": g.integers(2, size=len(a)),
        "cost": g.uniform(0, 10, len(a)),
    }
)
plans = {
    "rule": DynamicRegimen("rule", (lambda h: np.asarray(h["W"]),), rule_kind="known"),
    "ctl": 0,
}
for label, engine, folds in [
    ("binary", LTMLE, 1),
    ("continuous", LTMLE, 5),
    ("sdr", SDR, 5),
    ("clusters", LTMLE, 1),
    ("projection", LTMLE, 1),
]:
    cost = label == "continuous"
    model = (
        MSM(design=design, terms=("base", "diff"), design_kind="known")
        if label == "projection"
        else None
    )
    r = engine(
        plans,
        n_folds=folds,
        reference=None if model else "ctl",
        msm=model,
        g_bounds=(0.001, 1.0),
        random_state=21,
        simultaneous=False,
        treatment_learner=LogisticRegression(),
        q_bounds=(-1.0, 12.0) if cost else None,
        outcome_learner=LinearRegression() if cost else LogisticRegression(),
    ).fit(
        d,
        treatment=["A"],
        baseline=["W", "X"],
        outcome="cost" if cost else "Y",
        id="id" if label == "clusters" else None,
    )
    assert all(e.supplies_inference for e in r.estimates.values())
    record(label, r)
if sys.argv[1] != "x385":
    from tests.unit import (
        test_coefficient_bound as b,
    )
    from tests.unit import (
        test_longitudinal_incidence_total as i,
    )

    record("main-clipped", b.weighted(LTMLE, 1))
    r = i.fit(i.panel(150))
    record("main-total", r, [i.total(r)])
if sys.argv[1] != "main":
    from tests.unit import test_constant_level as c

    r, e = c._level_pair()
    record(
        "x385-restored",
        r,
        [r.contrast(lambda p: p[0] - p[1], [p.name for p in e.components])],
    )
    record("x385-cost", c.fit(c.panel()))
