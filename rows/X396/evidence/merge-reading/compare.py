"""Run from each tree with its own root and src on PYTHONPATH. Pipe parent JSON to merge."""

import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.estimators.serialize import dumps, loads
from tests.unit.test_policy_ratio_interval import _paf

assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))


warnings.simplefilter("ignore")
tree = Path.cwd().name
assert tree in ("main", "x396", "tmle")
out = {}


def mixed():
    rng = np.random.default_rng([5876, 900])
    n = 2000
    w = rng.binomial(1, 0.5, n)
    a = rng.binomial(1, 0.15, n)
    y = rng.binomial(1, np.where(w, 1 - 0.02 * (1 + 5 * a), 0.02 / 50))
    return (
        TMLE(
            outcome_learner=LogisticRegression(C=1e6, max_iter=500),
            treatment_learner=LogisticRegression(C=1e6, max_iter=500),
            random_state=2,
            n_folds=5,
            repeats=3,
            simultaneous=False,
            estimands=("rr", "ate"),
        )
        .fit(
            pd.DataFrame({"Y": y, "W": w, "A": a}),
            outcome="Y",
            treatment="A",
            covariates=["W"],
        )
        .single()
    )


def snapshot(f):
    rows = {}
    for k, e in f.estimates.items():
        values = (
            [e.psi, e.variance, e.std_error, *e.ci, e.pvalue]
            if e.supplies_inference
            else [e.psi, e.variance, e.plugin_std_error]
        )
        rows[k] = [
            np.asarray(values, dtype="<f8").tobytes().hex(),
            e.inference,
            e.support.label,
            e.support.reason,
            e.interval_scale,
            e.variance_source,
        ]
    try:
        notes = [repr(x) for x in f.summary().notes]
    except ValueError as exc:
        assert "two notes share a code" in str(exc)
        notes = str(exc)
    return [rows, notes]


def record(tag, f):
    result = snapshot(f)
    saved = loads(dumps(f))
    assert snapshot(saved) == result, tag
    if tag != "mixed":
        assert isinstance(result[1], list)
    out[tag] = result
    return saved


def pool(f, key):
    e = f[key]
    parts = [r.estimates[key] for r in f.repeats]
    diff = [(p.inference_value - e.inference_value) ** 2 for p in parts]
    base = np.median([p.variance + d for p, d in zip(parts, diff, strict=False)])
    full = np.median([p.variance + p._added + d for p, d in zip(parts, diff, strict=False)])
    factor = e.leverage.multiplier if e.leverage else 1
    np.testing.assert_allclose(e.variance, base * factor + (full - base), rtol=1e-13, atol=0)
    assert e._added == 0
    return base, full, factor


if tree != "x396":
    from tests.unit.test_static_rr_interval import _expected, _fit

    for label, kwargs in [
        ("single", {}),
        ("median", {"repeats": 3}),
        ("weighted", {"options": {"weights": "w"}}),
        ("fold", {"targeting_scheme": "fold"}),
        ("even", {"repeats": 2}),
    ]:
        obj = record(label, _fit(targets=("ey", "rr"), **kwargs))
        e = obj["rr"]
        if label == "fold":
            assert not e.supplies_inference
            continue
        assert e._static_rr and e.reads_skew_t
        np.testing.assert_allclose(e.ci, _expected(e))
        if label == "median":
            r = obj.ratio("ey[1]", "ey[0]", name="again")
            np.testing.assert_allclose([*r.ci, r.pvalue], [*e.ci, e.pvalue])
    rng = np.random.default_rng(39531)
    n = 4000
    d = pd.DataFrame({"W": rng.binomial(1, 0.5, n), "A": rng.binomial(1, 0.12, n)})
    d["Y"] = rng.binomial(1, np.where(d.A, 0.93, 0.985)).astype(float)
    d["S"] = np.arange(n) % 2
    record(
        "fold shown",
        _fit(d.drop(columns="S"), targets=("rr",), targeting_scheme="fold"),
    )
    fit = (
        AdaptiveIPTW(
            outcome_learner=LogisticRegression(),
            estimands=("rr",),
            random_state=2,
            n_folds=5,
            repeats=3,
            simultaneous=False,
        )
        .fit(
            d,
            outcome="Y",
            treatment="A",
            covariates=["W", "S"],
            strata=["S"],
            treatment_probabilities=np.column_stack([np.full(n, 0.88), np.full(n, 0.12)]),
        )
        .single()
    )
    fit = record("rr strata", fit)
    assert len(fit.estimates) == 3
    for e in fit.estimates.values():
        assert e._static_rr and e.reads_skew_t
        np.testing.assert_allclose(e.ci, _expected(e))

if tree != "main":
    from cases import case

    for mode, form, rep in [
        ("plain", "targeted", 3),
        ("strata", "targeted", 3),
        ("plain", "one_step", 2),
        ("weight", "targeted", 3),
        ("stochastic", "one_step", 1),
    ]:
        fit = record(mode + form, case(mode, form, repeats=rep))
        if mode == "strata":
            for draw in fit.repeats:
                levels = [x for k, x in draw.estimates.items() if k.startswith("ey")]
                differences = [x for k, x in draw.estimates.items() if k.startswith("ate")]
                assert len(levels) == 6 and len(differences) == 3
                assert all(x._adaptive is not None for x in levels)
                assert all(x._adaptive_pair is not None and x._added > 0 for x in differences)
        if mode == "plain" and form == "targeted":
            names = [k for k in fit.estimates if k.startswith("ey")]
            rebuilt = fit.contrast(lambda v: v[1] - v[0], names)
            native = next(x for k, x in fit.estimates.items() if k.startswith("ate"))
            assert rebuilt._adaptive_checked and rebuilt._split_added
            assert native.leverage is None and rebuilt.leverage.multiplier > 1
            assert abs(rebuilt.psi) == abs(native.psi)
            out[mode + form].append(
                np.asarray(
                    [rebuilt.psi, rebuilt.std_error, *rebuilt.ci, rebuilt.pvalue], dtype="<f8"
                )
                .tobytes()
                .hex()
            )
        for key, e in fit.estimates.items():
            if key.startswith("ate"):
                assert e._adaptive_checked and e.reads_skew_t
                if rep > 1:
                    pool(fit, key)
    fit = record("leverage", _paf(True, 3))
    for key in ("par", "paf"):
        base, full, factor = pool(fit, key)
        assert factor > 1 and full > base
        assert fit.covariance([key])[0, 0] == fit[key].variance

fit = mixed()
record("mixed", fit)
if tree != "tmle":
    print(json.dumps(out))
else:
    first, second = [json.loads(line) for line in sys.stdin]
    for parent in (first, second):
        for name, value in parent.items():
            if name != "mixed":
                assert out[name] == value, name
        assert isinstance(parent["mixed"][1], list)
    for key, parent in [("ate", first), ("rr", second)]:
        assert out["mixed"][0][key] == parent["mixed"][0][key]
        assert pool(fit, key)[2] > 1
    np.testing.assert_allclose(fit["rr"].ci, _expected(fit["rr"]))
    print("mixed", [[v[4] for v in p["mixed"][0].values()] for p in (first, second, out)])
    assert isinstance(out["mixed"][1], str) and out["mixed"][1].count("skew_widened") == 2
    print(out["mixed"][1])
    print(len(out) - 1, "single-row fits identical before and after reload")
    from unittest.mock import patch

    from cleverly._summary import note
    from cleverly.estimators import _point_summary
    from cleverly.inference import implied_correlation

    for draw in fit.repeats:
        ate = draw.estimates["ate"]
        assert (
            implied_correlation(
                ate._default_variance(), *map(ate._arm_variance, ate._difference_arms())
            )
            > 0.3
        )
    original = _point_summary.estimates_table

    def combined(*args, **kwargs):
        table, notes = original(*args, **kwargs)
        skew = [item for item in notes if item.code == "skew_widened"]
        assert len(skew) == 2
        assert "For rr," in skew[0].text and "of ate " in skew[1].text
        assert "strong correlation" in skew[1].text
        notes[notes.index(skew[0])] = note("skew_widened", " ".join(n.text for n in skew))
        notes.remove(skew[1])
        return table, notes

    with patch.object(_point_summary, "estimates_table", combined):
        for result in (fit, loads(dumps(fit))):
            assert result.summary().note_codes.count("skew_widened") == 1
    print("one combined note renders before and after reload")
