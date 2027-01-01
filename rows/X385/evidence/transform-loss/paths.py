"""Run from the workspace root with base or tmle on its own import path."""

import sys
from pathlib import Path
from dataclasses import replace
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "merge-352-reading"))
from matrix import build, diff, tree, dumps, loads
from cleverly.inference import Transform, median_estimates
from cleverly.inference.results import transform_estimate, smooth_contrast, median_derived
from cleverly.inference.multiplier import band_member, simultaneous_bands, median_bands
from cleverly.inference.influence import bootstrap_is_diagnostic, interval_reference
from cleverly.inference.results import linear_functional
from cleverly.interventions.learned import mean_over_splits
from cleverly.longitudinal.estimator import _refit_bound
from cleverly.exceptions import CapabilityError

warnings.simplefilter("ignore")
T = Transform.log()


def g(p):
    return [1.0, -1.0]


def state(e):
    return (e.inference, e.supplies_inference)


def attempt(fn):
    try:
        value = fn()
    except (ValueError, CapabilityError) as exc:
        return type(exc).__name__
    return state(value) if hasattr(value, "inference") else type(value).__name__


def check(f, route, label, items=None):
    items = f.estimates if items is None else items
    names = sorted((k for k, e in items.items() if e.scale == "level"), key=lambda k: -items[k].psi)

    def contrast(fn=diff, keys=names, **kw):
        if label != "retarget":
            return f.contrast(fn, keys, **kw)
        return smooth_contrast(items, fn, keys, n=f.n, alpha=0.1, **kw)

    d = contrast(gradient=g)
    direct = contrast(gradient=g, transform=T)
    later = transform_estimate(d, T)
    print(route, label, "raw", state(d), d._added, "direct", state(direct), "later", state(later))
    assert not direct.supplies_inference
    if tree == "tmle":
        assert state(direct) == state(later)
    if label != "fit":
        return
    assert d._restored
    print("separate", state(transform_estimate(replace(d, inference="separated_score_plugin"), T)))
    held = replace(d, inference="separated_score_plugin")
    print("separate user", state(smooth_contrast({"d": held}, lambda p: 2 * p[0], ["d"], n=f.n)))
    print("support equal", direct.support == later.support)
    print(
        "interval_reference",
        interval_reference(d).supplies_inference,
        interval_reference(d, psi=d.psi + 0.01).supplies_inference,
        interval_reference(later).supplies_inference,
    )
    print(
        "linear",
        state(linear_functional({"d": d}, {"d": 2}, n=f.n, name="double", scale="difference")),
    )
    print("ratios", [(k, attempt(lambda: f.ratio(*names, kind=k))) for k in ("rr", "or")])
    print("scale direct", state(contrast(lambda p: 100 * diff(p))))
    print("nested helper", state(smooth_contrast({"d": d}, lambda p: 100 * p[0], ["d"], n=f.n)))
    stored = next((e for e in items.values() if e._restored), None)
    if stored:
        print(
            "stored",
            stored.name,
            "function",
            state(f.contrast(lambda p: 100 * p[0], [stored.name])),
            "nested",
            state(f.contrast(diff, [stored.name, names[0]])),
            "ratio",
            attempt(lambda: f.ratio(stored.name, names[0])),
        )
    neighbor = items[names[0]]
    family = {"d": d, "n": neighbor}
    reports = [family] * 3
    print(
        "mean",
        attempt(lambda: mean_over_splits([{"d": d}] * 3, variance=lambda v: v.var() / len(v))["d"]),
    )
    print("one draw", state(median_estimates([family])["d"]))
    med = median_estimates(reports)
    print(
        "median",
        state(med["d"]),
        "then T",
        state(transform_estimate(med["d"], T)),
        "callback",
        state(median_derived(reports, lambda m: m["d"], transform=T)),
    )
    for item in [items[names[1]], d, direct, later, med["d"]]:
        print(
            "band",
            item.name,
            band_member(item),
            attempt(lambda: simultaneous_bands([item, neighbor], random_state=987643)),
            "bootstrap diagnostic",
            bootstrap_is_diagnostic(item),
        )
    print("median band", attempt(lambda: median_bands(reports, med, random_state=987643)))


for route in ["rule", "coin", "long"]:
    f = build(route, True, True, 1, 0.1)
    check(f, route, "fit")
    check(loads(dumps(f)), route, "load")
    if route == "long":
        items = _refit_bound(f, f.repeats[0], (0.15, 1.0)).estimates
    else:
        items, _ = f.estimator.retarget(f.data, f.repeats[0].nuisance, estimands=["ey_regime"])
    check(f, route, "retarget", items)
    check(build(route, True, True, 3, 0.1), route, "repeat")
