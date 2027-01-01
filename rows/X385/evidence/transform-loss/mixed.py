"""Check the direct and later low-level calls and mixed repeat order on each tree."""

import sys
from pathlib import Path
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "merge-352-reading"))
from matrix import build, diff, tree
from cleverly.inference import Transform, median_estimates
from cleverly.inference.results import smooth_contrast, transform_estimate
from cleverly.interventions.learned import mean_over_splits
from dataclasses import replace

warnings.simplefilter("ignore")
for route in ("rule", "coin", "long"):
    f = build(route, True, True, 1, 0.1)
    names = sorted(
        (k for k, e in f.estimates.items() if e.scale == "level"), key=lambda k: -f[k].psi
    )

    def contrast(**kwargs):
        return smooth_contrast(
            f.estimates, diff, names, gradient=lambda p: [1.0, -1.0], n=f.n, alpha=0.1, **kwargs
        )

    d = contrast()
    t = Transform.log()
    direct = contrast(transform=t)
    later = transform_estimate(d, t)
    print(
        route,
        "smooth",
        direct.inference,
        later.inference,
        "same support",
        direct.support == later.support,
        "labels",
        direct.support.label,
        later.support.label,
    )
    # A diagnostic control for a mixed repeat where only one input has a saved loss.
    plain = replace(
        d, components=None, _level_loss=None, _level_records=(), support=d.support._ordinary
    )
    for rows in [[plain, plain, d], [d, plain, plain]]:
        reports = [{"d": x} for x in rows]
        median = median_estimates(reports)["d"]
        mean = mean_over_splits(reports, variance=lambda x: x.var() / len(x))["d"]
        print(
            route,
            "restored first",
            rows[0]._restored,
            "median",
            median.inference,
            "mean",
            mean.inference,
        )
        if tree == "tmle":
            assert not median.supplies_inference and not mean.supplies_inference
