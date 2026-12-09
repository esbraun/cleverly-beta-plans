"""X164 alarm A1: read the declared gates and the routing by code.

Usage::

    python a1_read.py DIR [--self-test]

Reads every ``DIR/fits-*.csv`` (or ``.csv.gz``) (main law ``n<N>``, dense controls ``dense-n<N>`` and
``dense-never-n<N>``), checks every declared rung is complete, prints the horizon-5 cell table, the
gates and the routing, and writes ``DIR/summary.csv`` and ``DIR/gates.json``. ``--self-test`` also
runs the detection controls on a calibrated synthetic baseline built from each gated cell's own
spread at the declared R: the baseline must be complete and pass every gate, each control must
flip its gate, and the routing must return the declared outcome for every case. It exits 1
otherwise.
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
# (law, n): (replicates R, first seed of its stream). Seeds run start .. start + R - 1.
DECLARED = {("law5", 2000): (3000, 200_000), ("law5", 8000): (3000, 210_000),
            ("law5", 32000): (4000, 220_000), ("dense", 2000): (6000, 240_000),
            ("dense-never", 2000): (6000, 250_000), ("law5", 128000): (2000, 230_000),
            ("dense", 8000): (6000, 260_000), ("dense-never", 8000): (6000, 270_000)}
# Run only when the routing sends A1 there: 128,000 for an unclear main trend, the dense n = 8,000
# rungs for a red dense control.
OPTIONAL = {("law5", 128000), ("dense", 8000), ("dense-never", 8000)}
DENSE = {"dense": "ey_regimen[always @ t=5]", "dense-never": "ey_regimen[never @ t=5]"}
MAIN_ESTIMANDS = ("ey_regimen[always @ t=5]", "ey_regimen[never @ t=5]",
                  "ate_regimen[always vs never @ t=5]")
ESTS, ARMS = ("SDR", "LTMLE"), ("insample", "crossfit")
UNFLAGGED_MIN = 500          # W reads a cell's unflagged fits only when there are this many
TREND_SHRINK, TREND_PLATEAU = 1.5, 1.15   # deficit ratio between successive 4x rungs
FAIL_LIMIT = 0.01            # failed replicates above 1% make that law and n inconclusive
BOOT, TREND_BOOT = 2000, 1000
BOOT_SEED, TREND_SEED = 314159, 161803
Z = 1.959963984540054


def se_ratio_interval(psi, se, rng):
    psi = np.asarray(psi); se = np.asarray(se); r = len(psi)
    idx = rng.integers(0, r, size=(BOOT, r))
    ratios = se[idx].mean(axis=1) / psi[idx].std(axis=1, ddof=1)
    return tuple(np.quantile(ratios, [0.005, 0.995]))


def deficit(psi, se, truth):
    """A cell's calibration deficit: its SE shortfall or its bias, in units of its sd."""
    psi = np.asarray(psi); se = np.asarray(se)
    sd = psi.std(ddof=1)
    return max(1 - se.mean() / sd, abs(psi.mean() - truth) / sd)


def deficit_boot(psi, se, truth, rng):
    psi = np.asarray(psi); se = np.asarray(se); r = len(psi)
    idx = rng.integers(0, r, size=(TREND_BOOT, r))
    p, s = psi[idx], se[idx]
    sd = p.std(axis=1, ddof=1)
    return np.maximum(1 - s.mean(axis=1) / sd, np.abs(p.mean(axis=1) - truth) / sd)


class _Boots(dict):
    """Bootstrap deficits per cell, kept in ``DataFrame.attrs``; compared by identity so pandas
    can propagate attrs through concat without comparing arrays."""
    __hash__ = object.__hash__

    def __eq__(self, other):
        return self is other


def load(directory):
    files = sorted(Path(directory).glob("fits-*.csv"))
    files += sorted(Path(directory).glob("fits-*.csv.gz"))
    d = pd.concat([pd.read_csv(p) for p in files], ignore_index=True)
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


def completeness(d):
    """Problems per declared rung: missing, seeds outside the stream, short, duplicated, or
    missing horizon-5 cells. The optional rung is checked only when present."""
    out = {}
    for (law, n), (r, start) in DECLARED.items():
        name = f"{law} n={n}"
        g = d[(d.law == law) & (d.n == n)]
        if not len(g):
            if (law, n) not in OPTIONAL:
                out[name] = "missing"
            continue
        seeds = g.seed.unique()
        if ((seeds < start) | (seeds >= start + r)).any():
            out[name] = "seeds outside the declared stream"
        elif len(seeds) != r:
            out[name] = f"{len(seeds)} of {r} replicates"
        else:
            ok = g[g.failed.str.len() == 0]
            if ok.duplicated(["seed", "arm", "est", "estimand", "horizon"]).any():
                out[name] = "duplicated fits"
            else:
                want = {(a, e, m) for a in ARMS for e in ESTS
                        for m in ((DENSE[law],) if law in DENSE else MAIN_ESTIMANDS)}
                counts = ok[ok.horizon == 5].groupby(["arm", "est", "estimand"]).size()
                n_ok = ok.seed.nunique()   # a refused replicate keeps no fits (driver)
                if not want <= set(counts.index):
                    out[name] = "horizon-5 cells missing"
                elif (counts.loc[sorted(want)] != n_ok).any():
                    out[name] = "a horizon-5 cell short of the rung's replicates"
    return out


def summarise(d, truth):
    d = d[d.failed.str.len() == 0].copy()
    d["truth"] = d.estimand.map(truth)
    d["cover"] = (d.lo <= d.truth) & (d.truth <= d.hi)
    rng = np.random.default_rng(BOOT_SEED)
    trng = np.random.default_rng(TREND_SEED)
    rows, boots = [], _Boots()
    keys = ["law", "n", "arm", "est", "estimand", "horizon"]
    for key, g in d.groupby(keys, sort=True):
        h5 = key[5] == 5
        lo, hi = se_ratio_interval(g.psi, g.se, rng) if h5 else (np.nan, np.nan)
        t = truth[key[4]]
        if h5 and key[2] == "insample":
            boots[(key[0], key[1], key[3], key[4])] = deficit_boot(g.psi, g.se, t, trng)
        cov = g.cover.mean()
        un = g[~g.flagged]
        rows.append(dict(zip(keys, key), R=len(g), coverage=cov,
                         mcse=np.sqrt(cov * (1 - cov) / len(g)),
                         bias=(g.psi - g.truth).mean(), sd=g.psi.std(ddof=1), mean_se=g.se.mean(),
                         se_ratio=g.se.mean() / g.psi.std(ddof=1), se_ratio_lo=lo, se_ratio_hi=hi,
                         deficit=deficit(g.psi, g.se, t),
                         flagged=g.flagged.mean(), n_unflagged=len(un),
                         cover_flagged=g.cover[g.flagged].mean() if g.flagged.any() else np.nan,
                         cover_unflagged=un.cover.mean() if len(un) else np.nan,
                         named_in_text=g.warned.mean(),
                         median_rel_sd=g.variance_rel_sd.median(),
                         mean_edgeworth=g.edgeworth_loss.mean()))
    s = pd.DataFrame(rows)
    s.attrs["deficit_boot"] = boots
    return s


def _cells(s, law, n, arm="insample"):
    return s[(s.law == law) & (s.n == n) & (s.arm == arm) & (s.horizon == 5)]


def _band(c):
    """'inside', 'low' (lower end under the band) or 'high' (upper end over it) per cell."""
    return np.where(c.se_ratio_lo < SE_BAND[0], "low",
                    np.where(c.se_ratio_hi > SE_BAND[1], "high", "inside"))


def _nominal(c, k):
    return bool(len(c) == k and (c.coverage >= COVER_FLOOR).all() and (_band(c) == "inside").all())


def _dense_cells(s, n=N_SMALL, arm="insample"):
    parts = [c[c.estimand == m] for law, m in DENSE.items() if len(c := _cells(s, law, n, arm))]
    return pd.concat(parts) if parts else s.iloc[:0]


def _g3_red(dense):
    """Dense cells that are red: nominal coverage, but the SE-ratio interval lies wholly below 1
    or reaches below the band."""
    return dense[(dense.se_ratio_hi < 1) | (dense.se_ratio_lo < SE_BAND[0])]


def _g3(dense):
    """Dense controls: fail when a cell under-covers or its SE-ratio interval lies wholly below
    the band (0.93); red when a cell with nominal coverage has an interval wholly below 1 or
    reaching below the band (diagnosed by the declared dense n = 8,000 rung); a high band is
    noted, not a failure."""
    if len(dense) != 2 * len(ESTS):
        return None
    if (dense.coverage < COVER_FLOOR).any() or (dense.se_ratio_hi < SE_BAND[0]).any():
        return "fail"
    if len(_g3_red(dense)):
        return "red"
    return "pass"


def _trend_read(boots, key, lo_n, hi_n, law="law5"):
    """Ratio of a cell's deficit at lo_n to hi_n, with a 95% bootstrap interval."""
    est, estimand = key
    b_lo, b_hi = boots.get((law, lo_n, est, estimand)), boots.get((law, hi_n, est, estimand))
    if b_lo is None or b_hi is None:
        return None, "missing"
    if np.median(b_hi) <= 0:
        return None, "gone"
    perm = np.random.default_rng(TREND_SEED).permutation(len(b_lo))
    with np.errstate(divide="ignore"):
        ratio = b_lo[perm] / b_hi
    med, lo, hi = (float(x) for x in np.quantile(ratio, [0.5, 0.025, 0.975]))
    entry = {"ratio": round(med, 3), "lo": round(lo, 3), "hi": round(hi, 3)}
    if med <= TREND_PLATEAU and hi < TREND_SHRINK:
        return entry, "plateau"
    if med >= TREND_SHRINK and lo > TREND_PLATEAU:
        return entry, "shrinking"
    return entry, "unclear"


def gates(s, failed_frac, problems=None):
    out = {"incomplete": dict(problems or {})}
    boots = s.attrs.get("deficit_boot", {})
    small, large = _cells(s, "law5", N_SMALL), _cells(s, "law5", N_LARGE)
    out["G1_alarm_confirmed"] = bool(len(small) == 6 and (small.coverage <= COVER_FLOOR).any())
    out["G2_nominal_at_large_n"] = _nominal(large, 6)
    out["G2_coverage_part"] = bool(len(large) == 6 and (large.coverage >= COVER_FLOOR).all())
    out["G2_band"] = dict(zip(large.est + " " + large.estimand, _band(large))) if len(large) else {}
    out["G2_any_interval_wholly_below_1"] = bool((large.se_ratio_hi < 1).any())
    dense = _dense_cells(s)
    out["G3_dense_control"] = _g3(dense)
    xf = _dense_cells(s, arm="crossfit")
    out["G3_cells"] = {f"{r.law} {r.est}": {
        "coverage": round(r.coverage, 4), "bias_over_sd": round(r.bias / r.sd, 4),
        "se_ratio": [round(r.se_ratio_lo, 4), round(r.se_ratio_hi, 4)],
        "crossfit_se_ratio": next((round(x.se_ratio, 4) for x in xf.itertuples()
                                   if x.law == r.law and x.est == r.est), None)}
        for r in dense.itertuples()}
    # A red dense control is diagnosed by its declared n = 8,000 rung: the deficit ratio from
    # 2,000 to 8,000 of each red cell, read by the trend rule.
    dreads, dtrend = [], {}
    has_d8 = {law: bool(len(_cells(s, law, N_MID))) for law in DENSE}
    if out["G3_dense_control"] == "red":
        for r in _g3_red(dense).itertuples():
            if has_d8[r.law]:
                e, rd = _trend_read(boots, (r.est, r.estimand), N_SMALL, N_MID, law=r.law)
            else:
                e, rd = None, "not run"
            dtrend[f"{r.law} {r.est}"] = {"2k_8k": e, "read": rd}
            dreads.append(rd)
    out["G3_dense_trend"] = dtrend
    out["G3_dense_trend_reading"] = next(
        (t for t in ("not run", "missing", "plateau", "unclear", "shrinking", "gone")
         if t in dreads), None)
    # Cells that fail G2 (coverage or the low side of the band: "hard") or whose SE-ratio
    # interval lies wholly below 1 inside the band (a defect suspect: "soft") drive the trend.
    bands = _band(large)
    hard = [(c.est, c.estimand) for c, b in zip(large.itertuples(), bands)
            if c.coverage < COVER_FLOOR or b == "low"]
    soft = [(c.est, c.estimand) for c in large.itertuples()
            if c.se_ratio_hi < 1 and (c.est, c.estimand) not in hard]
    failing = hard + soft
    out["G2_failing_cells"] = [" ".join(k) for k in hard]
    out["G2_suspect_cells"] = [" ".join(k) for k in soft]
    has_xl = bool(len(_cells(s, "law5", N_XL)))
    trend, reads = {}, []
    for key in failing:
        entry = {"deficits": {str(n): round(float(c.deficit.iloc[0]), 4)
                              for n in (N_MID, N_LARGE, N_XL)
                              if len(c := _cells(s, "law5", n)[
                                  (_cells(s, "law5", n).est == key[0])
                                  & (_cells(s, "law5", n).estimand == key[1])])}}
        entry["8k_32k"], r_mid = _trend_read(boots, key, N_MID, N_LARGE)
        if has_xl:
            entry["32k_128k"], r = _trend_read(boots, key, N_LARGE, N_XL)
        else:
            r = r_mid
        entry["read"] = r
        trend[" ".join(key)] = entry
        reads.append(r)
    out["trend"] = trend
    out["trend_reading"] = next((t for t in ("missing", "plateau", "unclear", "shrinking", "gone")
                                 if t in reads), None)
    out["trend_plateau_hard"] = any(trend[" ".join(k)]["read"] == "plateau" for k in hard)
    out["trend_has_128k"] = has_xl
    # W: coverage of fits whose warning did not flag the estimand, at every main-law rung.
    w = {}
    for n in (N_SMALL, N_MID, N_LARGE, N_XL):
        for c in _cells(s, "law5", n).itertuples():
            if c.n_unflagged >= UNFLAGGED_MIN:
                w[f"n={n} {c.est} {c.estimand}"] = round(c.cover_unflagged, 4)
    out["W_unflagged_coverage"] = w
    # Short: <= 0.935 at n = 2,000 and 8,000 (G1's alarm line), < 0.935 from 32,000 (G2's floor).
    out["W_unflagged_short"] = sorted(
        k for k, v in w.items()
        if (v < COVER_FLOOR if int(k.split()[0][2:]) >= N_LARGE else v <= COVER_FLOOR))
    out["W_flag_rate_on_short_2k_cells"] = {
        r.est + " " + r.estimand: round(r.flagged, 4)
        for r in small[small.coverage <= COVER_FLOOR].itertuples()}
    out["C_crossfit_min_coverage"] = {
        f"{law} n={n}": float(c.coverage.min())
        for law, n in (("law5", N_SMALL), ("law5", N_LARGE), ("dense", N_SMALL),
                       ("dense-never", N_SMALL))
        if len(c := _cells(s, law, n, "crossfit"))}
    out["inconclusive"] = {str(k): v for k, v in failed_frac.items() if v > FAIL_LIMIT}
    out["routing"] = route(out)
    return out


def route(g):
    if g["inconclusive"]:
        return "inconclusive: refusals above 1% at " + ", ".join(g["inconclusive"])
    if g["incomplete"]:
        return "inconclusive: rung missing or short: " + "; ".join(
            f"{k} ({v})" for k, v in g["incomplete"].items())
    g3 = g["G3_dense_control"]
    if g3 == "fail":
        return ("F5 major: a dense control fails, so the horizon-5 reduction or its variance is "
                "wrong without sparsity")
    if g3 is None:
        return "inconclusive: dense control missing"
    if g3 == "red":
        dt = g["G3_dense_trend_reading"]
        if dt in ("not run", "missing"):
            return ("inconclusive: dense control red; run the declared dense n = 8,000 rung, "
                    "then read again")
        if dt == "plateau":
            return ("F5 major: a dense control's SE shortfall does not fall from n = 2,000 to "
                    "8,000, so the horizon-5 variance is wrong without sparsity")
        if dt == "unclear":
            return ("F5: a dense control's SE shortfall neither plateaus nor shrinks by n = 8,000 "
                    "(severity at the findings review)")
        # shrinking or gone: a benign finite-sample shortfall; read the main law.
    unwarned = g["W_unflagged_short"]
    if not g["G1_alarm_confirmed"] and g["G2_coverage_part"] and not unwarned:
        return "close A1: the alarm was a 200-draw chance reading; no finding"
    if (g["G2_nominal_at_large_n"] or (
            g["G2_coverage_part"] and not g["G2_failing_cells"])) and not g.get(
            "G2_suspect_cells"):
        tail = "" if g["G2_nominal_at_large_n"] else " (SE band high at 32k, noted)"
        if unwarned:
            return "F5: fits under-cover without their warning at " + "; ".join(unwarned) + tail
        return "close A1: finite-sample sparsity, flagged by the warning where short" + tail
    t = g["trend_reading"]
    if t == "missing":
        return "inconclusive: the trend rung is missing"
    if t == "plateau" and g.get("trend_plateau_hard", True):
        return ("F5 major: the deficit plateaus with n while the dense controls pass, so a "
                "defect scales with weight variance")
    if t == "plateau":
        return ("F5: an SE ratio wholly below 1 at n = 32,000 does not fall with n, inside the "
                "band (severity at the findings review)")
    if t == "unclear" and not g["trend_has_128k"]:
        return "run the conditional n = 128,000 rung, then read again"
    if t == "unclear":
        return ("F5: the deficit neither plateaus nor shrinks by n = 128,000 while the dense "
                "controls pass (severity at the findings review)")
    # Shrinking (or gone) with passing dense controls: slow, sparsity-driven calibration.
    if unwarned:
        return ("F5: slow sparsity-driven calibration, and fits under-cover without their "
                "warning at " + "; ".join(unwarned) + " (severity at the findings review)")
    return "close A1: slow sparsity-driven calibration; the warning flags the short fits"


def failed_fraction(d):
    f = d.failed.str.len() > 0
    reps = d.groupby(["law", "n"]).seed.nunique()
    bad = d[f].groupby(["law", "n"]).seed.nunique().reindex(reps.index, fill_value=0)
    return {f"{k[0]} n={k[1]}": v for k, v in (bad / reps).items()}


def read(d, truth):
    s = summarise(d, truth)
    return s, gates(s, failed_fraction(d), completeness(d))


def _sd(s, law, n, arm, est, estimand):
    def get(n_, arm_):
        c = s[(s.law == law) & (s.n == n_) & (s.arm == arm_) & (s.est == est)
              & (s.estimand == estimand) & (s.horizon == 5)]
        return float(c.sd.iloc[0]) if len(c) else None
    v = get(n, arm)
    if v is None and law in DENSE and n != N_SMALL:
        a = get(N_SMALL, arm)
        v = a * np.sqrt(N_SMALL / n) if a else None
    if v is None and law == "law5" and n == N_MID:
        a, b = get(N_SMALL, arm), get(N_LARGE, arm)
        v = np.sqrt(a * b) if a and b else None
    if v is None:
        v = get(n, "insample" if arm == "crossfit" else "crossfit")
    if v is None:
        raise ValueError(f"no pilot spread for {law} n={n} {arm} {est} {estimand}")
    return v


def calibrated_baseline(s, truth, rng, include=()):
    """Synthetic fits for every non-optional declared rung's h5 cells: unbiased normal psi with
    the pilot cell's own sd, an SE equal to that sd, Wald intervals, nothing flagged, at the
    declared R and seeds."""
    rows = []
    for (law, n), (r, start) in DECLARED.items():
        if (law, n) in OPTIONAL and (law, n) not in include:
            continue
        for arm in ARMS:
            for est in ESTS:
                for m in ((DENSE[law],) if law in DENSE else MAIN_ESTIMANDS):
                    sd = _sd(s, law, n, arm, est, m)
                    psi = truth[m] + sd * rng.standard_normal(r)
                    rows.append(pd.DataFrame(dict(
                        law=law, n=n, seed=start + np.arange(r), arm=arm, est=est, estimand=m,
                        horizon=5, psi=psi, se=sd, lo=psi - Z * sd, hi=psi + Z * sd,
                        warned=False, sparse_fired=False, over_threshold=False,
                        variance_rel_sd=0.0, edgeworth_loss=0.0, kish=np.nan, failed="")))
    return prepare(pd.concat(rows, ignore_index=True))


def shrink(d, sel, k):
    d = d.copy()
    d.loc[sel, "lo"] = d.psi[sel] - k * (d.psi[sel] - d.lo[sel])
    d.loc[sel, "hi"] = d.psi[sel] + k * (d.hi[sel] - d.psi[sel])
    d.loc[sel, "se"] = k * d.se[sel]
    return d


def shift(d, sel, k):
    """Move psi and its interval by k times each selected cell's own sd (a bias, SE unchanged)."""
    d = d.copy()
    sd = d[sel].groupby(["law", "n", "arm", "est", "estimand"]).psi.transform(
        lambda x: x.std(ddof=1))
    for col in ("psi", "lo", "hi"):
        d.loc[sel, col] = d.loc[sel, col] + k * sd
    return d


def self_test(s, truth):
    rng = np.random.default_rng(271828)
    base = calibrated_baseline(s, truth, rng)
    checks = {}

    def run(d):
        return read(d, truth)[1]

    g0 = run(base)
    checks["baseline: complete"] = g0["incomplete"] == {}
    checks["baseline: G1 quiet"] = not g0["G1_alarm_confirmed"]
    checks["baseline: G2 passes"] = g0["G2_nominal_at_large_n"]
    checks["baseline: G3 passes"] = g0["G3_dense_control"] == "pass"
    checks["baseline: no unwarned short cell"] = g0["W_unflagged_short"] == []
    checks["baseline: routes close (alarm)"] = g0["routing"].startswith("close A1: the alarm")
    ins = base.arm == "insample"
    main = base.law == "law5"
    at32 = ins & main & (base.n == N_LARGE)
    sh = shrink(base, at32, 0.85)
    g1 = run(sh)
    checks["shrink 0.85 at 32k flips G2"] = not g1["G2_nominal_at_large_n"]
    checks["shrink 0.85 at 32k: all six cells unwarned short"] = sum(
        k.startswith(f"n={N_LARGE} ") for k in g1["W_unflagged_short"]) == 6
    fl = sh.copy()
    fl.loc[at32, ["sparse_fired", "over_threshold"]] = True
    g1f = run(prepare(fl))
    checks["same fits flagged clear W"] = not any(
        k.startswith(f"n={N_LARGE} ") for k in g1f["W_unflagged_short"])
    dense = ins & base.law.isin(list(DENSE))
    g3 = run(shrink(base, dense, 0.85))
    checks["shrink 0.85 on the dense controls: G3 fail"] = g3["G3_dense_control"] == "fail"
    checks["shrink 0.85 on the dense controls routes F5 major"] = g3["routing"].startswith(
        "F5 major: a dense")
    g3h = run(shrink(base, dense, 1.06))
    checks["inflate 1.06 on the dense controls: G3 still passes"] = (
        g3h["G3_dense_control"] == "pass")
    # A mild dense shortfall reads red; the declared dense 8k rung then decides it.
    g3r = run(shrink(base, dense, 0.97))
    checks["shrink 0.97 on the dense controls: G3 red"] = g3r["G3_dense_control"] == "red"
    checks["dense red without the 8k rung routes inconclusive"] = g3r["routing"].startswith(
        "inconclusive: dense control red")
    base8 = calibrated_baseline(s, truth, np.random.default_rng(271829),
                                include={(l, N_MID) for l in DENSE})
    ins8 = base8.arm == "insample"
    d2 = ins8 & base8.law.isin(list(DENSE)) & (base8.n == N_SMALL)
    d8 = ins8 & base8.law.isin(list(DENSE)) & (base8.n == N_MID)
    gpl = run(shrink(shrink(base8, d2, 0.96), d8, 0.955))
    checks["dense 0.96 at 2k, 0.955 at 8k: dense trend plateau"] = (
        gpl["G3_dense_trend_reading"] == "plateau")
    checks["dense 0.96 at 2k, 0.955 at 8k routes F5 major"] = gpl["routing"].startswith(
        "F5 major: a dense control's SE")
    # A benign shortfall (gone by 8k) must not read plateau; with a 0.04 deficit against the
    # deficit's noise floor at 8k it reads shrinking or unclear (a non-major F5, see the plan).
    gsh = run(shrink(base8, d2, 0.96))
    checks["dense 0.96 at 2k, 1.0 at 8k: dense trend not plateau"] = (
        gsh["G3_dense_trend_reading"] in ("shrinking", "gone", "unclear"))
    checks["dense 0.96 at 2k, 1.0 at 8k: not routed F5 major"] = not gsh["routing"].startswith(
        "F5 major")
    gsh2 = run(shrink(base8, d2, 0.9))
    checks["dense 0.9 at 2k: G3 fail regardless of the 8k rung"] = (
        gsh2["G3_dense_control"] == "fail")
    # Suspect cells: an SE ratio wholly below 1 at 32k, coverage nominal, must not close.
    gsu = run(shrink(base, at32, 0.975))
    checks["shrink 0.975 at 32k: suspect cells, routing not a G2 close"] = (
        bool(gsu.get("G2_suspect_cells")) and not gsu["routing"].startswith("close A1: finite"))
    sb = shift(base, ins & main & (base.n == N_SMALL) & (base.est == "SDR"), 1.0)
    g2 = run(sb)
    checks["shift of 1 SD at 2k SDR fires G1"] = g2["G1_alarm_confirmed"]
    checks["shift of 1 SD at 2k SDR: G2 and G3 still pass"] = (
        g2["G2_nominal_at_large_n"] and g2["G3_dense_control"] == "pass")
    at8 = ins & main & (base.n == N_MID)
    gt = run(shrink(shrink(sb, at8, 0.8), at32, 0.9))
    checks["8k 0.8, 32k 0.9: trend shrinking"] = gt["trend_reading"] == "shrinking"
    checks["8k 0.8, 32k 0.9: routes F5 slow"] = gt["routing"].startswith("F5: slow")
    gp = run(shrink(shrink(sb, at8, 0.9), at32, 0.9))
    checks["8k 0.9, 32k 0.9: trend plateau"] = gp["trend_reading"] == "plateau"
    checks["8k 0.9, 32k 0.9: routes F5 major"] = gp["routing"].startswith("F5 major: the deficit")
    # Completeness: each broken rung must route inconclusive.
    dup = base[main & (base.n == N_LARGE) & (base.seed < 220_100)]
    moved = base.copy()
    moved.loc[main & (base.n == N_MID), "seed"] += 5
    broken = {"32k missing": base[~(main & (base.n == N_LARGE))],
              "2k missing": base[~(main & (base.n == N_SMALL))],
              "dense missing": base[base.law != "dense"],
              "2k at half R": base[~(main & (base.n == N_SMALL) & (base.seed >= 201_500))],
              "32k chunk duplicated": pd.concat([base, dup], ignore_index=True),
              "8k seeds outside the stream": moved}
    for name, d in broken.items():
        g = run(d)
        checks[f"{name}: routes inconclusive"] = g["routing"].startswith(
            "inconclusive: rung missing")
    # Routing table: each declared branch from a hand-built gate reading.
    base_g = {"inconclusive": {}, "incomplete": {}, "G1_alarm_confirmed": True,
              "W_unflagged_short": [], "G2_nominal_at_large_n": False,
              "G2_coverage_part": False, "G2_failing_cells": ["x"], "G2_suspect_cells": [],
              "G3_dense_control": "pass", "G3_dense_trend_reading": None,
              "trend_reading": "shrinking", "trend_plateau_hard": True, "trend_has_128k": False}
    cases = [({"inconclusive": {"law5 n=2000": 0.02}}, "inconclusive: refusals"),
             ({"incomplete": {"law5 n=8000": "missing"}}, "inconclusive: rung missing"),
             ({"G3_dense_control": "fail"}, "F5 major: a dense"),
             ({"G3_dense_control": "red", "G3_dense_trend_reading": "not run"},
              "inconclusive: dense control red"),
             ({"G3_dense_control": "red", "G3_dense_trend_reading": "missing"},
              "inconclusive: dense control red"),
             ({"G3_dense_control": "red", "G3_dense_trend_reading": "plateau"},
              "F5 major: a dense control's SE"),
             ({"G3_dense_control": "red", "G3_dense_trend_reading": "unclear"},
              "F5: a dense control's"),
             ({"G3_dense_control": "red", "G3_dense_trend_reading": "shrinking"},
              "close A1: slow"),
             ({"G3_dense_control": "red", "G3_dense_trend_reading": "gone",
               "G2_nominal_at_large_n": True}, "close A1: finite-sample"),
             ({"G3_dense_control": None}, "inconclusive: dense control missing"),
             ({"G1_alarm_confirmed": False, "G2_coverage_part": True, "G2_failing_cells": []},
              "close A1: the alarm"),
             ({"G1_alarm_confirmed": False}, "close A1: slow"),
             ({"G1_alarm_confirmed": False, "G2_coverage_part": True, "G2_failing_cells": [],
               "W_unflagged_short": ["k"]}, "F5: fits"),
             ({"G2_nominal_at_large_n": True, "G2_suspect_cells": ["s"]}, "close A1: slow"),
             ({"G2_nominal_at_large_n": True, "G2_suspect_cells": ["s"],
               "trend_reading": "plateau", "trend_plateau_hard": False},
              "F5: an SE ratio wholly below 1"),
             ({"G1_alarm_confirmed": False, "G3_dense_control": "fail"}, "F5 major: a dense"),
             ({"G2_nominal_at_large_n": True}, "close A1: finite-sample"),
             ({"G2_nominal_at_large_n": True, "W_unflagged_short": ["k"]}, "F5: fits"),
             ({"G2_coverage_part": True, "G2_failing_cells": []}, "close A1: finite-sample"),
             ({"trend_reading": "missing"}, "inconclusive: the trend rung"),
             ({"trend_reading": "plateau"}, "F5 major: the deficit plateaus"),
             ({"trend_reading": "unclear"}, "run the conditional"),
             ({"trend_reading": "unclear", "trend_has_128k": True}, "F5: the deficit neither"),
             ({}, "close A1: slow"),
             ({"W_unflagged_short": ["k"]}, "F5: slow"),
             ({"trend_reading": "gone"}, "close A1: slow")]
    for over, want in cases:
        got = route({**base_g, **over})
        checks[f"route {over or 'shrinking'} -> {want!r}"] = got.startswith(want)
    gs = run(shrink(base, at32, 0.95))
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
    s, g = read(d, truth)
    pd.set_option("display.width", 250)
    cols = ["law", "n", "arm", "est", "estimand", "R", "coverage", "mcse", "bias", "se_ratio",
            "se_ratio_lo", "se_ratio_hi", "deficit", "flagged", "n_unflagged", "cover_unflagged",
            "named_in_text", "median_rel_sd"]
    print(s[s.horizon == 5][cols].round(4).to_string(index=False))
    print(json.dumps(g, indent=1))
    s.to_csv(Path(directory) / "summary.csv", index=False, float_format="%.10g")
    (Path(directory) / "gates.json").write_text(json.dumps(g, indent=1))
    if "--self-test" in argv and not self_test(s, truth):
        sys.exit(1)


if __name__ == "__main__":
    main()
