"""Run with the same arguments as matrix.py."""

import inspect
from dataclasses import replace
from unittest.mock import patch

from cleverly.inference import Transform, interval_reference
from cleverly.inference import influence as inf
from cleverly.inference.results import transform_estimate
from cleverly.plotting._core import estimate_interval
from matrix import build, diff, np, tree
from scipy.stats import norm, t

twice = Transform("twice", lambda x: 2 * x, lambda x: x / 2, lambda x: 2.0)
for hit in (False, True):
    f = build("rule", hit=hit, sparse=True, alpha=0.1)
    keys = list(f.estimates)
    e = f.contrast(diff, keys)
    mapped = transform_estimate(e, twice)
    direct = f.contrast(diff, keys, transform=twice)
    print(
        tree,
        "hit",
        hit,
        "diff",
        e.inference,
        e._added,
        "mapped",
        mapped.inference,
        mapped._added,
        "direct",
        direct.inference,
        direct._added,
    )
    if tree != "tmle":
        continue
    assert e._added > 0 and e._restored == hit and bool(e._contrast) != hit
    if not hit:
        np.testing.assert_allclose(mapped._added, 4 * e._added, rtol=1e-7)
        np.testing.assert_allclose(mapped.ci, direct.ci, rtol=1e-7)
    plotted = estimate_interval(e)
    np.testing.assert_allclose([plotted.lower, plotted.upper], e.ci)
    q = t.isf(0.05, e.effective_df)
    shift = e.acceleration * (2 * norm.isf(0.05) ** 2 + 1)
    width = np.array([-max(q, q - shift), max(q, q + shift)])
    s = np.sqrt(e.variance + e._added)
    print(
        "psi,V,H,df,a,q,shift,s",
        e.psi,
        e.variance,
        e._added,
        e.effective_df,
        e.acceleration,
        q,
        shift,
        s,
    )
    for move in (0, 0.03):
        x = e.psi + move
        hand = x + s * width
        got = interval_reference(e, psi=x)
        print(
            "hand",
            *hand,
            "reference",
            got.lower,
            got.upper,
            "contrast + move",
            *(np.array(e.ci) + move),
        )
        np.testing.assert_allclose(hand, [got.lower, got.upper], atol=1e-12, rtol=0)
        np.testing.assert_allclose(hand, np.array(e.ci) + move, atol=1e-12, rtol=0)
    if not hit:
        from tests.unit import test_policy_ratio_interval as tests

        tests.test_reference_of_a_contrast()
        src = inspect.getsource(interval_reference)
        line = "                _contrast=None,"
        assert src.count(line) == 1
        scope = vars(inf).copy()
        exec(src.replace(line, ""), scope)  # noqa: S102 - mutate only this inspected function in memory
        mutant = scope["interval_reference"]
        bad = mutant(e, psi=x)
        print("mutant", bad.lower, bad.upper)
        np.testing.assert_allclose(
            [bad.lower, bad.upper], x + np.sqrt(e.variance + 2 * e._added) * width
        )
        with patch.object(tests, "interval_reference", mutant):
            try:
                tests.test_reference_of_a_contrast()
            except AssertionError:
                print("test_reference_of_a_contrast PASS original, FAIL mutant")
            else:
                raise AssertionError("mutant survived")
    else:
        stale = replace(
            e, _contrast=replace(direct._contrast, bound=1.0), skew_interval=True
        )
        assert stale.ci == e.ci and stale._added == e._added
        assert not replace(stale, components=None).supplies_inference
        print("stale bound ignored, missing components refused")
