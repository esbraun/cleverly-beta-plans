"""Regression for a returned difference, run on each checkout separately."""

import inspect
import math
import sys
from dataclasses import replace

from cleverly.inference import Transform
from cleverly.inference.results import transform_estimate
from matrix import build, diff, dumps, loads, tree

if "--fix" in sys.argv:
    assert tree == "tmle"
    src = inspect.getsource(transform_estimate)
    old = "inference=estimate.inference,"
    assert src.count(old) == 1
    scope = transform_estimate.__globals__.copy()
    exec(  # noqa: S102 - mutate only this inspected function in memory
        src.replace(
            old,
            "inference=estimate._level_loss if estimate._level_loss is not None and estimate.supplies_inference else estimate.inference,",
        ),
        scope,
    )
    transform_estimate = scope["transform_estimate"]

failures = []
for route in ("rule", "coin", "long"):
    for hit in (False, True):
        f = loads(dumps(build(route, hit=hit, sparse=True, alpha=0.10)))
        names = sorted(
            (k for k, e in f.estimates.items() if e.scale == "level"),
            key=lambda k: f[k].psi,
            reverse=True,
        )
        d = f.contrast(diff, names, gradient=lambda p: [1.0, -1.0])
        direct = f.contrast(
            diff, names, gradient=lambda p: [1.0, -1.0], transform=Transform.log()
        )
        later = transform_estimate(d, Transform.log())
        print(
            tree,
            route,
            "hit",
            hit,
            "returned",
            getattr(d, "_restored", False),
            "H",
            d._added,
            "direct",
            direct.inference,
            "later",
            later.inference,
            "later H",
            later._added,
            "later CI",
            later.ci if later.supplies_inference else "withheld",
        )
        if tree == "tmle" and hit:
            stronger = replace(d, inference="separated_score_plugin")
            assert (
                transform_estimate(stronger, Transform.log()).inference
                == stronger.inference
            )
        if later.inference != direct.inference:
            failures.append(route)
        if tree == "tmle" and not hit:
            assert direct._added > 0 and math.isclose(
                later._added, direct._added, rel_tol=1e-12
            )
assert not failures, f"later transform bypassed refusal for {failures}"
print("transform statuses agree")
