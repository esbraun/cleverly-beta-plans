"""From the library root, pass the directory of supplied diagnostic CSVs."""

import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

out = Path(__file__).parent
root = Path("tests/canonical/few_cluster_point_estimands")
summary = pd.read_csv(
    root / "properties.csv",
    float_precision="round_trip",
    usecols=(
        "cell role passed truth requested_draws withheld_draws shown_draws all_draw_coverage "
        "shown_coverage all_draw_ci_upper se_ratio_ci_lower se_ratio_ci_upper bias_equivalent "
        "paired_se_ratio paired_se_ratio_ci_upper"
    ).split(),
)
controls = summary.loc[summary.cell.str.endswith("__iid_t_control")]
print(
    "red controls below .80 with upper bound >= .80",
    sum(
        ~controls.passed
        & (controls.paired_se_ratio < 0.8)
        & (controls.paired_se_ratio_ci_upper >= 0.8)
    ),
)
s = summary.loc[
    summary.cell.str.contains("-projection_log_ratio-") & summary.cell.str.endswith("__t_reference")
].copy()
s.index = s.cell.str.removesuffix("__t_reference")
red = s.loc[~s.passed]
cols = "cell present nonfinite np pe1 pe2 pe3 nq qi1 qc1 shown__t_reference hits__t_reference hits__iid_t_control"
m = pd.read_parquet(root / "property-moments.parquet", columns=cols.split(), use_threads=False)
m = m.groupby("cell").sum().loc[red.index]
n = m["np"]
mean = m.pe1 / n
m["shown_skew"] = (m.pe3 / n - 3 * mean * m.pe2 / n + 2 * mean**3) / (m.pe2 / n - mean**2) ** 1.5
m["iid_over_cluster"] = m.qi1 / m.qc1
m["lost"] = red.requested_draws - m.present
m["withheld"] = m.present - n
assert (n == m.shown__t_reference).all() and (n == red.shown_draws).all()
assert (red.withheld_draws == m.withheld).all()
assert np.allclose(m.hits__t_reference / red.requested_draws, red.all_draw_coverage)
assert np.allclose(m.hits__t_reference / n, red.shown_coverage)
print("red positives", len(m), "skew and paired ratio")
print(m[["shown_skew", "iid_over_cluster"]].agg(["min", "max"]))
print("IID smaller", sum(m.qi1 < m.qc1), "paired", m.nq.sum(), "nonfinite", m.nonfinite.sum())
print(
    "registered losses",
    m.lost.sum(),
    "withheld",
    m.withheld.sum(),
    "hits",
    m.hits__t_reference.sum(),
)
print(
    "shown minimum",
    red.shown_coverage.min(),
    "all",
    red.all_draw_coverage.min(),
    red.all_draw_coverage.max(),
)
print(
    "bias pass",
    red.bias_equivalent.sum(),
    "SE contains one",
    sum((red.se_ratio_ci_lower <= 1) & (red.se_ratio_ci_upper >= 1)),
    "max coverage upper",
    red.all_draw_ci_upper.max(),
)
fail = pd.read_csv(root / "property-failures.csv", usecols=["call", "message", "scenarios"])
fail = fail.loc[fail.call.str.endswith("/projection_log_ratio")]
names = fail.scenarios.str.split(";").explode().str.split("/").str[-1]
matches = names[names.isin(red.cell)]
assert (matches.value_counts().reindex(red.cell, fill_value=0).to_numpy() == m.lost).all()
print("failures reaching reds")
print(fail.loc[matches.index.unique(), "message"].value_counts().to_string())

diag = pd.read_csv(
    "tests/diagnostics/x392_withheld_intervals/reading.csv", float_precision="round_trip"
)


def stem(df):
    return (
        df.fit
        + "-projection_log_ratio-"
        + df.estimand
        + "__"
        + df.law
        + "__j"
        + df.clusters.astype(str)
    )


diag.index = stem(diag)
assert diag.index.is_unique and set(diag.index[diag.red]) == set(red.index)
keys = ["fit", "law", "clusters", "replicate", "estimand"]
frames = {}
for v in ("record", "before", "after"):
    raw = pd.read_csv(Path(sys.argv[1]) / (v + ".csv.gz"), float_precision="round_trip")
    est = raw[raw.fit.str.endswith("_estimated")]
    lost = raw[raw.estimand.isna()]
    print(v, len(est), "estimated rows", est.estimand.count(), "estimates")
    print(lost[keys[:-1] + ["status"]].to_string(index=False))
    frame = raw[raw.estimand.notna()].copy()
    assert not frame.duplicated(keys).any()
    frame["cell"] = stem(frame)
    truth = frame.cell.map(s.truth)
    assert truth.notna().all() and np.isfinite(frame.estimate).all()
    frame["shown"] = frame.low.notna()
    assert (frame.shown == frame.high.notna()).all()
    assert (frame.low[frame.shown] <= frame.high[frame.shown]).all()
    frame["hits"] = (frame.low <= truth) & (truth <= frame.high)
    totals = frame.groupby("cell")[["shown", "hits"]].sum().reindex(diag.index)
    for col in totals:
        assert (totals[col] == diag[col + "_" + v]).all()
    frames[v] = frame.set_index(keys).sort_index()
for a, b in combinations(frames, 2):
    shared = frames[a].index.intersection(frames[b].index)
    print(a, b, len(shared), "shared")
    counts = frames[a].loc[shared].cell.value_counts().reindex(diag.index)
    assert (diag["paired_" + a + "_" + b] == counts).all()
for suffix in ("estimated", "known"):
    mask = shared.get_level_values("fit").str.endswith(suffix)
    left, right = [frames[v].loc[shared[mask]] for v in ("before", "after")]
    both = left.shown & right.shown
    print(
        suffix,
        len(left),
        "both shown",
        both.sum(),
        "lost",
        (left.shown & ~right.shown).sum(),
        "gained",
        (right.shown & ~left.shown).sum(),
        "hit change",
        right.hits.sum() - left.hits.sum(),
    )
    for col in ("estimate", "std_error", "status", "low", "high"):
        at = both if col in ("low", "high") else slice(None)
        x, y = left.loc[at, col], right.loc[at, col]
        print(col, "differences", sum(x.ne(y) & ~(x.isna() & y.isna())))
        if suffix == "estimated":
            pd.testing.assert_series_equal(x, y, check_exact=True)
assert frames["record"].index.equals(frames["before"].index) and frames["before"].index.equals(
    frames["after"].index
)
shown = frames["after"].loc[lambda f: f.shown & f.cell.isin(red.index)]
error = shown.estimate - shown.cell.map(s.truth)
centered = error - error.groupby(shown.cell).transform("mean")
m["fresh_shown_skew"] = (centered**3).groupby(shown.cell).mean() / (centered**2).groupby(
    shown.cell
).mean() ** 1.5
print("fresh shown skew", m.fresh_shown_skew.min(), m.fresh_shown_skew.max())
print("red guard losses", diag.loc[diag.red, "withheld_since_record"].sum())
print("all red known/estimated losses", diag.loc[diag.red, "failed_after"].sum())
gone = frames["record"].shown & ~frames["after"].shown
print("new withholding", frames["after"].loc[gone, "status"].value_counts().to_dict())
print(
    "fresh reds",
    diag.red.sum(),
    "max absolute standardized bias",
    diag.loc[diag.red, "standardized_bias"].abs().max(),
)
print(diag[diag.red].filter(like="hits_").sum() / diag.loc[diag.red, "draws"].sum())
m.join(diag.drop(columns="red")).to_csv(out / "reds.csv", lineterminator="\n")
print("wrote", len(m), "red comparisons")
