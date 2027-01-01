import warnings
from pathlib import Path

import cleverly
import numpy as np

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.simplefilter("ignore")

from unittest.mock import patch

from cleverly import ReplicateDesign
from cleverly.estimators.serialize import dumps, loads
from cleverly.longitudinal import LongitudinalData
from cleverly.longitudinal import estimator as E
from cleverly.msm import MSM
from tests.unit import test_constant_level as c


def design(label, t, h):
    return np.full((len(h), 2), [label == "r", label != "r"], float)


def rule(h):
    return np.asarray(h["W"])


def run(route):
    d = c.panel()
    kw = {}
    fields = {"outcome": "Y", "treatment": ["A"], "baseline": ["W", "V"]}
    if route == "jackknife":
        d["id"] = d.index // 12
        kw["cluster_variance"] = route
        fields["id"] = "id"
    else:
        cols = tuple(f"w{k}" for k in range(48))
        for k, col in enumerate(cols):
            d[col] = (d.index % 48 != k) * 48 / 47
        d["wt"] = 1.0
        fields.update(
            weights="wt", replicates=ReplicateDesign(columns=cols, type="JK1")
        )
        kw["replicate_variance"] = "refit"
    m = MSM(
        design=design, terms=("rule", "other"), design_kind="known", link="identity"
    )
    return c.LTMLE(
        {"r": c.DynamicRegimen("r", (rule,), rule_kind="known"), "never": 0},
        n_folds=1,
        random_state=0,
        outcome_learner=c.LinearRegression(),
        treatment_learner=c.LogisticRegression(C=np.inf),
        q_bounds=(-1.0, 12.0),
        msm=m,
        simultaneous=False,
        **kw,
    ).fit(LongitudinalData.from_frame(d, **fields))


orig = E._msm_estimates
read = E._coefficient_reading
for route in ("refit", "jackknife"):
    for force in (False, True):
        reports = []

        def observe(*args, reports=reports, **kw):
            report = orig(*args, **kw)
            reports.append((kw, report))
            return report

        calls = []

        def override(*args, calls=calls, force=force, **kw):
            raw = read(*args, **kw)
            calls.append(raw)
            if force and len(calls) in (1, 3):
                return raw._replace(bound_ratio=0.90, omission_reach=1.0)
            return raw

        with (
            patch.object(E, "_coefficient_reading", override),
            patch.object(E, "_msm_estimates", observe),
        ):
            r = run(route)
        (one, a), (two, b) = reports[:2]
        assert one["level_plans"] and not two["level_plans"]
        assert a.level_details and not b.level_details
        assert all(x is y for x, y in zip(one["diagnostic"], two["diagnostic"]))
        name = "msm_regimen[rule]"
        status = "truncated_cumulative_plugin" if force else "constant_node_plugin"
        assert a.estimates[name].inference == status
        assert b.estimates[name].inference == (status if force else "influence_curve")
        assert E.reads_refits(b.estimates[name]) != force
        for g in (r, loads(dumps(r))):
            assert g[name].inference == status and g[name].support == r[name].support
            assert g["msm_regimen[other]"].supplies_inference
        print(
            route,
            "forced" if force else "natural",
            status,
            b.estimates[name].inference,
            r["msm_regimen[other]"].inference,
        )
