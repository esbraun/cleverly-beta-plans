"""X164 alarm A1: read the declared gates and the routing by code.

Usage::

    python a1_read.py DIR [--self-test]

Reads every ``DIR/fits-*.csv`` (main law ``n<N>``, dense control ``dense-n<N>``), prints the
horizon-5 cell table, the gates and the routing, and writes ``DIR/summary.csv`` and
``DIR/gates.json``. ``--self-test`` also runs the detection controls on a calibrated synthetic
baseline built from each gated cell's own spread at the declared R: the baseline must pass every
gate, and each control must flip its gate. It exits 1 otherwise.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "probes"))
import _law5  # noqa: E402

COVER_FLOOR = 0.935          # G1 alarm line; G2 and G3 floor
SE_BAND = (0.93, 1.07)       # guide/studies.md calibration band, 99% bootstrap interval
N_SMALL, N_MID, N_LARGE, N_XL = 2000, 8000, 32000, 128000
DECLARED_R = {("law5", 2000): 3000, ("law5", 8000): 3000, ("law5", 32000): 4000,
              ("dense", 2000): 3000, ("law5", 128000): 2000}   # 128,000 only if routed there
UNFLAGGED_MIN = 500          # W reads a cell's unflagged fits only when there are this many
TREND_SHRINK, TREND_PLATEAU = 1.5, 1.15   # deficit ratio between successive 4x rungs
FAIL_LIMIT = 0.01            # failed replicates above 1% make that law and n inconclusive
BOOT = 2000
BOOT_SEED = 314159
Z = 1.959963984540054


def se_ratio_interval(psi, se, rng):
    psi = np.asarray(psi); se = np.asarray(se); r = len(psi)
    idx = rng.integers(0, r, size=(BOOT, r))
    ratios = se[idx].mean(axis=1) / psi[idx].std(axis=1, ddof=1)
    return tuple(np.quantile(ratios, [0.005, 0.995]))


def load(directory):
    d = pd.concat([pd.read_csv(p) for p in sorted(Path(directory).glob("fits-*.csv"))],
                  ignore_index=True)
    return prepare(d)


def prepare(d):
    d = d.copy()
    if "failed" not in d:
        d["failed"] = ""
    d["failed"] = d.failed.astype(object).fillna("").astype(str)
    d["law"] = d["law"].fillna("law5") if "law" in d else "law5"
    ok = d.failed.str.len() == 0
    if "sparse_fired" not in d:   # the pilot predates the column: a named row means it fired
        fired = d[ok].groupby(["law", "n", "seed", "arm", "est"]).warned.transform("any")
        d["sparse_fired"] = False
        d.loc[ok, "sparse_fired"] = fired
    # A fit flags an estimand when its SparseInfluenceWarning fired and the estimand is over the
    # threshold. The message names only its first five rows, so the text is not the flag.
    d["flagged"] = d.sparse_fired.astype(bool) & d.over_threshold.astype(bool)
    return d


def summarise(d, truth):
    d = d[d.failed.str.len() == 0].copy()
    d["truth"] = d.estimand.map(truth)
    d["cover"] = (d.lo <= d.truth) & (d.truth <= d.hi)
    rng = np.random.default_rng(BOOT_SEED)
    rows = []
    keys = ["law", "n", "arm", "est", "estimand", "horizon"]
    for key, g in d.groupby(keys, sort=True):
        lo, hi = se_ratio_interval(g.psi, g.se, rng) if key[5] == 5 else (np.nan, np.nan)
        cov = g.cover.mean()
        un = g[~g.flagged]
        rows.append(dict(zip(keys, key), R=len(g), coverage=cov,
                         mcse=np.sqrt(cov * (1 - cov) / len(g)),
                         bias=(g.psi - g.truth).mean(), sd=g.psi.std(ddof=1), mean_se=g.se.mean(),
                         se_ratio=g.se.mean() / g.psi.std(ddof=1), se_ratio_lo=lo, se_ratio_hi=hi,
                         flagged=g.flagged.mean(), n_unflagged=len(un),
                         cover_flagged=g.cover[g.flagged].mean() if g.flagged.any() else np.nan,
                         cover_unflagged=un.cover.mean() if len(un) else np.nan,
                         named_in_text=g.warned.mean(),
                         median_rel_sd=g.variance_rel_sd.median(),
                         mean_edgeworth=g.edgeworth_loss.mean()))
    return pd.DataFrame(rows)


def _cells(s, law, n, arm="insample"):
    return s[(s.law == law) & (s.n == n) & (s.arm == arm) & (s.horizon == 5)]


def _band(c):
    """'inside', 'low' (lower end under the band) or 'high' (upper end over it) per cell."""
    return np.where(c.se_ratio_lo < SE_BAND[0], "low",
                    np.where(c.se_ratio_hi > SE_BAND[1], "high", "inside"))


def _nominal(c, k):
    return bool(len(c) == k and (c.coverage >= COVER_FLOOR).all() and (_band(c) == "inside").all())


def gates(s, failed_frac):
    out = {}
    small, mid, large = (_cells(s, "law5", n) for n in (N_SMALL, N_MID, N_LARGE))
    dense = _cells(s, "dense", N_SMALL)
    out["G1_alarm_confirmed"] = bool(len(small) == 6 and (small.coverage <= COVER_FLOOR).any())
    out["G2_nominal_at_large_n"] = _nominal(large, 6)
    out["G2_coverage_part"] = bool(len(large) == 6 and (large.coverage >= COVER_FLOOR).all())
    out["G2_band"] = dict(zip(large.est + " " + large.estimand, _band(large))) if len(large) else {}
    out["G2_any_interval_wholly_below_1"] = bool((large.se_ratio_hi < 1).any())
    out["G3_dense_control_nominal"] = _nominal(dense, 2) if len(dense) else None
    # Trend: each in-sample h5 cell's deficit, max(1 - SE ratio, |bias| / sd), so a cell short
    # through bias is read as well as one short through its SE; ratio between successive 4x rungs.
    def deficit(c):
        return max(1 - c.se_ratio, abs(c.bias) / c.sd)
    trend = {}
    xl = _cells(s, "law5", N_XL)
    for c in large.itertuples():
        key = c.est + " " + c.estimand
        m = mid[(mid.est == c.est) & (mid.estimand == c.estimand)]
        d32 = deficit(c)
        entry = {"deficit_32k": round(d32, 4)}
        if len(m):
            entry["deficit_8k"] = round(deficit(next(m.itertuples())), 4)
            entry["ratio_8k_32k"] = round(entry["deficit_8k"] / d32, 3) if d32 > 0 else None
        x = xl[(xl.est == c.est) & (xl.estimand == c.estimand)]
        if len(x):
            dx = deficit(next(x.itertuples()))
            entry["deficit_128k"] = round(dx, 4)
            entry["ratio_32k_128k"] = round(d32 / dx, 3) if dx > 0 else float("inf")
        trend[key] = entry
    out["trend"] = trend
    # Cells that fail G2 (coverage or the low side of the band) drive the trend reading.
    failing = [k for k, c in zip(large.est + " " + large.estimand, large.itertuples())
               if c.coverage < COVER_FLOOR or _band(large.loc[[c.Index]])[0] == "low"]
    out["G2_failing_cells"] = failing

    def read(key):
        e = trend.get(key, {})
        if e.get("deficit_32k", 1) <= 0:
            return "gone"
        r = e.get("ratio_32k_128k", e.get("ratio_8k_32k"))
        if r is None:
            return "missing"
        return "shrinking" if r >= TREND_SHRINK else "plateau" if r <= TREND_PLATEAU else "unclear"
    reads = [read(k) for k in failing]
    out["trend_reads"] = dict(zip(failing, reads))
    out["trend_reading"] = next((t for t in ("missing", "plateau", "unclear", "shrinking")
                                 if t in reads), None)
    out["trend_has_128k"] = bool(len(xl))
    # W: coverage of fits whose warning did not flag the estimand, at every main-law rung.
    w = {}
    for n in (N_SMALL, N_MID, N_LARGE, N_XL):
        for c in _cells(s, "law5", n).itertuples():
            if c.n_unflagged >= UNFLAGGED_MIN:
                w[f"n={n} {c.est} {c.estimand}"] = round(c.cover_unflagged, 4)
    out["W_unflagged_coverage"] = w
    out["W_unflagged_short"] = sorted(k for k, v in w.items() if v <= COVER_FLOOR)
    out["W_flag_rate_on_short_2k_cells"] = {
        r.est + " " + r.estimand: round(r.flagged, 4)
        for r in small[small.coverage <= COVER_FLOOR].itertuples()}
    out["C_crossfit_min_coverage"] = {
        str(n): float(c.coverage.min()) for n in (N_SMALL, N_LARGE)
        if len(c := _cells(s, "law5", n, "crossfit"))}
    out["inconclusive"] = {str(k): v for k, v in failed_frac.items() if v > FAIL_LIMIT}
    out["routing"] = route(out)
    return out


def route(g):
    if g["inconclusive"]:
        return "inconclusive: refusals above 1% at " + ", ".join(g["inconclusive"])
    if not g["G1_alarm_confirmed"]:
        return "close A1: the alarm was a 200-draw chance reading; no finding"
    unwarned = g["W_unflagged_short"]
    if g["G2_nominal_at_large_n"] or (
            g["G2_coverage_part"] and not g["G2_failing_cells"]):
        tail = ("" if g["G2_nominal_at_large_n"] else
                " (SE band high only: conservative reading at 32k, noted)")
        if unwarned:
            return "F5: fits under-cover without their warning at " + "; ".join(unwarned) + tail
        return "close A1: finite-sample sparsity, flagged by the warning where short" + tail
    if g["G3_dense_control_nominal"] is False:
        return ("F5 major: the dense control fails too, so the horizon-5 reduction or its "
                "variance is wrong without sparsity")
    if g["G3_dense_control_nominal"] is None:
        return "inconclusive: dense control missing"
    t = g["trend_reading"]
    if t == "plateau":
        return ("F5 major: the deficit plateaus with n while the dense control passes, so a "
                "defect scales with weight variance")
    if t == "missing":
        return "inconclusive: the n = 8,000 trend rung is missing"
    if t == "unclear" and not g["trend_has_128k"]:
        return "run the conditional n = 128,000 rung, then read again"
    if t == "unclear":
        return ("F5: the deficit neither plateaus nor shrinks by n = 128,000 while the dense "
                "control passes (severity at the findings review)")
    # Shrinking (or gone) with a passing dense control: slow, sparsity-driven calibration.
    if unwarned:
        return ("F5: slow sparsity-driven calibration, and fits under-cover without their "
                "warning at " + "; ".join(unwarned) + " (severity at the findings review)")
    return "close A1: slow sparsity-driven calibration; the warning flags the short fits"


def failed_fraction(d):
    f = d.failed.str.len() > 0
    reps = d.groupby(["law", "n"]).seed.nunique()
    bad = d[f].groupby(["law", "n"]).seed.nunique().reindex(reps.index, fill_value=0)
    return {f"{k[0]} n={k[1]}": v for k, v in (bad / reps).items()}


def calibrated_baseline(s, truth, rng):
    """Synthetic fits for every gated h5 cell: unbiased normal psi with the cell's own sd, an SE
    equal to that sd, Wald intervals, nothing flagged, at the declared R."""
    rows = []
    for c in s[(s.horizon == 5)].itertuples():
        r = DECLARED_R.get((c.law, c.n))
        if r is None:
            continue
        psi = truth[c.estimand] + c.sd * rng.standard_normal(r)
        rows.append(pd.DataFrame(dict(
            law=c.law, n=c.n, seed=np.arange(r), arm=c.arm, est=c.est, estimand=c.estimand,
            horizon=5, psi=psi, se=c.sd, lo=psi - Z * c.sd, hi=psi + Z * c.sd, warned=False,
            sparse_fired=False, over_threshold=False, variance_rel_sd=0.0, edgeworth_loss=0.0,
            kish=np.nan, failed="")))
    return prepare(pd.concat(rows, ignore_index=True))


def shrink(d, sel, k):
    d = d.copy()
    d.loc[sel, "lo"] = d.psi[sel] - k * (d.psi[sel] - d.lo[sel])
    d.loc[sel, "hi"] = d.psi[sel] + k * (d.hi[sel] - d.psi[sel])
    d.loc[sel, "se"] = k * d.se[sel]
    return d


def self_test(s, truth):
    rng = np.random.default_rng(271828)
    base = calibrated_baseline(s, truth, rng)
    g0 = gates(summarise(base, truth), {})
    has_dense = (base.law == "dense").any()
    checks = {"baseline: G1 quiet": not g0["G1_alarm_confirmed"],
              "baseline: G2 passes": g0["G2_nominal_at_large_n"]}
    if has_dense:
        checks["baseline: G3 passes"] = g0["G3_dense_control_nominal"] is True
    ins = base.arm == "insample"
    g1 = gates(summarise(shrink(base, ins & (base.law == "law5") & (base.n == N_LARGE), 0.85),
                         truth), {})
    checks["shrink 0.85 at 32k flips G2"] = not g1["G2_nominal_at_large_n"]
    if has_dense:
        g3 = gates(summarise(shrink(base, ins & (base.law == "dense"), 0.85), truth), {})
        checks["shrink 0.85 on the dense control flips G3"] = g3["G3_dense_control_nominal"] is False
    t2 = dict(truth)
    sm = s[(s.law == "law5") & (s.n == N_SMALL) & (s.horizon == 5) & (s.arm == "insample")
           & (s.est == "SDR")]
    for r in sm.itertuples():
        t2[r.estimand] = truth[r.estimand] + r.sd
    g2 = gates(summarise(base, t2), {})
    checks["truth shift of 1 SE at 2k fires G1"] = g2["G1_alarm_confirmed"]
    gs = gates(summarise(shrink(base, ins & (base.law == "law5") & (base.n == N_LARGE), 0.95),
                         truth), {})
    # Routing table: each declared branch from a hand-built gate reading.
    base_g = {"inconclusive": {}, "G1_alarm_confirmed": True, "W_unflagged_short": [],
              "G2_nominal_at_large_n": False, "G2_coverage_part": False,
              "G2_failing_cells": ["x"], "G3_dense_control_nominal": True,
              "trend_reading": "shrinking", "trend_has_128k": False}
    cases = [({"inconclusive": {"law5 n=2000": 0.02}}, "inconclusive"),
             ({"G1_alarm_confirmed": False}, "close A1: the alarm"),
             ({"G2_nominal_at_large_n": True}, "close A1: finite-sample"),
             ({"G2_nominal_at_large_n": True, "W_unflagged_short": ["k"]}, "F5: fits"),
             ({"G2_coverage_part": True, "G2_failing_cells": []}, "close A1: finite-sample"),
             ({"G3_dense_control_nominal": False}, "F5 major: the dense"),
             ({"G3_dense_control_nominal": None}, "inconclusive: dense"),
             ({"trend_reading": "missing"}, "inconclusive: the n = 8,000"),
             ({"trend_reading": "plateau"}, "F5 major: the deficit plateaus"),
             ({"trend_reading": "unclear"}, "run the conditional"),
             ({"trend_reading": "unclear", "trend_has_128k": True}, "F5: the deficit neither"),
             ({}, "close A1: slow"),
             ({"W_unflagged_short": ["k"]}, "F5: slow")]
    for over, want in cases:
        got = route({**base_g, **over})
        checks[f"route {over or 'shrinking'} -> {want!r}"] = got.startswith(want)
    for k, v in checks.items():
        print(f"self-test {'PASS' if v else 'FAIL'}: {k}")
    print(f"self-test reading (not gated): shrink 0.95 at 32k flips G2: "
          f"{not gs['G2_nominal_at_large_n']}")
    return all(checks.values())


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    directory = argv[0]
    truth = _law5.truth()
    d = load(directory)
    s = summarise(d, truth)
    g = gates(s, failed_fraction(d))
    pd.set_option("display.width", 250)
    cols = ["law", "n", "arm", "est", "estimand", "R", "coverage", "mcse", "bias", "se_ratio",
            "se_ratio_lo", "se_ratio_hi", "flagged", "n_unflagged", "cover_unflagged",
            "named_in_text", "median_rel_sd"]
    print(s[s.horizon == 5][cols].round(4).to_string(index=False))
    print(json.dumps(g, indent=1))
    s.to_csv(Path(directory) / "summary.csv", index=False, float_format="%.10g")
    (Path(directory) / "gates.json").write_text(json.dumps(g, indent=1))
    if "--self-test" in argv and not self_test(s, truth):
        sys.exit(1)


if __name__ == "__main__":
    main()
