"""Run from the parent of tmle, row and plans. No study imports."""

from pathlib import Path
from collections import Counter
from statistics import NormalDist
from ast import literal_eval
import json
import numpy as np
import pandas as pd
from scipy.stats import binomtest

here = Path("tmle/tests/canonical/policy_ratio_interval")
src = Path("row/rows/X352/evidence-review/study")


def csv(p):
    return pd.read_csv(p, float_precision="round_trip")


v = csv(here / "verdicts.csv")
pd.testing.assert_frame_equal(v, csv(src / "verdicts.csv"), check_exact=True)
run = json.loads((here / "run.json").read_text())
assert run["commit"] == "9b71f4c2e2977375accf521b364e2e604fada687"
assert (run["stream"], run["cells"], run["replicates"]) == (935201, 27, 4000)
a, b = [list((src / f"run-{s}").rglob("*.csv")) for s in "ab"]
times = (src / "timing.txt").read_text().splitlines()
logs = (src / "run-a/timing.txt").read_text().splitlines()
for f in (src / "run-b/logs").glob("*.log"):
    logs.extend(f.read_text().splitlines())
print(
    len(a),
    len(b),
    len(times),
    Counter(logs) == Counter(times),
    [sum(float(x.split()[j]) for x in times) / 3600 for j in (2, 3)],
)
assert Counter((x.split()[0], x.split()[1]) for x in times) == Counter(
    {(c, "1000"): 4 for c in v.cell}
)
rows = pd.read_parquet(here / "rows.parquet")
keys = ["cell", "read", "index"]
for col in ["cell", "read", "label"]:
    rows[col] = rows[col].astype(str)
assert pd.MultiIndex.from_frame(rows[keys]).is_monotonic_increasing
assert not rows.duplicated(keys).any() and not rows.smoke.any()
assert len(rows) == 200000 and len(v) == 50 and v.cell.nunique() == 27
assert Counter(p.stem for p in a + b) == Counter(
    f"{c}-{i}" for c in v.cell.unique() for i in range(0, 4000, 1000)
)
print(rows.columns.tolist())
blocks = rows.groupby("cell").indices
diff = Counter()
zeros = Counter()
maxerr = Counter()
for p in a + b:
    c, i = p.stem.split("-")
    raw = csv(p).sort_values(["read", "index"]).reset_index(drop=True)
    actual = rows.iloc[blocks[c]]
    actual = actual.loc[actual["index"].between(int(i), int(i) + 999)].reset_index(
        drop=True
    )
    assert set(raw) <= set(actual)
    for k in actual:
        assert len(actual) == len(raw)
        if k not in raw:
            assert actual[k].isna().all(), (p.name, k)
            continue
        x, y = raw[k], actual[k]
        bad = ~(x.eq(y) | (x.isna() & y.isna()))
        if bad.any():
            diff[k] += int(bad.sum())
            zeros[k] += int((x.ne(0) & y.eq(0)).sum())
            if x.dtype.kind in "fiu":
                maxerr[k] = max(maxerr[k], (x - y).abs().max())
                np.testing.assert_allclose(x, y, rtol=1e-12, atol=1e-14)
            else:
                print(p.name, k, x[bad].iloc[0], y[bad].iloc[0])
                raise AssertionError
print("shard differences", dict(diff), float(max(maxerr.values())), dict(zeros))
print(
    "losses",
    rows[rows.lost == 1]
    .drop_duplicates(["cell", "index"])
    .cell.value_counts()
    .to_dict(),
)
print("withheld", rows[rows.withheld == 1].groupby(["cell", "read"]).size().to_dict())
print(
    rows[
        rows.read.eq("ratio") & ~rows.cell.str.startswith("mediation")
    ].label.value_counts()
)
page = Path("tmle/docs/technical-reference/policy-ratio-interval.md").read_text()
table = [
    line.split("|")[1:-1]
    for line in page.splitlines()
    if line.startswith("| " + chr(96))
]
assert len(table) == 44


def ci(k, n):
    return binomtest(int(k), n).proportion_ci(0.99)


old = set(
    "skewed skewed_or hidden_side empty_side two_parts natural part_first early_event shared_event separable_ratio paf_hidden paf_median paf_missing".split()
)
mut = set("shared_rare shared_event part_first two_stochastic".split())
long = set(
    "part_first early_event shared_event regimens empty_shared two_stochastic separable_ratio".split()
)
# Population sums on the recorded inference scale, independently of fitted objects.
from math import exp, log


def risk(h):
    return sum(
        w * 0.98 * r * (1 + 0.98 * (1 - r) + (0.98 * (1 - r)) ** 2)
        for w, r in ((0.9, 0.004), (0.1, h))
    )


def event(p, out, untreated, treated):
    def f(a, b):
        return a + b - a * b

    background = (1 - p) * f(*out)
    return (background + p * f(*untreated)) / (background + p * f(*treated))


ratios = dict(
    skewed=0.1925 / 0.2,
    skewed_or=(0.1925 / 0.8075) / 0.25,
    hidden_side=1,
    empty_side=0.199 / 0.202,
    shared_rare=(0.894 * 0.0072 + 0.106 * 0.0527) / (0.894 * 0.0072 + 0.106 * 0.8737),
    two_parts=0.201 / 0.199,
    natural=(0.7 * 0.0172 + 0.3 * 0.0106)
    / (0.7 * (0.1 * 0.0124 + 0.9 * 0.0172) + 0.3 * (0.1 * 0.0106 + 0.9 * 0.2774)),
    tilt=(0.0045 + 2 * 0.045) / 3 / 0.02475,
    large=0.17 / 0.20,
    two_ways=0.112 / 0.1006,
    part_first=0.079 / 0.024,
    early_event=event(0.1, (0.007, 0.003), (0.4, 0.5), (0.07, 0.08)),
    shared_event=event(0.106, (0.0036, 0.0036), (0.0267, 0.0267), (0.60, 0.68)),
    regimens=0.19 / 0.183,
    empty_shared=(0.004 + 0.016 + 0.78 * 0.08) / (0.004 + 0.016 + 0.78 * 0.03),
    two_stochastic=(0.36 * 0.0009 + 0.24 * 0.0007 + 0.24 * 0.0012 + 0.16 * 0.2371)
    / (0.08 * 0.0009 + 0.02 * 0.0007 + 0.72 * 0.0012 + 0.18 * 0.2371),
    separable_ratio=risk(0.04) / risk(0.10),
)


def truth(c, r):
    if c in ratios:
        return log(ratios[c])
    if c.startswith("mediation"):
        return dict(
            ratio=log(25 / 19), difference=0.003 if c.endswith("rare") else 0.0024
        )[r]
    if c.startswith("incremental"):
        return (
            0
            if r == "direct"
            else (0.0004 if c.endswith("plain") else 0.003 * (6 / 13 - 0.3))
        )
    if c in ("paf_hidden", "paf_median"):
        return 0
    if c == "paf_rare":
        return 0.002 if r == "par" else 0.002 / 0.052
    edge = c == "tilt_few"
    plain = c == "paf_missing_plain"
    g = 0.4 if edge else 0.3 if plain else 0.04
    odds = exp(int(r.split("_")[1]) if "_" in r else 0)

    def arm(a):
        total = 0
        for w, p in enumerate([0.75, 0.25] if edge else [0.5, 0.5]):
            q = (
                (0.22 if a * w else 0.05)
                if edge
                else ((1 + a) * 0.1 if plain else 0.05) * (0.7 + 0.6 * w)
            )
            resp = (0.01 if a * w else 0.9) if edge else 0.9 - 0.2 * (a + w)
            total += p * q * (resp + (1 - resp) * odds / (1 - q + q * odds))
        return total

    gap = g * (arm(1) - arm(0))
    return gap if r.startswith("par") else gap / (arm(0) + gap)


expected = {(c, "ratio") for c in ratios}
for suffix in ("plain", "rare"):
    expected.update(("mediation_" + suffix, r) for r in ("ratio", "difference"))
    expected.update(
        ("incremental_" + suffix, r) for r in ("direct", "indirect", "total")
    )
for c in ("paf_rare", "paf_hidden", "paf_median", "paf_missing", "paf_missing_plain"):
    for stem in ("par", "paf"):
        expected.add((c, stem))
        if "missing" in c:
            expected.update((c, stem + "_" + g) for g in ("-1", "1", "2"))
expected.add(("tilt_few", "par_2"))
assert expected == set(zip(v.cell, v.read)) == set(zip(rows.cell, rows.read))
assert Counter(logs) == Counter(times)
assert rows[rows.lost == 1].drop_duplicates(["cell", "index"]).shape[0] == 153
assert set(rows[rows.cell.isin(ratios)].label) == {"experimental"}
nchecks = 0
for rec in v.to_dict("records"):
    c, r = rec["cell"], rec["read"]
    t = rows.iloc[blocks[c]]
    t = t[t.read == r]
    assert t["index"].tolist() == list(range(4000))
    edge = c == "tilt_few"
    valid = t[(t.lost + t.withheld) == 0]
    d = t[~(t.label.eq("few_responders") & t.lost.eq(0))] if edge else t
    assert t.label.eq("few_responders").equals(t.withheld.eq(1))
    np.testing.assert_allclose(
        t.truth.dropna(), truth(c, r), rtol=0, atol=1e-14, err_msg=c + r
    )
    assert t.loc[(t.lost + t.withheld) > 0, "covered"].fillna(0).eq(0).all()
    assert (valid.covered + valid.below + valid.above).eq(1).all()
    assert (valid.covered == valid.shown_covered).all()
    if c == "tilt_few":
        print("without withholding", t.shown_covered.sum())
    if c.startswith(("incremental", "mediation")):
        print("labels", c, r, t.groupby("label").covered.sum().to_dict(), t.added.max())
    n = len(d)

    def count(key, frame=d):
        return frame.loc[frame.lost == 0, key].sum()

    hits = count("covered")
    assert hits + count("above") + count("below") == len(valid)
    lo, hi = ci(hits, n)
    vals = dict(
        eligible=n,
        lost=t.lost.sum(),
        withheld=t.withheld.mean(),
        coverage=hits / n,
        lower=lo,
        upper=hi,
        length=valid.length.mean(),
        above=ci(count("above"), n).low,
        below=ci(count("below"), n).low,
    )
    assert literal_eval(rec["labels"]) == dict(Counter(t.label))
    if c.startswith(("mediation", "incremental")):
        assert literal_eval(rec["coverage_by_label"]) == {
            l: count("covered", g) / len(g) for l, g in d.groupby("label")
        }
    else:
        assert pd.isna(rec["coverage_by_label"])
    if c in long:
        u = d[d.flag == 0]
        vals.update(
            flagged=d.flag.mean(), unflagged_coverage=count("covered", u) / len(u)
        )
    checks = {}
    if not r.startswith("paf_"):
        checks.update(
            floor=lo >= 0.92, below=vals["below"] <= 0.04, above=vals["above"] <= 0.04
        )
        if c in ("large", "two_ways", "hidden_side"):
            hidden = c == "hidden_side"
            z = (
                valid.length / (valid.none_length if hidden else valid.today_length)
            ).mean()
            vals["length_ratio"] = z
            checks["length"] = (
                1.34 <= z <= 1.51 if hidden else z <= dict(large=1.03, two_ways=1.05)[c]
            )
            if not hidden:
                checks["ceiling"] = hi <= 0.98
        for name, apply in dict(
            today=c in old
            or (c, r) in [("mediation_rare", "ratio"), ("incremental_rare", "direct")],
            mutation=c in mut,
            shown=edge,
        ).items():
            if apply:
                k = name + "_floor"
                vals[k] = ci(count(name + "_covered", t), 4000).low
                checks[k] = vals[k] < 0.92
        pairs = []
        if c == "tilt":
            pairs = [("today", "below", 0.03), ("reverse", "below", 0.01)]
        if c == "paf_rare":
            pairs = [("today", "above", 0.02)]
        if c == "empty_shared":
            pairs = [("mutation", "below", 0.01)]
        if c == "paf_missing" and r in ("paf", "par"):
            pairs = [("mutation", "above", 0.01)]
        if c == "paf_missing" and r == "par_2":
            pairs = [("none", "above", 0.03)]
        for name, side, margin in pairs:
            delta = (d[name + "_" + side] - d[side]).fillna(0).where(d.lost == 0, 0)
            mean = delta.sum() / n
            se = np.sqrt(((delta**2).sum() - n * mean**2) / (n * (n - 1)))
            k = name + "_gain"
            vals[k] = mean - NormalDist().inv_cdf(0.995) * se
            checks[k] = vals[k] > margin
        line = [s.strip() for s in table.pop(0)]
        shown = [
            format(vals[k], ".1%") if k in vals else "not a gate"
            for k in ("coverage", "lower", "today_floor")
        ]
        assert (
            line[0].split(chr(96))[1] == c
            and line[1].lower().replace(", tilt ", "_") == r
        )
        assert line[2:] == shown, (c, r, line, shown)
        assert rec["passed"] == all(checks.values()) and all(checks.values())
    else:
        assert pd.isna(rec["passed"])
    assert literal_eval(rec["checks"].replace("np.True_", "True")) == checks
    nchecks += len(checks)
    for k in v.select_dtypes("number"):
        assert np.isclose(
            rec[k], vals.get(k, np.nan), atol=2e-12, rtol=0, equal_nan=True
        ), (c, r, k)
    print(
        c,
        r,
        int(hits),
        n,
        round(lo, 6),
        round(vals["above"], 6),
        round(vals["below"], 6),
        round((valid.length / valid.today_length).mean(), 5),
        round(valid.truth.mean(), 8),
        {
            k: round(float(val), 6)
            for k, val in vals.items()
            if k.endswith(("_gain", "_floor", "_ratio"))
        },
    )
assert not table
print("passed", v.passed.sum(), "checks", nchecks)
