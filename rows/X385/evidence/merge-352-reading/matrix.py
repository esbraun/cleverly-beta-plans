"""Run separately with each checkout on PYTHONPATH. No study draws."""

import hashlib
import json
import sys
from pathlib import Path

import cleverly
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

tree = sys.argv[1]
assert (
    Path(cleverly.__file__).resolve()
    == Path(tree, "src/cleverly/__init__.py").resolve()
)
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps, loads
from cleverly.interventions import Rule, Static, Stochastic
from cleverly.longitudinal import LTMLE, DynamicRegimen


def decide(h):
    return np.asarray(h["W"], float)


def coin(h):
    return np.column_stack([1 - 0.5 * h["W"], 0.5 * h["W"]])


def frame(hit, sparse):
    i = np.arange(1200)
    w, a = i % 2, (i // 2) % 2
    y = ((i // 4 * 37 + w * 7 + a * 5) % 101 < 30 + 10 * w + 20 * a).astype(float)
    if hit or sparse:
        y[(a == 1) & (w == 1)] = 0
        if not hit:
            y[3] = 1
    return pd.DataFrame({"W": w, "A": a, "V": (i // 4) % 7, "Y": y})


def build(route, hit=False, sparse=False, repeats=1, alpha=0.05):
    d = frame(hit, sparse)
    opts = {
        "outcome_learner": LogisticRegression(),
        "treatment_learner": LogisticRegression(),
        "random_state": 7,
        "repeats": repeats,
        "alpha_sig": alpha,
        "simultaneous": False,
    }
    if route == "long":
        rules = {"r": DynamicRegimen("r", (decide,), rule_kind="known"), "never": 0}
        return LTMLE(
            rules, reference="never", n_folds=3 if repeats > 1 else 1, **opts
        ).fit(d, treatment=["A"], baseline=["W", "V"], outcome="Y")
    extra = {}
    if route in ("natural", "missing"):
        opts.update(estimands=("ey0", "ey_obs", "par", "paf"))
        if route == "missing":
            d["R"] = (d.index % 13 != 0).astype(int)
            d.loc[d.R == 0, "Y"] = np.nan
            opts.update(missingness_learner=LogisticRegression())
            extra.update(delta="R")
    elif route in ("static", "cluster"):
        opts.update(estimands=("ey1", "ey0", "ate", "rr", "or"))
        if route == "cluster":
            d["G"] = d.index // 5
            extra.update(id="G")
    else:
        rule = (
            Stochastic(coin, "r", density_kind="known")
            if route == "coin"
            else Rule(decide, "r", rule_kind="known")
        )
        opts.update(interventions=[Static(0), rule], estimands=["ey_regime"])
    return (
        TMLE(cross_fit=repeats > 1, n_folds=3, **opts)
        .fit(d, outcome="Y", treatment="A", covariates=["W", "V"], **extra)
        .single()
    )


def diff(p):
    return p[0] - p[1]


def read(f):
    result = dict(f.estimates)
    names = [k for k, e in result.items() if e.scale == "level"]
    assert len(names) == 2, names
    for order, keys in enumerate((names, names[::-1])):
        result[f"d{order}"] = f.contrast(diff, keys)
        for kind in ["rr", "or"]:
            result[kind + str(order)] = f.ratio(*keys, kind=kind)
    return result


def digest(e):
    nums = [
        e.psi,
        e.variance,
        e.plugin_std_error,
        *e.plugin_interval,
        e._plugin_pvalue(),
        e._added,
        e._hidden,
        e.alpha,
        e.effective_df,
        e.acceleration,
    ]
    if e.supplies_inference:
        nums.extend([e.std_error, *e.ci, e.pvalue])
    raw = (
        np.asarray(nums, "<f8").tobytes()
        + np.asarray(e.influence_curve, "<f8").tobytes()
    )
    return [
        e.inference,
        e.interval_scale,
        e.variance_source,
        e.support.label,
        hashlib.sha256(raw).hexdigest(),
        float(e._added),
        bool(getattr(e, "_restored", False)),
        bool(getattr(e, "_contrast", None)),
        hashlib.sha256(e.support.reason.encode()).hexdigest(),
    ]


if __name__ == "__main__":
    for route in ["static", "cluster", "natural", "missing", "rule", "coin", "long"]:
        for hit, sparse, repeats, alpha in [
            (False, False, 1, 0.05),
            (False, True, 1, 0.1),
            (True, False, 1, 0.05),
            (True, False, 1, 0.1),
            (False, True, 3, 0.05),
            (True, False, 3, 0.1),
        ]:
            key = f"{route}-{int(hit)}{int(sparse)}-{repeats}-{alpha}"
            f = build(route, hit, sparse, repeats, alpha)
            a = {k: digest(e) for k, e in read(f).items()}
            b = {k: digest(e) for k, e in read(loads(dumps(f))).items()}
            assert a == b, key
            print(json.dumps([key, a]), flush=True)
