"""X151-F5 D6: the selection, written before the run (declaration.md, "Rules").

  python d6_select.py select [--units DIR] [--smoke KEY] [--boot B]

The unit files are read from DIR/<key>/ (DIR defaults to result/units/ beside this file). Without
--smoke the key is "<RUN[:10]>_<cleverly[:10]>", RUN read from runner-brief.md; every declared
unit must be present, no other unit file may be, no (cell, rep, estimand) may repeat, and every row
must carry RUN, d6.CLEVERLY_COMMIT and the seed name x151-f5-d6. --smoke KEY reads a partial key
and checks none of that; its output is not a selection.

Per arm k of `d6cells.ARMS`, in the order A0, A1, A2, A3, T (design review findings A to C):

- Supported: an unerrored fit with c_lab >= F (F = 20). Under arm T the fits it newly labels
  (lab_T and not lab_A0) leave the supported set (`drops`). Coverage: the truth inside
  [lo_k, hi_k]; a missing interval is not covered. The stratum: a gated cell's supported fits with
  c_fac < F (D5's band "c_fac<F").
- Rule 1 (gated on the stratum): per gated cell-estimand (the 12 clustered cells and the two
  clustered controls), the c_fac < F band; a band of >= 200 fits gives binom.cdf(x, n, 0.935) and
  Phi((r - 0.94) / s) for the SE ratio r; Holm at 0.01 over all of them.
- Rule 2 (gated on the stratum): per group (contrast, arm mean, ATT) the pooled c_fac < F band of
  the gated cells. A pooled band of >= 400 fits is tested: Holm at 0.01 over the groups'
  binom.cdf(x, n, 0.95), and its CP99 lower end >= 0.92. A smaller pooled band is "small": reported,
  not tested, and it does not block (the ATT group's stratum holds about 100 fits).
- The guard (no new rejection outside the stratum): D5's full rules 1' and 2' (every band, every
  merged pooled band, the near-floor band) are evaluated for the arm and for A0. Every rejection
  of the full rules other than a c_fac < F band of rule 1 (`outside`) must also be a rejection of
  A0's full rules on the same band. A1 to A3 only widen and keep A0's fits, so they cannot add one;
  only T's change of composition can. The full rules are otherwise report-only, and A0's outside
  rejections are filed under rule 4' (they belong to D5's rule, not to an arm).
- Rule 3 (per-law twin): for each of the 34 (law, estimand) pairs, the stratum (the `_id` cell's
  supported fits with c_fac < F, const_cl == 0, not dropped) against the twin (the `_noid` cell's
  supported fits), the twin weighted to the stratum's c_lab bins (D5's `twin_stat`); p =
  Phi((d + delta) / se) for H0: d >= -delta, delta = 0.95 - 0.935 = 0.015 (E4's own tolerance,
  `TWIN_MARGIN`); p = 1 where the stratum is empty; Holm at 0.01 over the 34. D5's pooled twin
  statistic is reported, not gated.
- Rule 4 (controls): of each clustered control estimand's A0-supported fits, the share still
  supported under arm k is >= 0.99.
- Pass: rules 1-4 and the guard pass. Selection: the first arm that passes. A0 passing means D5's
  finding A did not replicate on the fresh stream and nothing ships; A1, A2 or A3 ships its
  CLUSTER_ARM_ALLOWANCE (kappa, kappa, 4) and CLUSTER_ARM_TRANSFER (True, False, False); T ships
  CLUSTER_ARM_LABEL = True. No arm passing is rule 6': nothing ships, the plan returns to review and
  D6 is not rerun. D5's filing rule (rule 4') is reported at the selected arm, or at A0, on the
  full rules.

Defects, not outcomes (SystemExit, `checks`): any unit row with a recorded parity violation
(d6.py); an arm that differs from A0 on an unclustered cell or on ct_equal100; T's new label not
equal to the twin label of the supported fits.
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys
import zlib

import numpy as np
import pandas as pd
from scipy.stats import binom, norm

HERE = os.path.dirname(os.path.abspath(__file__))
D5DIR = os.path.join(HERE, "..", "d5")
sys.path.insert(0, HERE)
sys.path.insert(1, D5DIR)
import d5_select as D5S  # noqa: E402  (D5's rules 1' and 2', twin statistic, Holm, CP)
import d6cells as C  # noqa: E402

CLEVERLY_COMMIT = "f07a51ada96ca81643c2143b54adefa3911c97af"   # d6.CLEVERLY_COMMIT (no library import here)
SEED_NAME = "x151-f5-d6"
SELECT_SEED = "x151-f5-d6-select"
F = C.F
ALPHA = D5S.ALPHA
CONTROL_SHARE = 0.99
B_BOOT = 2000
TWIN_MARGIN = D5S.POOL_NULL - D5S.TAU   # rule 3's delta: E4's tolerance, 0.95 - 0.935 = 0.015
LOWFAC = D5S.LOWFAC                     # the stratum band, "c_fac<F"
WIDE_CONTROLS = ("ct_equal100",)        # treatment constant within its clusters: every arm is A0
COLS = re.compile(r"^(cell|rep|est|truth|psi|err|clustered|c_lab|c_fac|r_fac|varies|const_cl|d5_c_lab|d5_c_fac|"
                  r"(lo|hi|df|mult|allow|lab)_[A-Z0-9]+|par_ship|par_lit|viol|plans_commit|cleverly_commit|seed_name)$")


# ------------------------------------------------------------------------------- loading
def run_pin():
    with open(os.path.join(HERE, "runner-brief.md")) as fh:
        m = re.search(r"^RUN=([0-9a-f]{40})\b", fh.read(), re.M)
    return m.group(1) if m else None


def load(units_dir, smoke_key=None):
    if smoke_key:
        key, run = smoke_key, None
    else:
        run = run_pin()
        if run is None:
            raise SystemExit("runner-brief.md records no RUN commit")
        key = f"{run[:10]}_{CLEVERLY_COMMIT[:10]}"
    base = os.path.join(units_dir, key)
    frames, missing = [], []
    for c in C.CELLS:
        want = [f"{a:05d}-{min(c['R'], a + c['unit']):05d}.csv.gz" for a in range(0, c["R"], c["unit"])]
        have = sorted(os.path.basename(f) for f in glob.glob(os.path.join(base, c["name"], "*.csv.gz")))
        if not smoke_key:
            missing += [f"{c['name']}/{u}" for u in want if u not in have]
            extra = [u for u in have if u not in want]
            if extra:
                raise SystemExit(f"unexpected unit files under {base}/{c['name']}: {extra}")
        frames += [pd.read_csv(os.path.join(base, c["name"], u), usecols=lambda k: bool(COLS.match(k)))
                   for u in have]
    if missing:
        raise SystemExit(f"{len(missing)} declared units missing under {base}, e.g. {missing[:5]}")
    if not frames:
        raise SystemExit(f"no unit files under {base}")
    d = pd.concat(frames, ignore_index=True)
    if d.duplicated(["cell", "rep", "est"]).any():
        raise SystemExit("duplicate (cell, rep, estimand) rows")
    prov = sorted(set(zip(d.plans_commit, d.cleverly_commit, d.seed_name)))
    if not smoke_key and prov != [(run, CLEVERLY_COMMIT, SEED_NAME)]:
        raise SystemExit(f"unit provenance {prov} is not ({run}, {CLEVERLY_COMMIT}, {SEED_NAME})")
    return d, key, prov


def prepare(d):
    """Coverage, effective SE and width ratio per arm; errored fits never read supported."""
    d = d.copy()
    d["err"] = d["err"].astype(object).fillna("").astype(str)
    d["viol"] = d["viol"].astype(object).fillna("").astype(str) if "viol" in d else ""
    d["ok"] = d["err"] == ""
    for col in ("c_lab", "c_fac"):
        d[col] = d[col].astype(float).where(d["ok"]).fillna(-np.inf)
    d["clustered"] = d["clustered"].fillna(0).astype(bool)
    d["const_cl"] = d["const_cl"].astype(float)
    w0 = d["hi_A0"] - d["lo_A0"]
    for k in C.ARM_NAMES:
        lo, hi = d[f"lo_{k}"], d[f"hi_{k}"]
        d[f"cov_{k}"] = d["ok"] & (lo <= d["truth"]) & (d["truth"] <= hi)
        d[f"q_{k}"] = (hi - lo) / 2.0 / D5S.tq(d[f"df_{k}"].to_numpy())
        d[f"w_{k}"] = (hi - lo) / w0
        d[f"lab_{k}"] = d[f"lab_{k}"].fillna(0).astype(bool) & d["ok"]
    d["drop_T"] = d[f"lab_{C.LABEL_ARM}"] & ~d["lab_A0"]
    return d


def checks(d):
    """The defects that stop the selection (module docstring)."""
    bad = d[d["viol"] != ""]
    if len(bad):
        raise SystemExit(f"{len(bad)} unit rows record a parity violation, e.g. {bad.viol.iloc[0]!r}")
    same = d[~d["clustered"] | d.cell.isin(WIDE_CONTROLS)]
    for k in C.ARM_NAMES[1:]:
        for c in ("lo", "hi"):
            a, b = same[f"{c}_{k}"].to_numpy(float), same[f"{c}_A0"].to_numpy(float)
            if not np.array_equal(a, b, equal_nan=True):
                raise SystemExit(f"arm {k} differs from A0 on an unclustered or constant-treatment cell")
        if not (same[f"lab_{k}"] == same["lab_A0"]).all():
            raise SystemExit(f"arm {k}'s label differs from A0's on an unclustered or constant-treatment cell")
    tl = np.asarray(D5S.twin_label(d.clustered, d.c_lab, d.c_fac, d.const_cl, F) & d.ok.to_numpy())
    rec = d["drop_T"].to_numpy()
    if (rec & ~tl).any():
        raise SystemExit(f"arm T labels {int((rec & ~tl).sum())} rows outside the twin label")
    # A fit whose estimate already carries a withheld-precedent status (few_cluster_plugin on
    # mix6_id) keeps that status under T, so lab_T cannot show the sparse-arm label there
    # (`_labelled`'s precedence). Those rows are the only allowed gap, counted and reported;
    # `drop_T` then reads the label condition itself (post-run fix, result/select-note.md).
    gap = tl & ~rec
    if gap.any():
        print(f"T: {int(gap.sum())} twin-label rows pre-empted by another status "
              f"{sorted(set(zip(d.cell[gap], d.est[gap], d.rep[gap])))}; drop_T reads the label condition")
        d["drop_T"] = tl


# ------------------------------------------------------------------------------- arrays per reading
def ratio_boot(q, psi, seed_parts, B):
    """D5's `ratio_boot` on D6's select seed: r = mean(q) / sd(psi) per arm and its bootstrap sd."""
    q = np.atleast_2d(np.asarray(q, float)); psi = np.asarray(psi, float)
    r = q.mean(1) / psi.std(ddof=1)
    ss = np.random.SeedSequence(zlib.crc32(SELECT_SEED.encode()),
                                spawn_key=tuple(zlib.crc32(str(p).encode()) for p in seed_parts))
    idx = np.random.default_rng(ss).integers(0, psi.size, (B, psi.size))
    with np.errstate(divide="ignore", invalid="ignore"):
        sdb = psi[idx].std(1, ddof=1)
        rb = np.stack([qq[idx].mean(1) / sdb for qq in q])
    return r, rb.std(1, ddof=1)


class Readings:
    """D5's `Readings` with the arms in place of b (index k of `ARM_NAMES`) and D6's resamples."""

    def __init__(self, d, B=B_BOOT):
        self.B = B
        self.a = {}
        for (cell, est), g in d.groupby(["cell", "est"], sort=True):
            self.a[(cell, est)] = {
                "rep": g["rep"].to_numpy(), "ok": g["ok"].to_numpy(), "c_lab": g["c_lab"].to_numpy(),
                "c_fac": g["c_fac"].to_numpy(), "clustered": g["clustered"].to_numpy(),
                "const": g["const_cl"].to_numpy(float), "psi": g["psi"].to_numpy(float),
                "drop": g["drop_T"].to_numpy(),
                "cov": np.stack([g[f"cov_{k}"].to_numpy() for k in C.ARM_NAMES]),
                "q": np.stack([g[f"q_{k}"].to_numpy(float) for k in C.ARM_NAMES]),
                "mult": np.stack([g[f"w_{k}"].to_numpy(float) for k in C.ARM_NAMES])}
        self._boot = {}

    def boot(self, key, F, band, sel):
        a = self.a[key]
        h = sel & np.isfinite(a["q"]).all(0) & np.isfinite(a["psi"])
        sig = (key, F, band, zlib.crc32(np.flatnonzero(h).astype(np.int64).tobytes()))
        if sig not in self._boot:
            r, s = ratio_boot(a["q"][:, h], a["psi"][h], ("r1",) + key + (F, band), self.B)
            self._boot[sig] = (r, s, int(sel.sum() - h.sum()))
        return self._boot[sig]


def gated_sets(R):
    sets = {g: [] for g in D5S.XF_GROUPS}
    for cell, est in sorted(R.a):
        if C.BY_NAME[cell]["gated"]:
            sets[C.GROUP[est]].append((cell, est))
    return sets


def drops_for(R, arm):
    if arm != C.LABEL_ARM:
        return {}
    return {k: a["drop"] for k, a in R.a.items() if a["drop"].any()}


# ------------------------------------------------------------------------------- rules 3 and 4
def twin_law_test(d, arm):
    """Rule 3: per (law, estimand) twin comparison under `arm`, H0: d >= -TWIN_MARGIN, Holm at 0.01
    over the 34 pairs."""
    cov = f"cov_{arm}"
    drop = d["drop_T"] if arm == C.LABEL_ARM else pd.Series(False, index=d.index)
    sup = d.ok & (d.c_lab >= F)
    s_all = d[d.cell.isin(C.STRATUM) & sup & (d.c_fac < F) & (d.const_cl == 0) & ~drop]
    t_all = d[d.cell.isin(C.TWINS) & sup]
    rows = []
    for law, est in C.TWIN_FAMILY:
        s = s_all[(s_all.cell == f"{law}_id") & (s_all.est == est)]
        t = t_all[(t_all.cell == f"{law}_noid") & (t_all.est == est)]
        row = {"law": law, "est": est, "n_s": len(s), "cov_s": float(s[cov].mean()) if len(s) else np.nan,
               "n_t": len(t), "cov_t": float(t[cov].mean()) if len(t) else np.nan,
               "d": np.nan, "se": np.nan, "p": 1.0, "matched": 0}
        if len(s) and len(t):
            xs, ns, xt, nt, info = D5S.twin_keys(s.assign(cov=s[cov]), t.assign(cov=t[cov]), F)
            row["matched"] = info["matched"]
            if len(ns):
                dd, se, _ = D5S.twin_stat(xs, ns, xt, nt)
                p = float(norm.cdf((dd + TWIN_MARGIN) / se)) if se > 0 else (0.0 if dd < -TWIN_MARGIN else 1.0)
                row.update(d=dd, se=se, p=p)
        rows.append(row)
    rej = D5S.holm([r["p"] for r in rows], ALPHA)
    for j, r in enumerate(rows):
        r["rejected"] = j in rej
    pooled = {"d": np.nan, "se": np.nan, "ub": np.nan}
    if len(s_all) and len(t_all):
        xs, ns, xt, nt, info = D5S.twin_keys(s_all.assign(cov=s_all[cov]), t_all.assign(cov=t_all[cov]), F)
        if len(ns):
            dd, se, ub = D5S.twin_stat(xs, ns, xt, nt)
            pooled = {"d": dd, "se": se, "ub": ub, **info}
    return {"pairs": rows, "rejected": [rows[j] for j in rej], "pooled": pooled, "fail": bool(rej)}


def control_share(R, arm):
    """Rule 4: per clustered control estimand, the share of A0-supported fits still supported."""
    out = {}
    for cell in C.CONTROLS_CL:
        for est in C.BY_NAME[cell]["estimands"]:
            a = R.a.get((cell, est))
            if a is None:
                out[(cell, est)] = None
                continue
            sup = a["ok"] & (a["c_lab"] >= F)
            kept = sup & ~a["drop"] if arm == C.LABEL_ARM else sup
            out[(cell, est)] = float(kept.sum() / sup.sum()) if sup.any() else None
    fail = [k for k, v in out.items() if v is None or v < CONTROL_SHARE]
    return {"share": out, "fail": fail}


def widths(R, arm):
    """Median and p90 width ratio to A0 over supported fits: controls and the c_fac < F stratum."""
    k = C.ARM_NAMES.index(arm)
    out = {}
    for key, a in sorted(R.a.items()):
        if not a["clustered"].any():
            continue
        sup = a["ok"] & (a["c_lab"] >= F)
        v = a["mult"][k][sup & (a["c_fac"] < F) & np.isfinite(a["mult"][k])]
        out[key] = (float(np.median(v)), float(np.quantile(v, 0.9)), int(v.size)) if v.size else None
    return out


# ------------------------------------------------------------------------------- rules 1-2 and the guard
def stratum_rules(ev):
    """Rules 1 and 2 as gated: the c_fac < F bands of D5's full evaluation `ev` (module docstring)."""
    rows = [b for b in ev["bands"] if b["band"] == LOWFAC]
    tests = []
    for b in rows:
        if "p_cov" in b:
            key = (b["cell"], b["est"])
            tests += [(b["p_cov"], key, LOWFAC, "coverage"), (b["p_se"], key, LOWFAC, "SE ratio")]
    rej1 = [tests[j] for j in D5S.holm([t[0] for t in tests], ALPHA)] if tests else []
    rule2, fam = {}, []
    for g in D5S.XF_GROUPS:
        x = sum(b["x"] for b in rows if b["group"] == g)
        n = sum(b["n"] for b in rows if b["group"] == g)
        r = {"x": x, "n": n, "point": x / n if n else float("nan"),
             "cp_lo": D5S.cp_lo(x, n) if n else float("nan"), "status": "small"}
        if n >= D5S.POOL_MIN:
            r["status"] = "fail" if r["cp_lo"] < D5S.CP_BAR else "pass"
            fam.append((float(binom.cdf(x, n, D5S.POOL_NULL)), g))
        rule2[g] = r
    rej2 = [fam[j] for j in D5S.holm([f[0] for f in fam], ALPHA)] if fam else []
    for _, g in rej2:
        rule2[g]["status"] = "fail"
    fail = bool(rej1) or any(v["status"] == "fail" for v in rule2.values())
    return {"m": len(tests), "min_p": min(t[0] for t in tests) if tests else None, "rule1_rejected": rej1,
            "rule2": rule2, "rule2_rejected": rej2, "outcome": "fail" if fail else "pass"}


def outside(ev):
    """The rejections of D5's full rules 1' and 2' in `ev` other than a c_fac < F band of rule 1."""
    out = set()
    for _, key, band, kind in ev["rule1_rejected"]:
        if band != LOWFAC:
            out.add(("rule 1", key, band, kind))
    for _, g, names in ev["rule2_rejected"]:
        out.add(("rule 2", g, tuple(names), "Holm 0.95"))
    for g, v in ev["rule2"].items():
        for b in v["bands"]:
            if b["cp_lo"] < D5S.CP_BAR:
                out.add(("rule 2", g, tuple(b["bands"]), "CP99"))
        if v["near"]["tested"] and v["near"]["cp_lo"] < D5S.CP_BAR:
            out.add(("rule 2", g, (D5S.NEAR,), "CP99 near-floor"))
    return out


# ------------------------------------------------------------------------------- the selection
def judge(d, B=B_BOOT, quiet=True):
    """Every arm's rules on a prepared frame; the selection. Returns {arm: result, "selected": ...}."""
    R = Readings(d, B)
    sets = gated_sets(R)
    out = {}
    base = None
    for k, arm in enumerate(C.ARM_NAMES):
        full = D5S.evaluate(R, sets, D5S.XF_GROUPS, k, F, drops_for(R, arm))
        own = outside(full)
        if base is None:
            base = own                                  # A0, first in ARM_NAMES
        new = sorted(own - base, key=str)
        gated = stratum_rules(full)
        tw = twin_law_test(d, arm)
        cs = control_share(R, arm)
        passed = gated["outcome"] == "pass" and not new and not tw["fail"] and not cs["fail"]
        out[arm] = {"gated": gated, "eval": full, "outside": sorted(own, key=str), "new_outside": new,
                    "twin": tw, "control": cs, "widths": widths(R, arm), "pass": passed}
    sel = next((arm for arm in C.ARM_NAMES if out[arm]["pass"]), None)
    at = sel or "A0"
    k = C.ARM_NAMES.index(at)
    out["rule4"] = (at, D5S.rule4(R, out[at]["eval"], sets, D5S.XF_GROUPS, k, F, drops_for(R, at)))
    out["rule4_outside_A0"] = out["A0"]["outside"]
    out["selected"] = sel
    out["verdict"] = verdict(sel)
    return out


def verdict(sel):
    if sel is None:
        return "rule 6': no arm passes; nothing ships, the plan returns to review, D6 is not rerun"
    if sel == "A0":
        return "A0 passes: finding A did not replicate on the fresh stream; nothing ships"
    if sel == C.LABEL_ARM:
        return "T: ship CLUSTER_ARM_LABEL = True (CLUSTER_ARM_ALLOWANCE stays 0)"
    _, allowance, transfer, _ = next(a for a in C.ARMS if a[0] == sel)
    return f"{sel}: ship CLUSTER_ARM_ALLOWANCE = {allowance:.6f}, CLUSTER_ARM_TRANSFER = {transfer}"


# ------------------------------------------------------------------------------- report
def report(d, out):
    print(f"rows {len(d)}, cells {d.cell.nunique()}, errored replicates "
          f"{int(d[~d.ok].groupby(['cell', 'rep']).ngroups)}")
    agree = d[d.ok & np.isfinite(d.d5_c_fac.astype(float))] if "d5_c_fac" in d else d.iloc[:0]
    if len(agree):
        rel = float(np.nanmax(np.abs(agree.c_fac / agree.d5_c_fac.astype(float) - 1)))
        print(f"library c_fac against D5's study count: max relative difference {rel:.2e}")
    for arm in C.ARM_NAMES:
        r = out[arm]
        ev = r["eval"]
        gt = r["gated"]
        print(f"\n== arm {arm}: {'PASS' if r['pass'] else 'fail'} (rules 1-2 on the stratum {gt['outcome']}, "
              f"new outside rejections {len(r['new_outside'])}, twin {'fail' if r['twin']['fail'] else 'pass'}, "
              f"controls {'fail' if r['control']['fail'] else 'pass'})")
        print(f"  rule 1 (c_fac<F): {gt['m']} tests, min p {gt['min_p']}, rejected "
              f"{[(t[1], t[2], t[3], round(t[0], 6)) for t in gt['rule1_rejected']]}")
        for g, v in gt["rule2"].items():
            print(f"  rule 2 (c_fac<F) {g}: {v['status']}; {v['x']}/{v['n']} = {v['point']:.4f} (CP99 lo {v['cp_lo']:.4f})")
        print(f"  guard: outside rejections not in A0's: {r['new_outside']}")
        print(f"  full rule 1 (report only): {ev['m']} tests, min p {ev['min_p']}, rejected "
              f"{[(t[1], t[2], t[3], round(t[0], 6)) for t in ev['rule1_rejected']]}")
        for g, v in ev["rule2"].items():
            print(f"  full rule 2 {g} (report only): {v['status']}; " + "; ".join(
                f"{'+'.join(b['bands'])} {b['x']}/{b['n']} = {b['point']:.4f} (CP99 lo {b['cp_lo']:.4f})"
                for b in v["bands"]) + f"; near {v['near']['x']}/{v['near']['n']}")
        lowfac = [b for b in ev["bands"] if b["band"] == D5S.LOWFAC]
        for b in lowfac:
            print(f"  c_fac<F {b['cell']:14s} {b['est']:4s} {b['x']}/{b['n']} = {b['x'] / b['n']:.4f}"
                  + (f" p_cov {b['p_cov']:.2e} r {b['r']:.3f} p_se {b['p_se']:.2e}" if "p_cov" in b else ""))
        tw = r["twin"]
        for p in tw["pairs"]:
            print(f"  twin {p['law']:11s} {p['est']:4s} stratum {p['n_s']:5d} {p['cov_s']:.4f} twin {p['n_t']:5d} "
                  f"{p['cov_t']:.4f} d {p['d']:+.4f} se {p['se']:.4f} p {p['p']:.2e}{' REJECT' if p['rejected'] else ''}")
        print(f"  pooled twin (reported): {tw['pooled']}")
        print(f"  controls: {r['control']['share']}")
        print(f"  widths (median, p90, n) in c_fac<F: { {k: v for k, v in r['widths'].items() if v} }")
    at, (cells, filed) = out["rule4"]
    print(f"\nselected: {out['selected']}\n{out['verdict']}")
    print(f"rule 4' at {at}: cells CP99 < 0.92 {[(c['cell'], c['est']) for c in cells]}; bands filed "
          f"{[(b['cell'], b['est'], b['band']) for b in filed]}")
    print(f"rule 4': A0's full-rule rejections outside the stratum (D5's rule): {out['rule4_outside_A0']}")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("select",))
    p.add_argument("--units", default=os.path.join(HERE, "result", "units"))
    p.add_argument("--smoke")
    p.add_argument("--boot", type=int, default=B_BOOT)
    a = p.parse_args(argv)
    if a.boot != B_BOOT and not a.smoke:
        raise SystemExit("--boot is for smoke readings only")
    d, key, prov = load(a.units, a.smoke)
    d = prepare(d)
    checks(d)
    print(f"key {key}, provenance {prov}{' (SMOKE: not a selection)' if a.smoke else ''}")
    report(d, judge(d, a.boot))


if __name__ == "__main__":
    main()
