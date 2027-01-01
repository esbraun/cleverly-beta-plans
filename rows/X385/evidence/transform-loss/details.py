"""Check support and subgroup propagation on both trees, with the original small fits."""

import sys
from pathlib import Path
import warnings
from dataclasses import fields

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "merge-352-reading"))
from matrix import build, diff, tree
from cleverly.inference import Transform
from cleverly.inference.results import transform_estimate, smooth_contrast
from cleverly.inference.influence import interval_reference
from cleverly.interventions.learned import mean_over_splits

warnings.simplefilter("ignore")
T = Transform.log()
for route in ("rule", "coin", "long"):
    f = build(route, True, True, 1, 0.1)
    names = sorted(
        (k for k, e in f.estimates.items() if e.scale == "level"), key=lambda k: -f[k].psi
    )

    def g(p):
        return [1.0, -1.0]

    d = f.contrast(diff, names, gradient=g)
    direct = f.contrast(diff, names, gradient=g, transform=T)
    later = transform_estimate(d, T)
    print(route, "point support", direct.support.label, later.support.label)
    for field in fields(direct.support):
        a, b = (getattr(item.support, field.name) for item in (direct, later))
        if a != b:
            print(field.name, str(a)[:300], str(b)[:300])
    print("moved", interval_reference(d, psi=d.psi + 0.01).std_error, d.std_error)
    print(
        "contrast of contrasts",
        smooth_contrast({"a": d, "b": d}, diff, ["a", "b"], n=f.n).inference,
    )
    print("double log", transform_estimate(later, T).inference)
    print("direct function", f.contrast(lambda p: diff(p) ** 2, names).inference)
    print("squared", smooth_contrast({"d": d}, lambda p: p[0] ** 2, ["d"], n=f.n).inference)
