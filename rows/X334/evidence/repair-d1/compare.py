"""Run with either checkout first on PYTHONPATH and pass before or after."""

import csv
from dataclasses import replace
import hashlib
import sys
import warnings
from pathlib import Path

import numpy as np
import cleverly

print(cleverly.__file__)
from tests.unit.test_adaptive_iptw_support import _shared_fit
from tests.unit.test_hidden_flag import _ipsi, _two
from cleverly.inference.policy import PolicyCovariance, PolicyVariance
from tests.unit.test_hidden_variance_refits import _point_fit
from cleverly.inference import Transform

warnings.simplefilter("ignore")
rows = []


def save(case, e):
    h = hashlib.sha256()
    for x in (e.psi, e.variance, e.std_error, e.ci, e.influence_curve, e._added, e._hidden):
        h.update(np.asarray(x, dtype="<f8").tobytes())
    if e.bootstrap is not None:
        b = e.bootstrap
        for x in (b.draws, b.std_error, b.ci, b.ci_one_sided_lower, b.ci_one_sided_upper):
            h.update(np.asarray(x, dtype="<f8").tobytes())
    if e.scale == "difference":
        h.update(np.asarray(e.wald_test().pvalue, dtype="<f8").tobytes())
    rows.append((case, e.name, h.hexdigest(), e.support.label))


def report(case, result):
    for i, fit in enumerate([result, *result.repeats]):
        for e in fit.estimates.values():
            save(f"{case}/{i}", e)


e = _two(1.4)
v = e.variance / 2
policy = PolicyVariance(PolicyCovariance(("a",), np.array([[v]])), np.ones(1), e.variance, v)
save("policy", replace(e, variance=v, policy=policy, covariance_rule="policy_weighted"))
for form in ("targeted", "one_step"):
    for count in (1, 3):
        report(f"{form}/{count}", _shared_fit(form, count))
for count in (1, 3):
    _, point = _point_fit(count, 4 if count == 1 else 0)
    report(f"point/{count}", point)
    key = "ate_regime[rare vs always 0]"
    for kept in range(count):
        draws = []
        for index, draw in enumerate(point.repeats):
            e = draw.estimates[key]
            if index >= kept:
                e = replace(e, components=None)
            draws.append(replace(draw, estimates={**draw.estimates, key: e}))
        trial = replace(
            point,
            repeats=tuple(draws),
            estimates=draws[0].estimates if count == 1 else point.estimates,
        )
        save(f"kept/{count}/{kept}", trial.contrast(lambda v: 2 * v[0], [key]))
    for t in (None, Transform("double", lambda x: 2 * x, lambda x: x / 2, lambda x: 2)):
        save(
            f"derived/{count}/{bool(t)}",
            point.contrast(lambda v: 2 * v[0], ["ate_regime[rare vs always 0]"], transform=t),
        )
    save(
        f"rebuilt/{count}",
        point.contrast(lambda v: v[0] - v[1], ["ey_regime[rare]", "ey_regime[always 0]"]),
    )
fit = _ipsi()
report("ipsi", fit)
key = "ate_regimen[odds x2 vs natural course]"
save("double", fit.contrast(lambda v: 2 * v[0], [key]))
save("difference", fit.contrast(lambda v: v[0] - v[1], [p.name for p in fit[key].components]))
path = Path(__file__).with_name(sys.argv[1] + ".csv")
with path.open("w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(("case", "name", "numeric_sha256", "label"))
    writer.writerows(rows)
print(len(rows), "estimates")
if sys.argv[1] == "after":
    before = list(csv.reader(path.with_name("before.csv").read_text().splitlines()))[1:]
    assert [tuple(row[:3]) for row in before] == [row[:3] for row in rows]
    print(
        "All numeric bytes match. Labels changed:",
        sum(a[-1] != b[-1] for a, b in zip(before, rows, strict=True)),
    )
