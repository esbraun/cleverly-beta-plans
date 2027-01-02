from dataclasses import replace

from cleverly.inference import Transform, median_estimates
from cleverly.inference.results import smooth_contrast, transform_estimate
from tests.unit.test_correlated_contrast_interval import _pair

a, b = _pair().components
d = smooth_contrast({"a": a, "b": b}, lambda x: x[0] - x[1], ["a", "b"], n=100)
tilt = replace(d, _contrast=replace(d._contrast, exact=4 * (d.variance + d._added)))
for e in (a, d, tilt):
    m = median_estimates([{"x": e}] * 3)["x"]
    print(
        "median",
        m._split_added,
        m._split_withheld,
        m.variance_source,
        m._withheld_tilt,
        m.ci,
    )
    try:
        t = transform_estimate(m, Transform.log())
        print("late", t.variance_source, t._withheld_tilt, t.ci)
    except ValueError as err:
        print(err)
x = replace(a, psi=0.435)
log = transform_estimate(x, Transform.log())
try:
    print(
        "variance multiple",
        transform_estimate(log, Transform.logit()).variance
        / transform_estimate(x, Transform.logit()).variance,
    )
except ValueError as err:
    print(err)
