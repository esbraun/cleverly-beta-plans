"""Regenerate primary and property inputs only. Screen every prefix, even unreported ones.

All observation weights in these laws are positive. No fit or learner runs.
An empty prefix requires a further read of the held cells before it counts.
"""

import importlib as I
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

names = [
    "survival_node_bounds",
    "hazard_multinode",
    "hazard_time_varying_multinode",
    "hazard_mtp",
    "hazard_time_varying",
    "point_survival_hazard",
    "point_survival_curve",
    "point_survival_curve_crossfit",
    "option_ratio_trim_hazard",
]


def stream(name):
    p = I.import_module("tests.studies." + name + "_properties")
    if name == "survival_node_bounds":
        return p._payloads(None), p._draw
    if name.startswith("option"):
        return p.payloads(), p._draw
    if "curve" in name:
        m = getattr(p, "base", p)
        return m.payloads(p.FIT_SETS, None), lambda key: m.draw_key(key, p._seed)
    return p._payloads(p.FIT_SETS, None), p._draw


def check(name, tag, d):
    a = d["A"].values if "A" in d else d["A1"].values
    allrows = np.ones(len(a), bool)
    masks = [a == 0, a == 1]
    if "weighted_t5" in tag:
        from tests.studies.point_survival_properties import weight

        assert np.all(weight(d.W1, d.W2) > 0)
    if name == "hazard_mtp":
        from tests.studies.canonical_hazard_mtp import law_of

        law = law_of(tag)
        active = allrows
        if law.kind == "levels":
            active = a > 0
        elif law.bounds:
            active = a >= law.bounds[0] + law.shift
        masks = [active, allrows]
    if tag == "three_arm":
        masks = (
            [a > 0, allrows]
            if "varying" in name
            else [a == 0, a == d.W1.values, allrows]
        )
    if name.startswith("option"):
        masks.append(allrows)
    if "multinode" in name:
        masks.append(allrows)
        if tag == "base":
            masks.extend([a == (d.W2.values >= 2), allrows.copy()])
        elif "varying" in name:
            masks.append(a == d.W1.values)
    if name == "eliminated_competing_events":
        masks.append(a == 2)
    if "time" in d:
        t = d.time.values
        e = d.event.values
        nodes = range(1, int(t.max()) + 1)
        events = [np.where(t >= k, e * (t == k), np.nan) for k in nodes]
    else:
        events = []
        for k in range(1, 40):
            if f"Y{k}" in d:
                y = d[f"Y{k}"].values
            elif name == "eliminated_competing_events" and f"R{k}" in d:
                y = np.where(d[f"D{k}"].values == 1, np.nan, d[f"R{k}"].values)
            elif f"R{k}" in d:
                y = d[f"R{k}"].values + 2 * d[f"D{k}"].values
            else:
                break
            events.append(y)
    causes = (
        [1, 2]
        if "compet" in tag
        or ("R1" in d and name != "eliminated_competing_events")
        or any(np.any(y == 2) for y in events)
        else [1]
    )
    seen = np.zeros((len(masks), len(causes)), bool)
    flags = set()
    alive = allrows.copy()
    for k, y in enumerate(events, 1):
        y = np.where(alive, y, np.nan)
        alive &= y == 0
        if k > 1 and f"A{k}" in d and "A" not in d:
            b = d[f"A{k}"].values
            masks[0] &= b == 0
            masks[1] &= b == 1
            if tag == "base":
                masks[3] &= b == (d.W2.values >= 2)
                masks[4] &= b == a
            elif "varying" in name:
                masks[3] &= b == (d[f"L{k}"].values == 1)
        for i, m in enumerate(masks):
            r = m & np.isfinite(y)
            if not r.any():
                continue
            for j, c in enumerate(causes):
                seen[i, j] |= (r & (y == c)).any()
                if not seen[i, j]:
                    flags.add("empty")
                if (y[r] == c).all() and seen[i].sum() == 1:
                    flags.add("full")
    return flags


def run(name, phase):
    counts = Counter()
    examples = []
    if phase == "properties":
        keys, draw = stream(name)

        def samples():
            for key in keys:
                tag = str(key[0][-1])
                if tag in ("msm", "isotonic_t2") or key[0][0] == "bound_necessity":
                    continue
                yield tag, key, draw(key)
    else:
        p = I.import_module("tests.studies.canonical_" + name)

        def samples():
            rows = pd.read_csv(Path("tests/canonical") / name / "summary.csv")
            for tag, g in rows.groupby("scenario"):
                assert int(g.replicates.max()) == p.STUDY.replicates
                assert int(g.n.max()) == p.STUDY.scenario_n.get(tag, p.STUDY.n)
                if tag in ("mean_model", "msm"):
                    continue
                for i in range(int(g.replicates.max())):
                    yield tag, i, p.draw_scenario(tag, int(g.n.max()), i)[0]

    for tag, key, d in samples():
        flags = check(name, tag, d)
        counts["samples"] += 1
        counts.update(flags)
        if flags and len(examples) < 4:
            examples.append((tag, key, flags))
    print(name, phase, counts, examples, flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or names:
        for phase in ("primary", "properties"):
            run(name, phase)
