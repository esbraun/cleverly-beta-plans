"""X151-F5 D5: the selection, written before the run (plan rev 5.2, section 6b.5), and the readings.

  python d5_select.py select      [--units DIR] [--smoke KEY]   # phases A + SL: rules 1'-6', selection, F_is, twin test
  python d5_select.py calibration [--units DIR] [--smoke KEY]   # phases A + SL: the SL calibration lo (6b.6)
  python d5_select.py calibrate   [--units DIR] [--smoke KEY]   # phase B: the calibration cell's reading

The unit files are read from DIR/<key>/ (DIR defaults to result/units/ beside this file). Without
--smoke the key is "<pin[:10]>_<cleverly[:10]>", the pin read from runner-brief.md: RUN for phases
A and SL, RUN_B (the commit adding calibration.json) for phase B. Every unit a phase declares must
be present, no other unit file may be, no (cell, rep, estimand) may repeat, and every row must
carry the pinned plans commit, the cleverly commit and the run's seed name. --smoke KEY reads a
partial smoke key and checks none of that; its output is not a selection.

Every rule, threshold and order is plan 6b.5's; declaration.md states them and the readings this
file takes where the plan leaves a choice ("Readings"). In brief:

- Supported at F: an unerrored fit with c_lab >= F. Coverage of the corrected interval at b: the
  truth inside [lo_b{b}, hi_b{b}] (d5.py); a missing interval is not covered.
- Routing: routing.json (`d5.py routing`, written before phase A): routed when the first
  percentiles of t_c_fac and of t_c_lab are both at least 400 (`d5cells.routed`). The selection
  recomputes both per cross-fitted reading from the units and refuses on any difference in the
  routed set.
- Rule 1': per gated cell-estimand, bands [F, 2F), [2F, 4F), [4F, inf), [F, 4F/3) and, if clustered,
  c_fac < F; each band of >= 200 fits gives binom.cdf(x, n, 0.935) and Phi((r - 0.94) / s); Holm
  at 0.01 over all of them.
- Rule 2': per group the pooled bands, merged top-down under 400; Holm at 0.01 over
  binom.cdf(x, n, 0.95) of every merged band of every group, every band's CP99 lower end >= 0.92,
  and the near-floor pooled band's CP99 lower end >= 0.92 when it holds >= 2000 fits.
- Rule 3': (a) c_lab >= F in >= 0.99 of each control estimand's fits; (b) iid_equal100_noid's
  width multiplier median <= 1.02 and p90 <= 1.06; (c) the clustered controls' width, reported.
- Selection: the first (b, F) in the order b, then F, whose outcome on the three cross-fitted
  groups is not fail; an unresolved group there, or b = 4, is rule 6'.
- Twin test, rule 4', rule 5, F_is and rule 6' as declared.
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
from scipy.stats import t as student_t

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import d5cells as C  # noqa: E402

CLEVERLY_COMMIT = "a8e33bfe54560aaab0459c1cd89ac5bfeda4e109"   # d5.CLEVERLY_COMMIT (no library import here)
SEED_NAME = "x151-f5-d5"
SELECT_SEED = "x151-f5-d5-select"     # the bootstrap resamples of the SE ratios
D3_SLPRE = os.path.join(HERE, "..", "d3", "result", "units", "63c4ee0f3c_a8e33bfe54")   # D3 phase A-SL
ALPHA, ALPHA_FILE = 0.01, 0.05
BAND_MIN, POOL_MIN, NF_POOL_MIN = 200, 400, 2000
TAU, RATIO_BAR, POOL_NULL, CP_BAR = 0.935, 0.94, 0.95, 0.92
CONTROL_SHARE = 0.99
MULT_MEDIAN, MULT_P90 = 1.02, 1.06
ROUTE_MIN = C.ROUTE_MIN
ERROR_FLAG = 0.005
B_BOOT = 2000
Z = float(norm.ppf(0.975))
Z99 = float(norm.ppf(0.99))
XF_GROUPS = ("contrast", "arm mean", "ATT")
IS_GROUP = "in-sample"
RUNGS = (1, 2, 4, 8, 16)
FINE = (0, 1, 2, 3, 4, 5, 7, 9, 11, 13, 15, 20, 25, 35, 45)
PIN = {"A": "RUN", "SL": "RUN", "B": "RUN_B"}
BANDS = ("[F,2F)", "[2F,4F)", "[4F,inf)")
NEAR, LOWFAC = "[F,4F/3)", "c_fac<F"
RESIDUAL = [("W", e) for e in ("ate", "ey1", "ey0")] + [("S0.01_4", "ate"), ("S0.01_4", "ey1"),
                                                         ("SATT0.01_3", "att")] + \
    [(f"ATT30_{h}_id", "ey1") for h in ("0.7", "0.8", "0.85")] + [("L0.1_id", "ey0"), ("L0.01_id", "ate"),
                                                                   ("L0.01_id", "ey1")]
KEEP = re.compile(r"^(cell|rep|est|truth|psi|se|lo|hi|err|label|scale|clustered|c_lab|c_fac|t_c_lab|t_c_fac|"
                  r"const_cl|df_c|cap|vs_a1|c_bs|c_um|cpu|plans_commit|cleverly_commit|seed_name|"
                  r"lo_b\d|hi_b\d|xlo_b\d|xhi_b\d)$")


# ------------------------------------------------------------------------------- statistics
def cp_lo(x, n):
    return float(beta.ppf(0.005, x, n - x + 1)) if x > 0 else 0.0


def cp_hi(x, n):
    return float(beta.ppf(0.995, x + 1, n - x)) if x < n else 1.0


def holm(pvals, alpha=ALPHA):
    """Indices Holm's step-down procedure rejects at family-wise level alpha (p <= alpha / (m - i))."""
    p = np.asarray(pvals, float); m = p.size
    rej = []
    for i, j in enumerate(np.argsort(p, kind="stable")):
        if p[j] <= alpha / (m - i):
            rej.append(int(j))
        else:
            break
    return rej


def _ss(*parts):
    return np.random.SeedSequence(zlib.crc32(SELECT_SEED.encode()),
                                  spawn_key=tuple(zlib.crc32(str(p).encode()) for p in parts))


def ratio_boot(q, psi, seed_parts, B=B_BOOT):
    """r = mean(q) / sd(psi, ddof 1) and the bootstrap sd of r, for each row of q (one row per b).

    q: (nb, n) effective SEs (corrected half-width / t quantile of the df used); psi: (n,). The
    resamples are seeded by `seed_parts` alone, so every b reads the same resamples."""
    q = np.atleast_2d(np.asarray(q, float)); psi = np.asarray(psi, float)
    sd = psi.std(ddof=1)
    r = q.mean(1) / sd
    rng = np.random.default_rng(_ss(*seed_parts))
    idx = rng.integers(0, psi.size, (B, psi.size))
    with np.errstate(divide="ignore", invalid="ignore"):
        sdb = psi[idx].std(1, ddof=1)
        rb = np.stack([qq[idx].mean(1) / sdb for qq in q])
    return r, rb.std(1, ddof=1)


def tq(df):
    """t_0.975 at the df the interval used; z where it used none (infinite or missing df)."""
    df = np.asarray(df, float)
    out = np.full(df.shape, Z)
    m = np.isfinite(df)
    out[m] = student_t.ppf(0.975, df[m])
    return out


# ------------------------------------------------------------------------------- the twin test
def fine_edges(F):
    return np.array([F + x for x in FINE], float)


def twin_law(cell):
    return re.sub(r"_(no)?id$", "", cell)


def twin_stat(xs, ns, xt, nt):
    """(d, se, ub): stratum coverage minus its twins', twins weighted to the stratum's key counts.

    Per key k: w_k = ns_k / sum ns, d = sum w_k (xs_k/ns_k - xt_k/nt_k), pooled rate
    p_k = (xs_k + xt_k) / (ns_k + nt_k), se = sqrt(sum w_k^2 p_k (1 - p_k) (1/ns_k + 1/nt_k)),
    ub = d + z_0.99 se. The test triggers when ub < 0."""
    xs, ns, xt, nt = (np.asarray(v, float) for v in (xs, ns, xt, nt))
    w = ns / ns.sum()
    d = float((w * (xs / ns - xt / nt)).sum())
    pk = (xs + xt) / (ns + nt)
    se = float(np.sqrt((w ** 2 * pk * (1 - pk) * (1 / ns + 1 / nt)).sum()))
    return d, se, d + Z99 * se


def twin_keys(stratum, twins, F):
    """Key table (law, est, bin) -> xs, ns, xt, nt; stratum keys without a twin fit are dropped.

    stratum, twins: frames with cell, est, c_lab and cov (bool). The caller has already restricted
    them (stratum: the TWIN_STRATUM cells' supported fits with c_fac < F; twins: the D3 cross-fitted
    `_noid` cells' supported fits)."""
    e = fine_edges(F)
    ks, kt = [], []
    for fr, out in ((stratum, ks), (twins, kt)):
        g = fr.assign(law=fr.cell.map(twin_law), bin=np.digitize(fr.c_lab.to_numpy(), e))
        out.append(g.groupby(["law", "est", "bin"])["cov"].agg(["sum", "size"]))
    k = ks[0].add_suffix("_s").join(kt[0].add_suffix("_t"), how="left")
    n_all = int(k["size_s"].sum())
    k = k.dropna()
    return (k.sum_s.to_numpy(), k.size_s.to_numpy(), k.sum_t.to_numpy(), k.size_t.to_numpy(),
            {"keys": len(k), "matched": int(k["size_s"].sum()), "stratum": n_all})


def twin_label(clustered, c_lab, c_fac, const_cl, F):
    """The twin response's label (6b.5, 6b.7 item 7): a supported clustered fit with c_fac < F whose
    treatment is not constant within every cluster of two or more rows (const_cl == 0)."""
    clustered = np.asarray(clustered, bool); c_lab = np.asarray(c_lab, float)
    c_fac = np.asarray(c_fac, float); const_cl = np.asarray(const_cl, float)
    return clustered & (c_lab >= F) & (c_fac < F) & (const_cl == 0)


# ------------------------------------------------------------------------------- loading
def run_pins():
    """RUN and RUN_B from runner-brief.md (None while unset)."""
    with open(os.path.join(HERE, "runner-brief.md")) as fh:
        text = fh.read()
    pins = {}
    for k in ("RUN", "RUN_B"):
        m = re.search(rf"^{k}=([0-9a-f]{{40}})\b", text, re.M)
        pins[k] = m.group(1) if m else None
    return pins


def phase_key(phase, smoke_key):
    if smoke_key:
        return smoke_key, None
    pin = PIN[phase]
    run = run_pins()[pin]
    if run is None:
        raise SystemExit(f"runner-brief.md records no {pin} commit")
    return f"{run[:10]}_{CLEVERLY_COMMIT[:10]}", run


def load(units_dir, phase, smoke_key=None):
    """All rows of a phase's unit files, with completeness and provenance checked (unless smoke)."""
    cells = [c for c in C.CELLS if c["phase"] == phase]
    if phase == "B" and not cells:
        raise SystemExit("phase B: no calibration.json, so no calibration cell")
    key, run = phase_key(phase, smoke_key)
    base = os.path.join(units_dir, key)
    frames, missing = [], []
    for c in cells:
        want = [f"{a:05d}-{min(c['R'], a + c['unit']):05d}.csv.gz" for a in range(0, c["R"], c["unit"])]
        have = sorted(os.path.basename(f) for f in glob.glob(os.path.join(base, c["name"], "*.csv.gz")))
        if not smoke_key:
            missing += [f"{c['name']}/{u}" for u in want if u not in have]
            extra = [u for u in have if u not in want]
            if extra:
                raise SystemExit(f"unexpected unit files under {base}/{c['name']}: {extra}")
        frames += [pd.read_csv(os.path.join(base, c["name"], u), usecols=lambda k: bool(KEEP.match(k)))
                   for u in have]
    if missing:
        raise SystemExit(f"phase {phase}: {len(missing)} declared units missing under {base}, e.g. {missing[:5]}")
    if not frames:
        raise SystemExit(f"phase {phase}: no unit files under {base}")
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
    d["ok"] = d["err"] == ""
    for col in ("c_lab", "c_fac"):
        d[col] = d[col].astype(float).where(d["ok"]).fillna(-np.inf)   # an errored or count-less fit never reads supported
    d["clustered"] = d["clustered"].fillna(0).astype(bool)
    q0 = tq(d["df_c"].to_numpy())
    for b in C.BS:
        lo, hi = d[f"lo_b{b}"], d[f"hi_b{b}"]
        d[f"cov{b}"] = d["ok"] & (lo <= d["truth"]) & (d["truth"] <= hi)
        d[f"q{b}"] = (hi - lo) / 2.0 / q0
    d["xcov0"] = d["ok"] & (d["lo"] <= d["truth"]) & (d["truth"] <= d["hi"])     # the shipped interval
    return d


def error_flags(d):
    out = []
    for cell, g in d.groupby("cell"):
        reps = g.groupby("rep")["err"].first()
        nerr = int((reps != "").sum())
        if nerr > ERROR_FLAG * reps.size:
            out.append(f"{cell}: {nerr} of {reps.size} replicates errored ({nerr / reps.size:.2%})")
    return out


# ------------------------------------------------------------------------------- routing
def routing(d, key, units_dir):
    """Gated and routed readings, from routing.json, after checking it against the units."""
    path = os.path.join(units_dir, key, "routing.json")
    if not os.path.exists(path):
        raise SystemExit(f"no routing.json under {os.path.dirname(path)} (`d5.py routing` runs before phase A)")
    with open(path) as fh:
        R = json.load(fh)
    declared = {tuple(x) for x in R["routed"]}
    xf = d[d.cell.map(lambda c: C.BY_NAME[c]["cross_fit"]) & d.ok]
    q1 = lambda v: float(np.nanpercentile(v.astype(float), 1))  # noqa: E731
    p1 = xf.groupby(["cell", "est"]).agg(fac=("t_c_fac", q1), lab=("t_c_lab", q1))
    recomputed = {k for k, r in p1.iterrows() if C.routed(k[0], r.fac, r.lab)}
    if recomputed != declared:
        raise SystemExit(f"routing.json disagrees with the units' t_c_fac and t_c_lab: only in routing.json "
                         f"{sorted(declared - recomputed)}, only in the units {sorted(recomputed - declared)}")
    return declared, R


def reading_sets(d, routed):
    """{group: [(cell, est)]} for the three cross-fitted groups and the in-sample group."""
    sets = {g: [] for g in XF_GROUPS + (IS_GROUP,)}
    for cell, est in sorted(set(zip(d.cell, d.est))):
        c = C.BY_NAME[cell]
        if c["phase"] != "A" or c["report_only"]:
            continue
        if not c["cross_fit"]:
            sets[IS_GROUP].append((cell, est))
        elif (cell, est) not in routed:
            sets[C.GROUP[est]].append((cell, est))
    return sets


# ------------------------------------------------------------------------------- arrays per reading
class Readings:
    """Per (cell, est), the arrays the rules read, so that each (b, F) is a pass over numpy arrays."""

    def __init__(self, d):
        self.a = {}
        for (cell, est), g in d.groupby(["cell", "est"], sort=True):
            self.a[(cell, est)] = {
                "rep": g["rep"].to_numpy(), "ok": g["ok"].to_numpy(), "c_lab": g["c_lab"].to_numpy(),
                "c_fac": g["c_fac"].to_numpy(), "clustered": g["clustered"].to_numpy(),
                "const": g["const_cl"].to_numpy(float), "psi": g["psi"].to_numpy(float),
                "cov": np.stack([g[f"cov{b}"].to_numpy() for b in C.BS]),
                "q": np.stack([g[f"q{b}"].to_numpy(float) for b in C.BS]),
                "mult": np.stack([((g[f"hi_b{b}"] - g[f"lo_b{b}"]) / (g["hi"] - g["lo"])).to_numpy(float)
                                  for b in C.BS])}
        self._boot = {}

    def boot(self, key, F, band, sel):
        """(r, s) per b for the band's fits sel, cached on the band and its membership."""
        a = self.a[key]
        h = sel & np.isfinite(a["q"]).all(0) & np.isfinite(a["psi"])
        sig = (key, F, band, zlib.crc32(np.flatnonzero(h).astype(np.int64).tobytes()))
        if sig not in self._boot:
            r, s = ratio_boot(a["q"][:, h], a["psi"][h], ("r1",) + key + (F, band))
            self._boot[sig] = (r, s, int(sel.sum() - h.sum()))
        return self._boot[sig]


def bands_of(a, F, drop=None):
    """{band name: mask} over a reading's supported fits at floor F (drop: fits removed by a label)."""
    c = a["c_lab"]
    sup = a["ok"] & (c >= F)
    if drop is not None:
        sup = sup & ~drop
    out = {BANDS[0]: sup & (c < 2 * F), BANDS[1]: sup & (c >= 2 * F) & (c < 4 * F), BANDS[2]: sup & (c >= 4 * F),
           NEAR: sup & (c < 4 * F / 3)}
    if a["clustered"].any():
        out[LOWFAC] = sup & (a["c_fac"] < F)
    return sup, out


def evaluate(R, sets, groups, b, F, drops=None):
    """Rules 1' and 2' on `groups` at (b, F). drops: {(cell, est): mask} of fits removed (twin label)."""
    drops = drops or {}
    tests, bandrows, pooled, nf = [], [], {}, {}
    cells = []
    for g in groups:
        for key in sets[g]:
            a = R.a[key]
            sup, bands = bands_of(a, F, drops.get(key))
            cov = a["cov"][b]
            cells.append({"cell": key[0], "est": key[1], "group": g, "n": int(sup.sum()), "x": int(cov[sup].sum())})
            for name, sel in bands.items():
                n = int(sel.sum())
                if n == 0:
                    continue
                x = int(cov[sel].sum())
                row = {"cell": key[0], "est": key[1], "group": g, "band": name, "n": n, "x": x}
                if name in BANDS:
                    p = pooled.setdefault(g, {bd: [0, 0] for bd in BANDS}); p[name][0] += x; p[name][1] += n
                if name == NEAR:
                    p = nf.setdefault(g, [0, 0]); p[0] += x; p[1] += n
                if n >= BAND_MIN:
                    r, s, no_q = R.boot(key, F, name, sel)
                    p_cov = float(binom.cdf(x, n, TAU))
                    p_se = float(norm.cdf((r[b] - RATIO_BAR) / s[b])) if s[b] > 0 else float("nan")
                    if not np.isfinite(p_se):
                        p_se = 0.0                 # a degenerate ratio is read as a rejection, not skipped
                    row.update(p_cov=p_cov, r=float(r[b]), r_sd=float(s[b]), p_se=p_se, no_q=no_q,
                               p_file=float(binom.cdf(x, n, POOL_NULL)))
                    tests += [(p_cov, key, name, "coverage"), (p_se, key, name, "SE ratio")]
                bandrows.append(row)
    m = len(tests)
    rej = [tests[j] for j in holm([t[0] for t in tests])] if m else []
    # rule 2': merged pooled bands per group, one Holm family over every group's bands
    rule2, fam = {}, []
    for g in groups:
        p = pooled.get(g, {bd: [0, 0] for bd in BANDS})
        merged, carry = [], None
        for bd in reversed(BANDS):                          # top band first
            x, n = p[bd]
            names = [bd]
            if carry is not None:
                x += carry[0]; n += carry[1]; names = [bd] + carry[2]
            if n < POOL_MIN:
                carry = (x, n, names)
            else:
                merged.append([x, n, names]); carry = None
        if carry is not None and merged:
            merged[-1][0] += carry[0]; merged[-1][1] += carry[1]; merged[-1][2] += carry[2]
        res = {"bands": [], "status": "unresolved" if not merged else "pass"}
        for x, n, names in merged:
            lo = cp_lo(x, n)
            res["bands"].append({"bands": names, "x": x, "n": n, "point": x / n, "cp_lo": lo})
            fam.append((float(binom.cdf(x, n, POOL_NULL)), g, tuple(names)))
            if lo < CP_BAR:
                res["status"] = "fail"
        x, n = nf.get(g, (0, 0))
        res["near"] = {"x": x, "n": n, "point": x / n if n else float("nan"), "cp_lo": cp_lo(x, n) if n else float("nan"),
                       "tested": n >= NF_POOL_MIN}
        if n >= NF_POOL_MIN and cp_lo(x, n) < CP_BAR:
            res["status"] = "fail"
        rule2[g] = res
    rej2 = [fam[j] for j in holm([f[0] for f in fam])] if fam else []
    for _, g, _ in rej2:
        rule2[g]["status"] = "fail"
    fail = bool(rej) or any(v["status"] == "fail" for v in rule2.values())
    unresolved = [g for g, v in rule2.items() if v["status"] == "unresolved"]
    return {"b": b, "F": F, "m": m, "min_p": min(t[0] for t in tests) if m else None, "rule1_rejected": rej,
            "rule2": rule2, "rule2_rejected": rej2, "unresolved": unresolved, "bands": bandrows, "cells": cells,
            "outcome": "fail" if fail else "unresolved" if unresolved else "pass"}


def rule3(R, b, F):
    """(a) the controls' label share; (b) iid_equal100_noid's width multiplier; (c) the clustered controls'.

    3' (a) reads, per estimand, the law average of the share of unerrored fits with c_lab >= F: the
    iid law's share over iid_equal100 and iid_equal100_noid pooled, and ct_equal100's, averaged with
    equal weight (pre-launch amendment of the declaration; plan 6b.5). The per-cell shares are
    reported in ``cell_share``."""
    cell_share = {}
    for cell in C.CONTROLS_3A:
        for est in C.BY_NAME[cell]["estimands"]:
            x = R.a.get((cell, est))
            cell_share[(cell, est)] = float((x["c_lab"][x["ok"]] >= F).mean()) if x is not None and x["ok"].any() else None
    a_share = {}
    for est in sorted({e for law in C.LAWS_3A for cell in law for e in C.BY_NAME[cell]["estimands"]}):
        per_law = []
        for law in C.LAWS_3A:
            xs = [R.a.get((cell, est)) for cell in law]
            if any(x is None for x in xs):
                per_law = None
                break
            lab = np.concatenate([x["c_lab"][x["ok"]] for x in xs])
            if not lab.size:
                per_law = None
                break
            per_law.append(float((lab >= F).mean()))
        a_share[est] = float(np.mean(per_law)) if per_law else None
    fail_a = [k for k, v in a_share.items() if v is None or v < CONTROL_SHARE]
    mm = np.concatenate([R.a[(C.CONTROL_3B, e)]["mult"][b][R.a[(C.CONTROL_3B, e)]["ok"]]
                         for e in C.BY_NAME[C.CONTROL_3B]["estimands"] if (C.CONTROL_3B, e) in R.a])
    mm = mm[np.isfinite(mm)]
    med, p90 = (float(np.median(mm)), float(np.quantile(mm, 0.9))) if mm.size else (float("nan"), float("nan"))
    fail_b = not (med <= MULT_MEDIAN and p90 <= MULT_P90)
    c = {}
    for cell in C.CONTROLS_CL:
        for est in C.BY_NAME[cell]["estimands"]:
            x = R.a.get((cell, est))
            if x is not None:
                v = x["mult"][b][x["ok"] & np.isfinite(x["mult"][b])]
                c[(cell, est)] = (float(np.median(v)), float(np.quantile(v, 0.9))) if v.size else None
    return {"share": a_share, "cell_share": cell_share, "fail_a": fail_a, "median": med, "p90": p90, "fail_b": fail_b, "clustered": c,
            "fail": bool(fail_a) or fail_b}


def grid(R, sets):
    out = {}
    for b in C.BS:
        for F in C.FS:
            e = evaluate(R, sets, XF_GROUPS, b, F)
            r3 = rule3(R, b, F)
            e["rule3"] = r3
            if r3["fail"]:
                e["outcome"] = "fail"
            out[(b, F)] = e
    return out


def select(G):
    """The first (b, F), b then F, whose outcome is not fail; None if every candidate fails."""
    for b in C.BS:
        for F in C.FS:
            if G[(b, F)]["outcome"] != "fail":
                return b, F
    return None


def rule4(R, ev, sets, groups, b, F, drops=None):
    """Filed at (b, F): gated cell-estimands with CP99 lower end < 0.92 over their supported fits, and
    rule 1' bands with point coverage < 0.92 that Holm at 0.05 rejects for H0: coverage >= 0.95."""
    cells = [c for c in ev["cells"] if c["n"] and cp_lo(c["x"], c["n"]) < CP_BAR]
    bands = [r for r in ev["bands"] if "p_file" in r]
    rej = holm([r["p_file"] for r in bands], ALPHA_FILE) if bands else []
    filed = [bands[j] for j in rej if bands[j]["x"] / bands[j]["n"] < CP_BAR]
    return cells, filed


def twin(d, b, F, drops=None):
    """The twin test at (b, F) on the cross-fitted D3-law cells."""
    s = d[d.cell.isin(C.TWIN_STRATUM) & d.ok & (d.c_lab >= F) & (d.c_fac < F)]
    tw = [c["name"] for c in C.D3CELLS if c["cross_fit"] and c["name"].endswith("_noid")]
    t = d[d.cell.isin(tw) & d.ok & (d.c_lab >= F)]
    cov = f"cov{b}"
    xs, ns, xt, nt, info = twin_keys(s.assign(cov=s[cov]), t.assign(cov=t[cov]), F)
    if not len(ns):
        return {"d": float("nan"), "se": float("nan"), "ub": float("nan"), "trigger": False, **info}
    dd, se, ub = twin_stat(xs, ns, xt, nt)
    return {"d": dd, "se": se, "ub": ub, "trigger": bool(ub < 0), **info}


def twin_drops(R, F):
    return {k: twin_label(a["clustered"], a["c_lab"], a["c_fac"], a["const"], F) & a["ok"]
            for k, a in R.a.items() if a["clustered"].any()}


def f_is(R, sets, b, F):
    """F_is: the smallest rung r of {F, 2F, 4F, 8F, 16F} at which the in-sample group, restricted to
    c_lab >= r, passes rules 1' and 2' (bands read on the rung as the floor)."""
    evs = {}
    for k in RUNGS:
        r = k * F
        evs[r] = evaluate(R, sets, (IS_GROUP,), b, r)
        if evs[r]["outcome"] == "pass":
            return r, evs
    return None, evs


# ------------------------------------------------------------------------------- reports
def _print_eval(e, label=""):
    fmt = lambda x: "n/a" if x is None else f"{x:.2e}"  # noqa: E731
    r2 = []
    for g, v in e["rule2"].items():
        bs = ", ".join(f"{'+'.join(x['bands'])} n {x['n']} cov {x['point']:.4f} CP {x['cp_lo']:.4f}" for x in v["bands"])
        nf = v["near"]
        r2.append(f"{g} {v['status']} [{bs}] near n {nf['n']} cov {nf['point']:.4f} "
                  f"CP {nf['cp_lo']:.4f}{'' if nf['tested'] else ' (reported)'}")
    r3 = e.get("rule3")
    s3 = ("; 3'(a) law-average share " + ", ".join(f"{k} n/a" if v is None else f"{k} {v:.4f}" for k, v in r3["share"].items())
          + f" fail {r3['fail_a']} (per cell: " + ", ".join(f"{c} {e} {'n/a' if v is None else f'{v:.4f}'}"
                                                           for (c, e), v in r3["cell_share"].items()) + "); "
          f"3'(b) median {r3['median']:.4f} p90 {r3['p90']:.4f}{' FAIL' if r3['fail_b'] else ''}") if r3 else ""
    print(f"  {label}b={e['b']} F={e['F']}: {e['outcome'].upper()}; rule 1': m {e['m']}, min p {fmt(e['min_p'])} "
          f"vs {fmt(ALPHA / e['m'] if e['m'] else None)}, Holm rejects {len(e['rule1_rejected'])}; "
          f"rule 2' Holm rejects {len(e['rule2_rejected'])}{s3}")
    for x in r2:
        print(f"      rule 2': {x}")
    for p, key, band, what in e["rule1_rejected"]:
        print(f"      rule 1' rejected: {key[0]} {key[1]} {band} {what} p {p:.2e}")


def _band_table(e):
    print("| cell | estimand | band | n | coverage | p cov | SE ratio | sd | p SE | no SE |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in e["bands"]:
        extra = (f"{r['p_cov']:.2e} | {r['r']:.3f} | {r['r_sd']:.3f} | {r['p_se']:.2e} | {r['no_q']}"
                 if "p_cov" in r else "- | - | - | - | -")
        print(f"| {r['cell']} | {r['est']} | {r['band']} | {r['n']} | {r['x'] / r['n']:.4f} | {extra} |")


def _print_rule4(cells, filed, label):
    print(f"\nRule 4' at {label}: {len(cells)} cell-estimands and {len(filed)} bands filed (blocker severity):")
    for c in cells:
        print(f"  FILE cell {c['cell']} {c['est']}: n {c['n']} cov {c['x'] / c['n']:.4f} CP {cp_lo(c['x'], c['n']):.4f}")
    for r in filed:
        print(f"  FILE band {r['cell']} {r['est']} {r['band']}: n {r['n']} cov {r['x'] / r['n']:.4f} p {r['p_file']:.2e}")


def rule5(d, routed, b, F):
    rows = []
    for cell, est in sorted(routed):
        s = d[(d.cell == cell) & (d.est == est) & d.ok & (d.c_lab >= F)]
        n, x = len(s), int(s[f"cov{b}"].sum())
        if n:
            rows.append((cell, est, n, x / n, cp_lo(x, n), float(s["xcov0"].mean()),
                         float(min(s["t_c_fac"].quantile(0.01), s["t_c_lab"].quantile(0.01)))))
    return rows


def report_cell(d, cell, est, b, F):
    s = d[(d.cell == cell) & (d.est == est) & d.ok]
    sup = s[s.c_lab >= F]
    n, x = len(sup), int(sup[f"cov{b}"].sum())
    h = sup[[f"q{b}", "psi"]].dropna()
    r = h[f"q{b}"].mean() / h["psi"].std(ddof=1) if len(h) > 2 else float("nan")
    return (f"{cell:18s} {est:6s} fits {len(s):5d} supported {n:5d} cov {x / n if n else float('nan'):.4f} "
            f"CP {cp_lo(x, n) if n else float('nan'):.4f} shipped cov {sup['xcov0'].mean() if n else float('nan'):.4f} "
            f"SE ratio {r:.3f} c_lab median {s['c_lab'].median():.1f}")


def sl_medians(sl, smoke):
    """{lo: median vs_a1} over the pre-pilot rungs: D3's (lo 0.03-0.07) and D5's (0.015, 0.02)."""
    med = {}
    fs = sorted(glob.glob(os.path.join(D3_SLPRE, "SLpre_*", "*.csv.gz")))
    if len(fs) != 4:
        raise SystemExit(f"the D3 SL pre-pilot units under {D3_SLPRE}: found {len(fs)} files, want 4")
    d3 = pd.concat(map(pd.read_csv, fs), ignore_index=True)
    d3 = d3[d3.err.isna() | (d3.err.astype(str) == "")]
    for cell, g in d3[d3.est == "ey1"].groupby("cell"):
        med[float(cell.split("_L")[1].split("_")[0])] = float(g["vs_a1"].median())
    pre = sl[sl.cell.str.startswith("SLpre_") & sl.ok & (sl.est == "ey1")]
    for cell, g in pre.groupby("cell"):
        med[float(cell.split("_L")[1].split("_")[0])] = float(g["vs_a1"].median())
    if not smoke and len(med) != 6:
        raise SystemExit(f"pre-pilot medians {med}: want six rungs")
    return dict(sorted(med.items()))


def calibration_choice(F, med):
    target = 1.5 * F
    lo = min(med, key=lambda k: (abs(med[k] - target), k))
    return lo, target


# ------------------------------------------------------------------------------- the whole reading
def read_all(d, routed, R=None, quiet=False):
    """Selection, twin test, F_is and rule 6'. Returns a dict; prints the readings unless quiet."""
    R = R or Readings(d)
    sets = reading_sets(d, routed)
    G = grid(R, sets)
    sel = select(G)
    out = {"G": G, "sel": sel, "sets": sets, "R": R, "review": []}
    if sel is None:
        out["review"].append("no (b, F) passes on the cross-fitted groups")
        return out
    b, F = sel
    e = G[sel]
    if e["unresolved"]:
        out["review"].append(f"the selected (b, F) has unresolved groups {e['unresolved']}")
    if b == C.BS[-1]:
        out["review"].append("the selection is at the top of the b grid (b = 4)")
    out["rule4"] = rule4(R, e, sets, XF_GROUPS, b, F)
    tw = twin(d, b, F)
    out["twin"] = tw
    if tw["trigger"]:
        drops = twin_drops(R, F)
        e2 = evaluate(R, sets, XF_GROUPS, b, F, drops)
        out["twin_reread"] = e2
        out["rule4_twin"] = rule4(R, e2, sets, XF_GROUPS, b, F, drops)
        lost = {}
        for cell in C.CONTROLS_CL + C.TWIN_STRATUM:
            for est in C.BY_NAME[cell]["estimands"]:
                a = R.a.get((cell, est))
                if a is not None:
                    sup = a["ok"] & (a["c_lab"] >= F)
                    lost[(cell, est)] = float(drops[(cell, est)][sup].mean()) if sup.any() else float("nan")
        out["twin_lost"] = lost
        if e2["outcome"] != "pass":
            out["review"].append(f"the twin test triggers and the re-read rules 1'/2' read {e2['outcome']}")
    fis, evs = f_is(R, sets, b, F)
    out["F_is"], out["F_is_evals"] = fis, evs
    if fis is None:
        top = evs[RUNGS[-1] * F]
        if top["rule2"][IS_GROUP]["status"] == "unresolved":
            out["review"].append("the in-sample top band [16F, inf) is unresolved and no rung passes")
        else:
            out["F_is_label_all"] = True
    else:
        out["rule4_is"] = rule4(R, evs[fis], sets, (IS_GROUP,), b, fis)
    return out


def cmd_select(a):
    raw, key, prov = load(a.units, "A", a.smoke)
    d = prepare(raw)
    sm = "  (SMOKE: partial, not a selection)" if a.smoke else ""
    print(f"D5 selection, key {key}, provenance {prov}{sm}")
    sl = None
    try:
        sl = prepare(load(a.units, "SL", a.smoke)[0])
    except SystemExit as ex:
        if not a.smoke:
            raise
        print(f"(smoke) phase SL not read: {ex}")
    nerr = int((d.groupby(["cell", "rep"])["err"].first() != "").sum())
    print(f"errored replicates: {nerr}")
    for f in error_flags(d):
        print("  DIAGNOSE BEFORE SELECTION (error rate above 0.5%):", f)
    routed, Rj = routing(d, key, a.units)
    print(f"routing.json: {len(Rj['readings'])} cross-fitted readings, {len(routed)} routed; agrees with the units")
    o = read_all(d, routed)
    sets, G, sel = o["sets"], o["G"], o["sel"]
    print("readings: " + ", ".join(f"{g} {len(v)}" for g, v in sets.items()))
    print("\nThe grid (selection on the three cross-fitted groups):")
    for k in G:
        _print_eval(G[k])
    print(f"\nSELECTED: {'none' if sel is None else f'b = {sel[0]}, F = {sel[1]}'}")
    if sel is None:
        print("RULE 6': " + "; ".join(o["review"]))
        return o
    b, F = sel
    e = G[sel]
    print(f"\nRule 3' (c), clustered controls' width multiplier at b = {b} (median / p90; reported):")
    for k, v in e["rule3"]["clustered"].items():
        print(f"  {k[0]} {k[1]}: " + ("n/a" if v is None else f"{v[0]:.3f} / {v[1]:.3f}"))
    print(f"\nRule 1' bands at b = {b}, F = {F}:")
    _band_table(e)
    _print_rule4(*o["rule4"], f"b = {b}, F = {F}")
    tw = o["twin"]
    print(f"\nTwin test at b = {b}, F = {F}: d {tw['d']:+.5f} se {tw['se']:.5f} upper bound {tw['ub']:+.5f} -> "
          f"{'TRIGGERS' if tw['trigger'] else 'no trigger'}; keys {tw['keys']}, matched {tw['matched']} of {tw['stratum']}")
    if tw["trigger"]:
        print("  response: clustered fits with c_fac < F and treatment varying within clusters labelled; re-read:")
        _print_eval(o["twin_reread"], "re-read ")
        _print_rule4(*o["rule4_twin"], f"b = {b}, F = {F} after the twin label")
        for k, v in o["twin_lost"].items():
            print(f"  share of supported fits labelled: {k[0]} {k[1]} {v:.3f}")
    print(f"\nIn-sample floor F_is at b = {b}:")
    for r, ev in o["F_is_evals"].items():
        _print_eval(ev, f"rung {r}: ")
    if o["F_is"] is not None:
        print(f"F_is = {o['F_is']}")
        _print_rule4(*o["rule4_is"], f"b = {b}, in-sample rung {o['F_is']}")
    elif o.get("F_is_label_all"):
        print("F_is: no rung passes and the top band is resolved: every in-sample IPW point fit is labelled")
    print("\nRule 5, routed readings (corrected interval at the selection, supported fits; at R = 2000 a CP99 "
          "lower end under 0.92 is a separate finding):")
    for cell, est, n, cov, lo, shipped, p1 in rule5(d, routed, b, F):
        print(f"  {cell:16s} {est:16s} n {n:5d} cov {cov:.4f} CP {lo:.4f} shipped {shipped:.4f} min p1 t_c_fac, t_c_lab {p1:7.1f}"
              + ("  ** SEPARATE FINDING" if lo < CP_BAR else ""))
    print("Rule 5, residual families of 6b.4 (at the selection):")
    for cell, est in RESIDUAL:
        if cell in C.BY_NAME:
            Fr = (o["F_is"] or F) if not C.BY_NAME[cell]["cross_fit"] else F
            print("  " + report_cell(d, cell, est, b, Fr))
    print("\nReport-only cells:")
    for c in C.C1:
        if c["report_only"]:
            for est in c["estimands"]:
                print("  " + report_cell(d, c["name"], est, b, F))
    if sl is not None:
        for est in C.BY_NAME["SL_S0.01_4"]["estimands"]:
            print("  " + report_cell(sl, "SL_S0.01_4", est, b, F))
        lit = d[d.ok & (d.c_lab >= F)]
        xc = (lit[f"xlo_b{b}"] <= lit.truth) & (lit.truth <= lit[f"xhi_b{b}"])
        print(f"  literal 6b.7 variant (reference_df on every estimate; R1): supported cov {xc.mean():.4f} "
              f"vs emulated {lit[f'cov{b}'].mean():.4f}, missing {lit[f'xlo_b{b}'].isna().mean():.4f}")
    print("\nRULE 6': " + ("; ".join(o["review"]) if o["review"] else "no condition holds"))
    return o


def cmd_calibration(a):
    raw, key, _ = load(a.units, "A", a.smoke)
    d = prepare(raw)
    routed, _ = routing(d, key, a.units)
    o = read_all(d, routed, quiet=True)
    sl = prepare(load(a.units, "SL", a.smoke)[0])
    if o["sel"] is None or o["review"]:
        if not (a.smoke and a.assume):
            raise SystemExit(f"selection {o['sel']}, rule 6': {o['review']}: no calibration cell")
    b, F = (a.assume if a.smoke and a.assume else o["sel"])
    med = sl_medians(sl, a.smoke)
    lo, target = calibration_choice(F, med)
    print(f"b_sel {b}, F_sel {F}; target vs median 1.5 F = {target}; pre-pilot medians {med}; calibration lo {lo}")
    doc = {"lo": lo, "b_sel": b, "F_sel": F, "target": target, "medians": med, "phase_A_key": key}
    if a.smoke:
        print("(smoke) calibration.json not written:", json.dumps(doc))
        return
    with open(os.path.join(HERE, "calibration.json"), "w") as fh:
        json.dump(doc, fh, indent=1)
    print("wrote calibration.json: commit it; that commit is RUN_B (runner-brief.md, phase B)")


def cmd_calibrate(a):
    path = os.path.join(HERE, "calibration.json")
    if not os.path.exists(path):
        raise SystemExit("no calibration.json: run `d5_select.py calibration` and commit it (that commit is RUN_B)")
    with open(path) as fh:
        cal = json.load(fh)
    raw, keyA, _ = load(a.units, "A", a.smoke)
    d = prepare(raw)
    routed, _ = routing(d, keyA, a.units)
    o = read_all(d, routed, quiet=True)
    if not a.smoke and (o["sel"] is None or list(o["sel"]) != [cal["b_sel"], cal["F_sel"]]):
        raise SystemExit(f"calibration.json records b {cal['b_sel']}, F {cal['F_sel']}; the units select {o['sel']}")
    b, F = cal["b_sel"], cal["F_sel"]
    rawB, key, prov = load(a.units, "B", a.smoke)
    s = prepare(rawB)
    s = s[(s.cell == "SLcal_noid") & s.ok]
    print(f"calibration cell, key {key}, lo {cal['lo']}, b {b}, F {F}; provenance {prov}")
    flags = []
    for est in ("ate", "ey1"):
        g = s[(s.est == est) & (s.c_lab >= F)]
        n, x = len(g), int(g[f"cov{b}"].sum())
        h = g[[f"q{b}", "psi"]].dropna()
        r, sd = ratio_boot(h[f"q{b}"].to_numpy()[None, :], h["psi"].to_numpy(), ("calibrate", est))
        up_ratio = float(r[0] + 2.576 * sd[0])
        up, lo = cp_hi(x, n), cp_lo(x, n)
        f_cov, f_ratio = up < 0.95, up_ratio < RATIO_BAR
        flags += [f"{est} coverage"] * f_cov + [f"{est} SE ratio"] * f_ratio
        print(f"  {est}: supported {n} of {int((s.est == est).sum())}; cov {x / n:.4f} CP upper {up:.4f}"
              f"{' FLAG' if f_cov else ''}, lower {lo:.4f}{' (over-coverage, reported)' if lo > 0.95 else ''}; "
              f"SE ratio {r[0]:.3f} upper {up_ratio:.3f}{' FLAG' if f_ratio else ''}")
    if not flags:
        print(f"no flag: b = {b} stands"); return
    nb = b + 1
    print(f"flags {flags}: b raised to {nb}; the C=1 rules re-read at b = {nb}, F = {F}:")
    if nb > C.BS[-1] or nb == C.BS[-1]:
        print("RULE 6': the raised b is the top of the grid")
    if nb <= C.BS[-1]:
        R, sets = o["R"], o["sets"]
        e = evaluate(R, sets, XF_GROUPS, nb, F); e["rule3"] = rule3(R, nb, F)
        if e["rule3"]["fail"]:
            e["outcome"] = "fail"
        _print_eval(e)
        _print_rule4(*rule4(R, e, sets, XF_GROUPS, nb, F), f"b = {nb}, F = {F}")
        tw = twin(d, nb, F)
        print(f"  twin test at b = {nb}: ub {tw['ub']:+.5f} {'TRIGGERS' if tw['trigger'] else 'no trigger'}")
        if e["outcome"] != "pass":
            print(f"RULE 6': the C=1 rules read {e['outcome']} at the raised b")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("select", "calibration", "calibrate"))
    p.add_argument("--units", default=os.path.join(HERE, "result", "units"))
    p.add_argument("--smoke", metavar="KEY", help="read a smoke key: partial, no completeness or provenance checks")
    p.add_argument("--assume", type=int, nargs=2, metavar=("B", "F"),
                   help="calibration with --smoke only: take this (b, F) in place of the selection")
    a = p.parse_args(argv)
    if a.assume and not (a.smoke and a.cmd == "calibration"):
        p.error("--assume is for `calibration --smoke` only")
    {"select": cmd_select, "calibration": cmd_calibration, "calibrate": cmd_calibrate}[a.cmd](a)


if __name__ == "__main__":
    main()
