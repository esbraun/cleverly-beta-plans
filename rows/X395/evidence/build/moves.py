"""Recover the missing switch IDs from the two affected strata and verify all three studies."""

import warnings
from dataclasses import replace
from pathlib import Path
import cleverly
import numpy as np
from scipy.stats import norm
from tests.studies import riesz_point_properties as p
from tests.studies import evalue_limit_coverage as m, evalue_limit_coverage_properties as q
from tests.studies import case_control_known_prevalence_properties as c

assert Path(cleverly.__file__).resolve().is_relative_to(Path("src").resolve())
warnings.simplefilter("ignore")
out = Path(__file__).with_suffix(".txt").open("w", newline="")


def check(e, truth, name, r):
    on = (
        e.supplies_inference
        and e.n_clusters == e.n
        and e.reference_df is None
        and not e.curve_t_reference
        and e.replicate is None
        and e.acceleration is not None
        and 0 < e.std_error < 2 * abs(e.acceleration)
    )
    assert bool(on) == e.reads_skew_t, (name, r, e.name, on, e.interval_scale)
    if not on:
        return False
    before = replace(e, _static_rr=False).ci
    x = e.std_error * e.acceleration * (2 * norm.isf(0.025) ** 2 + 1)
    expected = np.array(before) * np.exp([min(x, 0), max(x, 0)])
    np.testing.assert_allclose(expected, e.ci, rtol=1e-12)
    assert (before[0] <= truth <= before[1]) == (e.ci[0] <= truth <= e.ci[1])
    print(
        name,
        r,
        e.name,
        e.support.label,
        *before,
        *e.ci,
        "lost rejection",
        int(not before[0] <= 1 <= before[1] and e.ci[0] <= 1 <= e.ci[1]),
        file=out,
        flush=True,
    )
    return True


for k in p._payloads(p.STUDY, p.REPLICATES):
    _, label, r, n, _, _, seed = k[0]
    if p._group(label) != "ladder" or (n, r) not in [(500, 555), (500, 1156), (1000, 212)]:
        continue
    for arm in ["D-Qwrong", "D-both"] if r == 1156 else ["D-Qwrong"] if r == 555 else ["D-both"]:
        e = p.tools.fit_arm(p.study.ARMS[arm], p._draw(k), seed).estimates["rr"]
        assert check(e, p.TRUTHS["rr"], arm, r)
for prop in (False, True):
    total = 0
    for r in range(q.PROPERTY_REPLICATES if prop else m.STUDY.replicates):
        frame, truth = (
            q._draw("E3", r) if prop else m._draw(("E3", r, m.STUDY.sizes(m.STUDY.n)["E3"]))
        )
        name = "rr[V=2]"
        total += check(
            m.estimates("E3", frame)[name], truth[name], "property" if prop else "primary", r
        )
        if r % 500 == 0:
            print("E3", prop, r, total, flush=True)
    assert total == (28 if prop else 15)
total = 0
for k in c._payloads(c.STUDY, c.CALIBRATION_REPLICATES):
    _, design, r, n, _, _, seed = k[0]
    if design != "design_i_j1":
        continue
    frame = c._draw(k)
    for arm in ("case_control", "iid_rows", "unweighted"):
        e = c.law.fit(arm, design, frame, seed).estimates["rr"]
        total += check(e, 2.606, arm, r)
    if r % 250 == 0:
        print(design, r, total, flush=True)
assert total == 6
print("53 verified", file=out)
