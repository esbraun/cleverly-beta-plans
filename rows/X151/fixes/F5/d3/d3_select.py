"""X151-F5 D3: the floor rule, written before the run (plan rev 4.1, section 6 item 5), and the readings.

  python d3_select.py select   [--units DIR] [--smoke KEY]   # phase A: rules 1-3, selection, pilot, reports
  python d3_select.py detector [--units DIR] [--smoke KEY [--assume-floor F]]   # phase A + A-SL: detector lo
  python d3_select.py detect   [--units DIR] [--smoke KEY]   # phase B: the detector's flags, the shipped floor

The unit files are read from DIR/<key>/ (DIR defaults to result/units/ beside this file). Without
--smoke the key is "<pin[:10]>_<cleverly[:10]>", the pin read from runner-brief.md: RUN for phase
A, RUN_SL (the commit recording E2 = fund) for phase A-SL, RUN_B (the commit adding detector.json)
for phase B,
and every unit the phase declares must be present, at the recorded commits and the run's seed
name. --smoke KEY reads a partial smoke key and checks nothing of that.

The floor rule (plan section 6 item 5), as `probes/oc_floor2.py` part B simulated it:

- kappa: the bounding count of each estimand on the fitted bounded propensity (`d3laws.kappa`); a
  replicate is labelled supported at candidate F when kappa >= F. The library's own label is not
  read by the rule (it has no floor at this commit); its agreement is reported.
- Routed set: `routed.json` (`make_routed.py`, fixed before the run); the rule reads the gated
  cell-estimands only, of the 43 `C=1` cells.
- Bins per gated cell-estimand: edges F, 1.5F, 2.25F, ... while the last edge <= the largest kappa;
  bin b holds F 1.5^b <= kappa < F 1.5^(b+1). Replicates below F are in no bin.
- Rule 1: every bin with at least 200 replicates gives two one-sided p-values: coverage,
  binom.cdf(x, n, 0.95); and the SE ratio r = mean(se) / sd(psi, ddof 1), Phi((r - 0.96) / s), s
  the sd of r over 2000 bootstrap resamples of the bin's replicates, seeded per (cell, estimand, F,
  bin). Holm at family-wise level 0.01 over the candidate's m p-values: the candidate fails if Holm
  rejects any, that is if min p < 0.01 / m.
- Rule 2: per group (contrast, arm mean, ATT), the boundary bins (b = 0) pooled over the group's
  gated cell-estimands. Fewer than 400 pooled replicates, or none: unresolved. Otherwise fail if
  the 99% Clopper-Pearson lower end beta.ppf(0.005, x, n - x + 1) < 0.92 or x / n < 0.935.
- Rule 3: iid_equal100 and ct_equal100 read kappa >= F in at least 0.99 of replicates on every
  estimand; else fail.
- Outcome of F: fail if rule 1, 2 or 3 fails; otherwise unresolved if a group is unresolved;
  otherwise pass.
- Selection: the candidates in order 60, 80, 100, 120, 150, then (rule 6) 200, 300; the first
  candidate whose outcome is not fail is taken. A pass there is F_C1; unresolved there is
  "review@F"; no candidate is "none". Review and none are a return to plan review: no floor.

Coverage: the truth inside [lo, hi]; a missing interval (a boundary psi, label "boundary:...") is
not covered. The SE ratio reads the replicates with an SE; those without one are counted. An
errored replicate (a recorded library exception) leaves every denominator and is counted; a cell
above 0.5% errored replicates is flagged for diagnosis before selection (D2's convention); the
flag stops nothing by itself.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import zlib

import numpy as np
import pandas as pd
from scipy.stats import beta, binom, norm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import d3cells as C  # noqa: E402

CLEVERLY_COMMIT = "a8e33bfe54560aaab0459c1cd89ac5bfeda4e109"   # d3.CLEVERLY_COMMIT (no library import here)
SEED_NAME = "x151-f5-d3"
SELECT_SEED = "x151-f5-d3-select"     # the bootstrap resamples of the readings
ALPHA = 0.01
BIN_MIN, POOL_MIN = 200, 400
CP_BAR, POINT_BAR, RATIO_BAR = 0.92, 0.935, 0.96
CONTROL_SHARE = 0.99
ERROR_FLAG = 0.005
B_BOOT = 2000
GROUPS = ("contrast", "arm mean", "ATT")
CANDS = C.CANDIDATES + C.EXTENDED
PIN = {"A": "RUN", "A-SL": "RUN_SL", "B": "RUN_B"}   # the plans commit each phase runs at
CONTROLS = tuple(c["name"] for c in C.C1 if c["family"] == "control")


# ------------------------------------------------------------------------------- statistics
def cp_lo(x, n):
    return float(beta.ppf(0.005, x, n - x + 1)) if x > 0 else 0.0


def cp_hi(x, n):
    return float(beta.ppf(0.995, x + 1, n - x)) if x < n else 1.0


def _ss(*parts):
    return np.random.SeedSequence(zlib.crc32(SELECT_SEED.encode()),
                                  spawn_key=tuple(zlib.crc32(str(p).encode()) for p in parts))


def ratio_boot(se, psi, seed_parts, B=B_BOOT):
    """(r, bootstrap draws of r): r = mean(se) / sd(psi, ddof 1) over the replicates."""
    se = np.asarray(se, float); psi = np.asarray(psi, float)
    r = se.mean() / psi.std(ddof=1)
    rng = np.random.default_rng(_ss(*seed_parts))
    idx = rng.integers(0, se.size, (B, se.size))
    with np.errstate(divide="ignore", invalid="ignore"):   # a degenerate resample of a tiny set
        rb = se[idx].mean(1) / psi[idx].std(1, ddof=1)
    return float(r), rb


def holm(pvals, alpha=ALPHA):
    """Indices Holm's step-down procedure rejects at family-wise level alpha."""
    p = np.asarray(pvals, float); m = p.size
    rej = []
    for i, j in enumerate(np.argsort(p, kind="stable")):
        if p[j] < alpha / (m - i):
            rej.append(int(j))
        else:
            break
    return rej


# ------------------------------------------------------------------------------- loading
def run_pins():
    """RUN, RUN_SL and RUN_B from runner-brief.md (None while unset)."""
    with open(os.path.join(HERE, "runner-brief.md")) as fh:
        text = fh.read()
    pins = {}
    for k in ("RUN", "RUN_SL", "RUN_B"):
        m = re.search(rf"^{k}=([0-9a-f]{{40}})\b", text, re.M)
        pins[k] = m.group(1) if m else None
    return pins


def load(units_dir, phase, smoke_key=None):
    """All rows of a phase's unit files, with provenance checked (unless smoke)."""
    cells = [c for c in C.CELLS if c["phase"] == phase]
    if smoke_key:
        key = smoke_key; run = None
    else:
        pin = PIN[phase]
        run = run_pins()[pin]
        if run is None:
            raise SystemExit(f"runner-brief.md records no {pin} commit")
        key = f"{run[:10]}_{CLEVERLY_COMMIT[:10]}"
    base = os.path.join(units_dir, key)
    frames, missing = [], []
    for c in cells:
        want = [] if smoke_key else [f"{a:05d}-{min(c['R'], a + c['unit']):05d}.csv.gz" for a in range(0, c["R"], c["unit"])]
        have = sorted(os.path.basename(f) for f in glob.glob(os.path.join(base, c["name"], "*.csv.gz")))
        if not smoke_key:
            missing += [f"{c['name']}/{u}" for u in want if u not in have]
            extra = [u for u in have if u not in want]
            if extra:
                raise SystemExit(f"unexpected unit files under {base}/{c['name']}: {extra}")
        frames += [pd.read_csv(os.path.join(base, c["name"], u)) for u in have]
    if missing:
        raise SystemExit(f"{len(missing)} declared units missing under {base}, e.g. {missing[:5]}")
    if not frames:
        raise SystemExit(f"no unit files under {base}")
    d = pd.concat(frames, ignore_index=True)
    d["err"] = d["err"].astype(object).fillna("").astype(str)
    if d.duplicated(["cell", "rep", "est"]).any():
        raise SystemExit("duplicate (cell, rep, estimand) rows")
    prov = sorted(set(zip(d.plans_commit, d.cleverly_commit, d.seed_name)))
    if not smoke_key and prov != [(run, CLEVERLY_COMMIT, SEED_NAME)]:
        raise SystemExit(f"unit provenance {prov} is not ({run}, {CLEVERLY_COMMIT}, {SEED_NAME})")
    return d, key, prov


def prepare(d):
    d = d.copy()
    ok = d["err"] == ""
    d["ok"] = ok
    d["cov"] = ok & (d["lo"] <= d["truth"]) & (d["truth"] <= d["hi"])      # NaN interval: not covered
    d["kap"] = d["kappa"].astype(float).fillna(-np.inf)                    # NaN kappa never reads supported
    return d


def error_flags(d):
    out = []
    for cell, g in d.groupby("cell"):
        reps = g.groupby("rep")["err"].first()
        nerr = int((reps != "").sum())
        if nerr > ERROR_FLAG * reps.size:
            out.append(f"{cell}: {nerr} of {reps.size} replicates errored ({nerr / reps.size:.2%})")
    return out


# ------------------------------------------------------------------------------- the floor rule
def routed_sets():
    with open(os.path.join(HERE, "routed.json")) as fh:
        R = json.load(fh)
    return [tuple(x) for x in R["routed"]], [tuple(x) for x in R["gated"]]


def bins(k, F):
    """Bin index per replicate (-1 below F) and the number of bins (oc_floor2.bins_for)."""
    edges = [F]
    while edges[-1] <= k.max():
        edges.append(edges[-1] * 1.5)
    return np.digitize(k, edges) - 1, len(edges) - 1


def evaluate(d, F, gated):
    """Outcome of candidate F: dict with outcome 'pass' | 'fail' | 'unresolved' and the readings."""
    tests, binrows = [], []
    pooled = {}
    for cell, est in gated:
        s = d[(d.cell == cell) & (d.est == est) & d.ok]
        if s.empty:
            continue
        k = s["kap"].to_numpy(); cov = s["cov"].to_numpy()
        idx, nb = bins(k, F)
        for b in range(nb):
            sel = idx == b
            n = int(sel.sum())
            if n == 0:
                continue
            x = int(cov[sel].sum())
            row = {"cell": cell, "est": est, "bin": b, "lo": F * 1.5 ** b, "n": n, "x": x}
            if b == 0:
                a = pooled.setdefault(C.GROUP[est], [0, 0]); a[0] += x; a[1] += n
            if n >= BIN_MIN:
                ss = s[sel]; hs = ss["se"].notna().to_numpy()
                r, rb = ratio_boot(ss["se"].to_numpy()[hs], ss["psi"].to_numpy()[hs], (cell, est, F, b))
                sd = float(rb.std(ddof=1))
                p_cov = float(binom.cdf(x, n, 0.95))
                p_se = float(norm.cdf((r - RATIO_BAR) / sd))
                row.update(p_cov=p_cov, r=r, r_sd=sd, p_se=p_se, no_se=int((~hs).sum()))
                tests += [(p_cov, cell, est, b, "coverage"), (p_se, cell, est, b, "SE ratio")]
            binrows.append(row)
    m = len(tests)
    rej = [tests[j] for j in holm([t[0] for t in tests])] if m else []
    rule1 = bool(rej)
    rule2, unresolved = {}, []
    for g in GROUPS:
        x, n = pooled.get(g, (0, 0))
        if n < POOL_MIN:
            unresolved.append(g); rule2[g] = {"x": x, "n": n, "status": "unresolved"}
            continue
        lo = cp_lo(x, n)
        rule2[g] = {"x": x, "n": n, "point": x / n, "cp_lo": lo,
                    "status": "fail" if (lo < CP_BAR or x / n < POINT_BAR) else "pass"}
    rule3 = {}
    for cell in CONTROLS:
        for est, s in d[(d.cell == cell) & d.ok].groupby("est"):
            share = float((s["kap"] >= F).mean())
            rule3[(cell, est)] = share
    r3fail = [k for k, v in rule3.items() if v < CONTROL_SHARE]
    r3missing = [(c, e) for c in CONTROLS for e in C.BY_NAME[c]["estimands"] if (c, e) not in rule3]
    fail = rule1 or any(v["status"] == "fail" for v in rule2.values()) or bool(r3fail) or bool(r3missing)
    outcome = "fail" if fail else "unresolved" if unresolved else "pass"
    return {"F": F, "outcome": outcome, "m": m, "threshold": ALPHA / m if m else None,
            "min_p": min(t[0] for t in tests) if m else None, "holm_rejected": rej, "rule2": rule2,
            "rule3_fail": r3fail, "rule3_missing": r3missing, "rule3_min": min(rule3.values()) if rule3 else None,
            "bins": binrows}


def select(evals):
    """First candidate (60 ... 150, then 200, 300) whose outcome is not fail."""
    for F in CANDS:
        o = evals[F]["outcome"]
        if o == "pass":
            return str(F)
        if o == "unresolved":
            return f"review@{F}"
    return "none"


def selected_floor(sel):
    return int(sel) if sel.isdigit() else None


# ------------------------------------------------------------------------------- reports
def routed_report(d, routed):
    """Coverage of every routed cell-estimand; a 99% CP lower end under 0.92 is a separate finding."""
    rows = []
    for cell, est in routed:
        s = d[(d.cell == cell) & (d.est == est) & d.ok]
        n, x = len(s), int(s["cov"].sum())
        if n:
            rows.append((cell, est, n, x / n, cp_lo(x, n), float(s["kap"].quantile(0.01))))
    return rows


def label_report(d, F):
    """The library's label against kappa >= F, per family (no rule reads it)."""
    s = d[d.ok & d.cell.isin([c["name"] for c in C.C1])].copy()
    s["fam"] = s.cell.map(lambda c: C.BY_NAME[c]["family"])
    s["lib"] = s.label.astype(str) == "supported"; s["rule"] = s["kap"] >= F
    return s.groupby("fam").agg(n=("lib", "size"), lib_supported=("lib", "mean"), rule_supported=("rule", "mean"),
                                agree=("lib", lambda v: float((v == s.loc[v.index, "rule"]).mean())))


def pilot(d):
    """The bootstrap pilot (plan section 6 item 3): four variants, each estimand pooled over the cells."""
    out = {}
    s0 = d[d.cell.str.startswith("BOOT") & d.ok].copy()
    s0["boot_lo"] = s0["boot_lo"].astype(float); s0["boot_hi"] = s0["boot_hi"].astype(float)
    for fit in ("is", "cf"):
        s = s0[s0.cell.str.startswith(f"BOOT{fit}_")]
        for ci in ("normal", "percentile"):
            if ci == "normal":
                lo, hi = s["psi"] - 1.96 * s["boot_se"], s["psi"] + 1.96 * s["boot_se"]
            else:
                lo, hi = s["boot_lo"], s["boot_hi"]
            cov = (lo <= s["truth"]) & (s["truth"] <= hi)
            res = {"estimands": {}, "ratios": [], "qualifies": True}
            for est in ("ate", "ey1", "att"):
                m = s["est"] == est
                n, x = int(m.sum()), int(cov[m].sum())
                if not n:
                    res["qualifies"] = False; continue
                lo_ = cp_lo(x, n)
                width = float((hi[m] - lo[m]).mean() / (s.loc[m, "hi"] - s.loc[m, "lo"]).mean())
                ok = lo_ >= CP_BAR and x / n >= POINT_BAR
                res["estimands"][est] = {"n": n, "coverage": x / n, "cp_lo": lo_, "width_vs_shipped": width, "ok": ok}
                res["qualifies"] &= ok
            for (cell, est), g in s.groupby(["cell", "est"]):
                h = g["boot_se"].notna().to_numpy()
                r, rb = ratio_boot(g["boot_se"].to_numpy()[h], g["psi"].to_numpy()[h], ("pilot", fit, ci, cell, est))
                up = float(np.quantile(rb, 0.995))
                res["ratios"].append((cell, est, len(g), r, up))
                res["qualifies"] &= up >= RATIO_BAR
            res["boot_failed_refits"] = int(s["boot_nfail"].sum())
            out[f"{fit}/{ci}"] = res
    return out


def offline(d, F):
    """Offline readings at the selected floor (plan section 6 item 4), report only."""
    s = d[d.ok & d.cell.isin([c["name"] for c in C.C1])]
    lines = []
    # mutation shares: the share a mutated count labels supported, and its coverage there
    muts = {"floor removed (F = 0)": lambda g: np.ones(len(g), bool),
            "wrong arm (EY1 on the control count)": lambda g: g["kish_a0"].to_numpy() >= F,
            "ATT weight 1/(1-g) (control-arm count)": lambda g: g["kish_a0"].to_numpy() >= F,
            "sampling weights ignored (1/g count)": lambda g: g["kishu_a1"].to_numpy() >= F}
    targets = {"floor removed (F = 0)": [("L0.01_id", "ey1"), ("L0.02_id", "ey1"), ("L0.02_noid", "ey1")],
               "wrong arm (EY1 on the control count)": [("L0.02_id", "ey1"), ("L0.02_noid", "ey1")],
               "ATT weight 1/(1-g) (control-arm count)": [("mix6_noid", "att")],
               "sampling weights ignored (1/g count)": [("W", "ey1"), ("W", "ate")]}
    for name, f in muts.items():
        for cell, est in targets[name]:
            g = s[(s.cell == cell) & (s.est == est)]
            if g.empty:
                continue
            sup = f(g); shipped = g["kap"].to_numpy() >= F
            n, x = int(sup.sum()), int(g["cov"].to_numpy()[sup].sum())
            lines.append(f"  {name}, {cell} {est}: mutation-supported {sup.mean():.3f} (shipped {shipped.mean():.3f}); "
                         f"coverage there {x / n if n else float('nan'):.3f}, 99% CP lower {cp_lo(x, n) if n else float('nan'):.3f}")
    # variance-share count and bound share against coverage, by kappa band, gated binary estimands
    for stat in ("vs", "bs"):
        col = {"ey1": f"{stat}_a1", "ey0": f"{stat}_a0", "att": f"{stat}_att"}
        rows = []
        for est, c in col.items():
            g = s[s.est == est]
            if g.empty:
                continue
            band = pd.qcut(g[c].rank(method="first"), 5, labels=False)
            for q, h in g.groupby(band):
                rows.append(f"{est} q{q + 1} {stat} [{h[c].min():.3g}, {h[c].max():.3g}] cov {h['cov'].mean():.3f} (n {len(h)})")
        lines.append(f"  {stat} quintiles: " + "; ".join(rows))
    return lines


# ------------------------------------------------------------------------------- commands
def _print_eval(e):
    r2 = "; ".join(f"{g} {v['status']} n {v['n']}" + (f" cov {v['point']:.4f} CP {v['cp_lo']:.4f}" if "point" in v else "")
                   for g, v in e["rule2"].items())
    fmt = lambda x: "n/a" if x is None else f"{x:.2e}"
    print(f"  F={e['F']}: {e['outcome'].upper()}; rule 1: m {e['m']}, min p {fmt(e['min_p'])}"
          f" vs {fmt(e['threshold'])},"
          f" Holm rejects {len(e['holm_rejected'])}; rule 2: {r2}; rule 3: min share {e['rule3_min']}, "
          f"fail {e['rule3_fail']}, missing {e['rule3_missing']}")
    for t in e["holm_rejected"]:
        print(f"      rejected: {t[1]} {t[2]} bin {t[3]} {t[4]} p {t[0]:.2e}")


def cmd_select(a):
    raw, key, prov = load(a.units, "A", a.smoke)
    d = prepare(raw)
    print(f"D3 selection, key {key}, provenance {prov}{'  (SMOKE: partial, not a selection)' if a.smoke else ''}")
    flags = error_flags(d)
    print(f"errored replicates: {int((d.groupby(['cell', 'rep'])['err'].first() != '').sum())}")
    if flags:
        print("DIAGNOSE BEFORE SELECTION (error rate above 0.5%):")
        for f in flags:
            print("  ", f)
    routed, gated = routed_sets()
    print(f"gated cell-estimands {len(gated)}, routed {len(routed)} (routed.json)")
    evals = {F: evaluate(d, F, gated) for F in CANDS}
    for F in CANDS:
        _print_eval(evals[F])
    sel = select(evals)
    F = selected_floor(sel)
    print(f"\nSELECTED: {sel}" + ("" if F else "  -> no floor; the plan returns to review (rule 6)"))
    Fr = F or 100
    print(f"\nPer-bin readings at F = {Fr}" + ("" if F else " (no floor selected; for the review)") + ":")
    print("| cell | estimand | bin from | n | coverage | p cov | SE ratio | sd | p SE | no SE |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for b in evals[Fr]["bins"]:
        extra = (f"{b['p_cov']:.2e} | {b['r']:.3f} | {b['r_sd']:.3f} | {b['p_se']:.2e} | {b['no_se']}"
                 if "p_cov" in b else "- | - | - | - | -")
        print(f"| {b['cell']} | {b['est']} | {b['lo']:.0f} | {b['n']} | {b['x'] / b['n']:.4f} | {extra} |")
    print("\nRouted readings (at R >= 2000 a 99% CP lower end under 0.92 is filed as a separate finding"
          " before registration):")
    for cell, est, n, cov, lo, p1 in routed_report(d, routed):
        print(f"  {cell:16s} {est:16s} n {n:5d} cov {cov:.4f} CP {lo:.4f} kappa p1 {p1:7.1f}"
              + ("  ** SEPARATE FINDING" if lo < CP_BAR and n >= 2000 else ""))
    print(f"\nLibrary label against kappa >= {Fr} (report only; the library has no floor at this commit):")
    print(label_report(d, Fr).round(3).to_string())
    print("\nBootstrap pilot (section 6 item 3):")
    for v, res in pilot(d).items():
        print(f"  {v}: {'QUALIFIES' if res['qualifies'] else 'does not qualify'}; failed refits {res['boot_failed_refits']}")
        for est, x in res["estimands"].items():
            print(f"    {est}: n {x['n']} cov {x['coverage']:.4f} CP {x['cp_lo']:.4f} width/shipped {x['width_vs_shipped']:.3f}")
        for cell, est, n, r, up in res["ratios"]:
            print(f"    SE ratio {cell} {est}: n {n} r {r:.3f} 99% upper {up:.3f}")
    print(f"\nOffline readings at F = {Fr} (report only):")
    for line in offline(d, Fr):
        print(line)
    return sel


def _rung_lo(F, med):
    """The detector cell's lo from the pre-pilot medians {lo: median SL treated count}."""
    target = 1.1 * F
    inside = [lo for lo, m in med.items() if 1.0 * F <= m <= 1.2 * F]
    if inside:
        lo = min(inside, key=lambda lo: (abs(med[lo] - target), lo))
        return lo, f"rung lo {lo} (median {med[lo]:.1f} in [1.0, 1.2] x {F})"
    los = sorted(med); y = np.log([med[lo] for lo in los])
    if len(los) < 2 or np.any(np.diff(y) <= 0):
        raise SystemExit(f"pre-pilot medians {med}: need two or more rungs rising with lo; return to review")
    j = int(np.searchsorted(y, np.log(target)))         # medians rise with lo
    j = min(max(j, 1), len(los) - 1)
    l0, l1, y0, y1 = los[j - 1], los[j], y[j - 1], y[j]
    lo = l0 + (np.log(target) - y0) * (l1 - l0) / (y1 - y0)
    how = "interpolated" if y0 <= np.log(target) <= y1 else "EXTRAPOLATED"
    return round(float(lo), 4), f"{how} on log median between lo {l0} ({med[l0]:.1f}) and {l1} ({med[l1]:.1f})"


def cmd_detector(a):
    raw, _, _ = load(a.units, "A", a.smoke)
    d = prepare(raw)
    routed, gated = routed_sets()
    evals = {F: evaluate(d, F, gated) for F in CANDS}
    sel = select(evals); F = selected_floor(sel)
    if a.smoke and a.assume_floor:
        sel, F = f"{a.assume_floor} (assumed, smoke)", a.assume_floor
    if F is None or F not in C.CANDIDATES:
        raise SystemExit(f"selection {sel}: no regular floor, so no detector (the plan returns to review)")
    sl, _, _ = load(a.units, "A-SL", a.smoke)
    sl = prepare(sl)
    pre = sl[sl.cell.str.startswith("SLpre_") & sl.ok & (sl.est == "ey1")]
    med = {float(c.split("_L")[1].split("_")[0]): float(g["kap"].median()) for c, g in pre.groupby("cell")}
    lo, how = _rung_lo(F, med)
    print(f"F_C1 {F}; SuperLearner pre-pilot median treated counts {med}; detector lo {lo}: {how}")
    rep = sl[(sl.cell == "SL_mix6_noid") & sl.ok]
    if not rep.empty:
        print("SL mix6 no id (report only):")
        for est, g in rep.groupby("est"):
            h = g["se"].notna()
            r = g.loc[h, "se"].mean() / g.loc[h, "psi"].std(ddof=1)
            print(f"  {est}: n {len(g)} cov {g['cov'].mean():.4f} CP {cp_lo(int(g['cov'].sum()), len(g)):.4f} "
                  f"SE ratio {r:.3f} kappa median {g['kap'].median():.1f}")
    if not a.smoke:
        with open(os.path.join(HERE, "detector.json"), "w") as fh:
            json.dump({"F_C1": F, "lo": lo, "how": how, "medians": med}, fh, indent=1)
        print("wrote detector.json: commit it; that commit is RUN_B (runner-brief.md, phase B)")


def cmd_detect(a):
    if not os.path.exists(os.path.join(HERE, "detector.json")):
        raise SystemExit("no detector.json: run `d3_select.py detector` and commit it first (that commit is RUN_B)")
    with open(os.path.join(HERE, "detector.json")) as fh:
        det = json.load(fh)
    F = int(det["F_C1"])
    raw, key, prov = load(a.units, "B", a.smoke)
    d = prepare(raw)
    s = d[(d.cell == "SLdet_noid") & d.ok]
    flags = []
    print(f"detector, key {key}, F_C1 {F}, lo {det['lo']}; provenance {prov}")
    for est in ("ate", "ey1"):
        g = s[(s.est == est) & (s["kap"] >= F)]
        n, x = len(g), int(g["cov"].sum())
        h = g["se"].notna().to_numpy()
        r, rb = ratio_boot(g["se"].to_numpy()[h], g["psi"].to_numpy()[h], ("detector", est))
        up_ratio = r + 2.576 * float(rb.std(ddof=1))
        up_cov = cp_hi(x, n)
        f_cov, f_ratio = up_cov < 0.95, up_ratio < RATIO_BAR
        flags += [f"{est} coverage"] * f_cov + [f"{est} SE ratio"] * f_ratio
        print(f"  {est}: supported {n} of {int((s.est == est).sum())}; cov {x / n:.4f} CP upper {up_cov:.4f}"
              f"{' FLAG' if f_cov else ''}; SE ratio {r:.3f} upper {up_ratio:.3f}{' FLAG' if f_ratio else ''}")
    steps = list(CANDS)
    raised = steps[min(steps.index(F) + (1 if flags else 0), len(steps) - 1)]
    print(f"flags {flags or 'none'}; shipped floor {raised}" + (" (raised one step; re-run the detector at the "
                                                               "raised floor only if decision E2 funds it)" if flags else ""))


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("select", "detector", "detect"))
    p.add_argument("--units", default=os.path.join(HERE, "result", "units"))
    p.add_argument("--smoke", metavar="KEY", help="read a smoke key: partial, no provenance checks")
    p.add_argument("--assume-floor", type=int, choices=C.CANDIDATES,
                   help="detector with --smoke only: take this F_C1 in place of the selection")
    a = p.parse_args(argv)
    if a.assume_floor and not (a.smoke and a.cmd == "detector"):
        p.error("--assume-floor is for `detector --smoke` only")
    {"select": cmd_select, "detector": cmd_detector, "detect": cmd_detect}[a.cmd](a)


if __name__ == "__main__":
    main()
