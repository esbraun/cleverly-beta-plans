"""X151-F1 D2 selection: plan rev 5.1 section 4, rules 1 to 4 with (D-a) to (D-f), applied by code.

  python d2_select.py DIR [--json OUT.json] [--allow-partial]

DIR holds the unit files `d2.py run` wrote (DIR/<cell>/<a>-<b>.npz; the runners' shards merged).
Without --allow-partial every cell must hold its declared R replicates from the pinned plans
commit (brief.md's `RUN=` line) at cleverly 7fec4e78 and `decisions.json` must record Eric's
answers to decisions (a) and (b). With it (smoke reads) missing cells are skipped and the
decisions may be unset, but only for units on smoke seed prefixes: while (a) or (b) is unset, any
loaded unit with the D2 prefix `d2:` is refused, and every `d2:` unit must come from the pinned
RUN.

The script evaluates every declared option of decision (a) ("i", "ii", "iii") and of decision (b)
(the selectable list), prints the verdict of each, then the full tables under the recorded
answers (or under (a)(i) and (b) "lead", the plan's recommendations, when they are unset in a
partial read, marked as such). Readings (plan section 4):

- (D-a) Bootstrap sums zero-fill the statistic outside the mask (`ratio_interval`); a reading is
  NaN only with fewer than two supported replicates. `test_d2_select.py` checks it.
- (D-b) Every `att` reading is reported under X151-F4 and never gates; the smoke asserts the stored
  `lib_label` of `att` is `experimental`.
- (D-c) A 2(a) reading whose candidate variance equals the library's (today's) to 1e-12 relative in
  every replicate (a boundary replicate, where the library withholds its variance, breaks the
  identity), and which fails G1 only because the SE-ratio interval's lower end is above 1.07 while
  the coverage lower end is at least 0.92, is "today's reading", owned by X151-F3 (iid_floor9,
  iid_floor10) or X151-F6 (every other cell); it neither fails nor scores. JK1 cells use the
  library's variance for every candidate, so the identity holds there.
- (D-d) A gating (cell, estimand) other than 2(a) is read under 2(b) when it has at least 400
  supported replicates; with 100 to 399, or 1 to 399 at a supported share of at least 5%, it is
  "unmeasured" and fails; below that its supported replicates join the candidate's pool, whose
  coverage clause gates when the pool holds at least 400 and is reported otherwise.
- (D-e) Rule 1's identity is checked for V3 only (boundary replicates, which carry no library
  variance, are counted and left out).
- (D-f) Option (i): `iid_mix6` and `iid_mix30` (ATE, EY1, EY0) are reported under X151-F5. Option
  (ii): candidates 1 to 3 carry L3; `iid_mix6` gates, `iid_mix30` is reported. Option (iii):
  both gate.
- Rule 2(a): a gating (cell, estimand) with declared R >= 4,000 that the candidate supports in at
  least 95% of replicates passes G1 over all replicates (a withheld replicate does not cover):
  SE-ratio 99% percentile bootstrap interval [lo, hi] (2,000 resamples) with lo >= 0.93, coverage
  exact 99% lower end >= 0.92, and calibrated (hi <= 1.07), conservative (1 < lo <= 1.07) or
  finite-sample red (lo <= 1 <= hi, coverage upper end >= 0.95). Fixed sizes read
  sqrt(mean se^2)/sd(psi); random sizes 1/sd(z), z the normal quantile of the studentised error
  under the replicate's own reference.
- Rule 2(b): coverage upper end (exact 99%, supported replicates) >= 0.935 and SE-ratio interval
  upper end >= 0.93.
- Rule 1: in iid/re/re+/cv equal100, iid_equal201, iid_floor9 and iid_floor10, every estimand: the
  label equals today's (candidate 7) in at least 99% of replicates, and V3 equals the library's
  variance to 1e-12 relative in every replicate.
- Rule 3: the number of gating (cell, estimand) supported in at least 95% of replicates that pass
  G1 (R >= 4,000) or 2(b) with a point SE ratio in [0.96, 1.09] (R < 4,000); (D-c) adds nothing.
- Rule 4: among the selectable candidates passing rules 1 and 2 with a score within 2 of the best:
  the smaller median, over the (cell, estimand) pairs every tied candidate supports in at least 95%
  of replicates, of the median supported width over the cell's Monte Carlo SD; widths within 2% of
  the narrowest count as tied; then the order decision (b) fixes.

Errored replicates (a recorded library exception) leave every denominator and are counted; a cell
above 0.5% errors is flagged for diagnosis before selection. A boundary replicate stays in every
denominator.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import subprocess
import sys
import zlib

import warnings

import numpy as np
from scipy import stats

warnings.filterwarnings("ignore", message="All-NaN slice", category=RuntimeWarning)
warnings.filterwarnings("ignore", message="invalid value encountered", category=RuntimeWarning)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cells as C  # noqa: E402
import family as F  # noqa: E402
import rules as RL  # noqa: E402

B = 2000
WIDTH_TOL = 1.02
ERROR_FLAG = 0.005
BOUNDARY = 4          # d2.LABEL_VOCAB.index("boundary")
EXPERIMENTAL = 1      # d2.LABEL_VOCAB.index("experimental")
SAME_TOL = 1e-12
N_READ, N_POOL_SHARE = 400, 0.05
CLEVERLY = "7fec4e78"
MIX_CELLS = ("iid_mix6", "iid_mix30")
F3_OWNED = ("iid_floor9", "iid_floor10")
OPTIONS_A = ("i", "ii", "iii")
OPTIONS_B = {"lead": ("lead",), "lead/W": ("lead/W",), "lead/W then lead": ("lead/W", "lead"),
             "F3": ("F3",), "F3 then lead": ("F3", "lead")}
DECISIONS = os.path.join(HERE, "decisions.json")
BRIEF = os.path.join(HERE, "brief.md")


def cp(k, n, a=0.01):
    lo = stats.beta.ppf(a / 2, k, n - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(1 - a / 2, k + 1, n - k) if k < n else 1.0
    return float(lo), float(hi)


def boot_counts(R, seed):
    rng = np.random.default_rng(seed)
    return rng.multinomial(R, np.full(R, 1.0 / R), size=B).astype(np.float32)


def ratio_interval(M, x, sup, kind):
    """(D-a): point and 99% percentile bootstrap interval of the SE ratio over replicates `sup`.

    kind 'fixed': x = (psi, se); 'random': x = z. Values outside `sup` are zero-filled before the
    bootstrap sums, so a NaN there cannot reach the interval. NaN only below two replicates."""
    sup = np.asarray(sup, bool)
    if sup.sum() < 2:
        return float("nan"), float("nan"), float("nan")
    s = sup.astype(np.float32)
    n_b = M @ s
    if kind == "fixed":
        psi, se = x
        psi0 = np.where(sup, psi, 0.0); se0 = np.where(sup, se, 0.0)
        sp = M @ (s * psi0); sp2 = M @ (s * psi0 * psi0); ss2 = M @ (s * se0 * se0)
        with np.errstate(invalid="ignore", divide="ignore"):
            var_b = (sp2 - sp * sp / n_b) / (n_b - 1)
            rb = np.sqrt(ss2 / n_b) / np.sqrt(var_b)
        pt = math.sqrt(np.mean(se[sup] ** 2)) / np.std(psi[sup], ddof=1)
    else:
        z0 = np.where(sup, x, 0.0)
        sz = M @ (s * z0); sz2 = M @ (s * z0 * z0)
        with np.errstate(invalid="ignore", divide="ignore"):
            var_b = (sz2 - sz * sz / n_b) / (n_b - 1)
            rb = 1 / np.sqrt(var_b)
        pt = 1 / np.std(x[sup], ddof=1)
    lo, hi = np.nanquantile(rb, [0.005, 0.995])
    return float(pt), float(lo), float(hi)


def run_pin():
    """The pinned run commit: the `RUN=` line of brief.md (the brief is committed after the code it
    pins, so the code cannot carry its own hash)."""
    with open(BRIEF) as fh:
        m = re.search(r"^RUN=([0-9a-f]{40})\b", fh.read(), re.M)
    if not m:
        raise SystemExit(f"no RUN=<40-hex commit> line in {BRIEF}")
    return m.group(1)


def check_provenance(metas, allow_partial, unset, pin):
    """Refusals before any D2 reading is printed.

    - While decisions (a) or (b) are unset, refuse whenever any loaded unit carries the D2 seed
      prefix `d2:`, with or without --allow-partial: partial reads are for smoke seeds only.
    - Every `d2:` unit, and every unit of a full read, must come from one clean plans commit equal
      to the pinned RUN (`pin`), at cleverly 7fec4e78, with the seed prefix `d2:`.
    Smoke units on other prefixes, under --allow-partial, are not checked against the pin."""
    d2 = [m for m in metas if m[3] == "d2:"]
    if unset and (d2 or not allow_partial):
        raise SystemExit("decisions.json does not record Eric's answers to (a) and (b): a read of D2 units "
                         "(seed prefix 'd2:') is refused, --allow-partial included (plan section 4, 'Candidates')")
    checked = metas if not allow_partial else d2
    bad = [m for m in checked if m[2] or not m[1].startswith(CLEVERLY) or m[3] != "d2:" or m[0] != pin]
    if bad or len({m[0] for m in checked}) > 1:
        raise SystemExit(f"provenance: units must come from the pinned RUN {pin} (clean), cleverly {CLEVERLY}, "
                         f"seed prefix 'd2:'; found {sorted(metas)}")


def load(d, allow_partial):
    data, metas = {}, set()
    for cell in C.CELLS:
        files = sorted(glob.glob(os.path.join(d, cell["name"], "*.npz")))
        if not files:
            if allow_partial:
                continue
            raise SystemExit(f"missing cell {cell['name']}")
        zs = [np.load(f, allow_pickle=False) for f in files]
        reps = np.concatenate([z["reps"] for z in zs])
        if not allow_partial and (len(reps) != cell["R"] or len(set(reps.tolist())) != cell["R"]):
            raise SystemExit(f"cell {cell['name']}: {len(reps)} replicates, declared {cell['R']}")
        for z in zs:
            m = json.loads(str(z["meta"]))
            metas.add((m["plans_commit"], m["cleverly_commit"], m.get("plans_dirty", False), m["seed_prefix"]))
        keys = [k for k in zs[0].files if k != "meta"]
        data[cell["name"]] = {k: np.concatenate([z[k] for z in zs]) for k in keys}
    return data, metas


def gating(name, est, a):
    """'gate', or the owner the reading is reported under ((D-b), (D-f))."""
    if est == "att":
        return "X151-F4"
    if name in MIX_CELLS:
        if a == "iii" or (a == "ii" and name == "iid_mix6"):
            return "gate"
        return "X151-F5"
    return "gate"


class Reading:
    """Every number of one candidate's reading of one (cell, estimand) under one option of (a)."""

    def __init__(self, cell, est, lab, hw, se, df, err, psi, truth, M, ident, mcsd, *, mutation=False):
        self.cell, self.est = cell, est
        R = lab.size
        sup = lab == RL.SUPPORTED
        self.R, self.nsup, self.share = R, int(sup.sum()), float(sup.mean())
        cov = np.where(np.isfinite(hw), err <= hw, False)
        self.cov_all = float(cov.mean())
        self.cov_sup = float(cov[sup].mean()) if sup.any() else float("nan")
        self.cov_sup_ci = cp(int(cov[sup].sum()), int(sup.sum())) if sup.any() else (float("nan"),) * 2
        pl = lab == RL.PLUGIN
        self.n_plugin = int(pl.sum())
        self.cov_plugin = float(cov[pl].mean()) if pl.any() else float("nan")
        self.hw_plugin = float(np.median(hw[pl]) / mcsd) if pl.any() else float("nan")
        self.hw_sup = float(np.median(hw[sup]) / mcsd) if sup.any() else float("nan")
        self.width = float(np.median(2 * hw[sup]) / mcsd) if sup.any() else float("nan")
        self.withheld = float(np.mean(lab == RL.WITHHELD))
        self.kind = "random" if cell["random_size"] else "fixed"
        self.ident = ident
        self._cov, self._sup, self._M = cov, sup, M
        if self.kind == "fixed":
            self._x = (psi, np.where(np.isfinite(se), se, np.nan))
            self._fin = np.isfinite(self._x[1])
        else:
            with np.errstate(invalid="ignore", divide="ignore"):
                u = (psi - truth) / se
                tt = np.where(np.isinf(df), stats.norm.cdf(u),
                              stats.t.cdf(u, np.where(np.isfinite(df) & (df > 0), df, 1.0)))
                tt = np.where(np.isfinite(df) & (df > 0) | np.isinf(df), tt, np.nan)
            self._x = stats.norm.ppf(np.clip(tt, 1e-15, 1 - 1e-15))
            self._fin = np.isfinite(self._x)
        # every bootstrap reading is computed now, so the bootstrap matrix is not kept
        a2 = cell["R"] >= 4000 and self.share >= 0.95
        self.G1 = self._g1() if (a2 or mutation) else None
        self.R2B = self._r2b() if self.nsup >= 2 else None
        del self._M, self._x, self._fin

    def ratio(self, mask):
        return ratio_interval(self._M, self._x, mask & self._fin, self.kind)

    def g1(self):
        return self.G1

    def r2b(self):
        return self.R2B

    def _g1(self):
        pt, lo, hi = self.ratio(np.ones(self.R, bool))
        clo, chi = cp(int(self._cov.sum()), self.R)
        cal = 0.93 <= lo and hi <= 1.07
        cons = 1 < lo <= 1.07
        fs = lo <= 1 <= hi and chi >= 0.95
        ok = lo >= 0.93 and clo >= 0.92 and (cal or cons or fs)
        rd = "calibrated" if cal else "conservative" if cons else "finite-sample red" if fs else "red"
        today = (not ok) and self.ident and lo > 1.07 and clo >= 0.92
        return dict(ratio=pt, ratio_ci=(lo, hi), cov=self.cov_all, cov_ci=(clo, chi), reading=rd, g1=bool(ok),
                    dc=bool(today))

    def _r2b(self):
        pt, lo, hi = self.ratio(self._sup)
        clo, chi = self.cov_sup_ci
        return dict(ratio=pt, ratio_ci=(lo, hi), cov=self.cov_sup, cov_ci=(clo, chi), ok=bool(chi >= 0.935 and hi >= 0.93))


def evaluate(data, a, cache):
    """Rules 1 to 3 for every candidate under option `a` of decision (a)."""
    per = {c: {"r1_agree": 1.0, "r1_ident": True, "fail": [], "score": 0, "widths": {}, "rows": {},
               "pool": [0, 0], "dc": [], "reported": []} for c in RL.CANDIDATES}
    for cell in C.CELLS:
        name = cell["name"]
        if name not in data:
            continue
        for j, est in enumerate(cell["estimands"]):
            key = (name, est)
            if key not in cache:
                continue
            base = cache[key]
            g = gating(name, est, a)
            for c in RL.CANDIDATES:
                rd = base["l3" if (a == "ii" and c in RL.L3_CANDIDATES) else "plain"][c]
                row = {"gate": g, "R": rd.R, "share": rd.share, "nsup": rd.nsup, "withheld": rd.withheld,
                       "cov_sup": rd.cov_sup, "cov_all": rd.cov_all, "n_plugin": rd.n_plugin,
                       "cov_plugin": rd.cov_plugin, "hw_plugin": rd.hw_plugin, "hw_sup": rd.hw_sup,
                       "errors": base["errors"], "boundary": base["boundary"]}
                if cell["rule1"]:
                    per[c]["r1_agree"] = min(per[c]["r1_agree"], base["agree"][c])
                    if not base["r1_ident"]:
                        per[c]["r1_ident"] = False
                if g != "gate":
                    if rd.nsup >= 2:
                        row.update(rd.r2b(), rule=f"reported under {g}")
                    else:
                        row["rule"] = f"reported under {g} (under 2 supported)"
                    per[c]["reported"].append(key)
                elif cell["R"] >= 4000 and rd.share >= 0.95:
                    r = rd.g1()
                    row.update(r)
                    if r["g1"]:
                        row["rule"] = "2a"; per[c]["score"] += 1
                    elif r["dc"]:
                        owner = "X151-F3" if name in F3_OWNED else "X151-F6"
                        row["rule"] = f"2a: today's reading, owned by {owner} (D-c)"; per[c]["dc"].append(key)
                    else:
                        row["rule"] = "2a FAIL"
                        per[c]["fail"].append(f"{name}/{est} 2a {r['reading']} ratio {r['ratio']:.3f} "
                                              f"({r['ratio_ci'][0]:.3f}, {r['ratio_ci'][1]:.3f}) cov {r['cov']:.3f} "
                                              f"({r['cov_ci'][0]:.3f})")
                    if rd.nsup >= 1:
                        per[c]["widths"][key] = rd.width
                elif rd.nsup >= N_READ:
                    r = rd.r2b()
                    row.update(r)
                    row["rule"] = "2b" if r["ok"] else "2b FAIL"
                    if not r["ok"]:
                        per[c]["fail"].append(f"{name}/{est} 2b ratio {r['ratio']:.3f} (hi {r['ratio_ci'][1]:.3f}) "
                                              f"cov {r['cov']:.3f} (hi {r['cov_ci'][1]:.3f}) n {rd.nsup}")
                    elif rd.share >= 0.95 and 0.96 <= r["ratio"] <= 1.09 and cell["R"] < 4000:
                        per[c]["score"] += 1
                    if rd.share >= 0.95:
                        per[c]["widths"][key] = rd.width
                elif rd.nsup >= 100 or (rd.nsup >= 1 and rd.share >= N_POOL_SHARE):
                    row["rule"] = "unmeasured FAIL"
                    per[c]["fail"].append(f"{name}/{est} unmeasured: {rd.nsup} supported ({rd.share:.3f})")
                elif rd.nsup >= 1:
                    row["rule"] = "pooled (D-d)"
                    per[c]["pool"][0] += rd.nsup; per[c]["pool"][1] += int(rd._cov[rd._sup].sum())
                else:
                    row["rule"] = "not supported"
                per[c]["rows"][key] = row
    for c in RL.CANDIDATES:
        n, k = per[c]["pool"]
        if n >= N_READ:
            lo, hi = cp(k, n)
            per[c]["pool_reading"] = f"pool {k}/{n} = {k / n:.3f} (hi {hi:.3f}): {'pass' if hi >= 0.935 else 'FAIL'}"
            if hi < 0.935:
                per[c]["fail"].append(f"pool (D-d) coverage {k / n:.3f} (hi {hi:.3f}) n {n}")
        else:
            per[c]["pool_reading"] = (f"pool {k}/{n} = {k / n:.3f}, reported (under {N_READ})" if n else "pool empty")
        per[c]["pass"] = per[c]["r1_agree"] >= 0.99 and per[c]["r1_ident"] and not per[c]["fail"]
    return per


def select(per, order):
    passing = [c for c in order if per[c]["pass"]]
    if not passing:
        return None, []
    best = max(per[c]["score"] for c in passing)
    tied = [c for c in passing if per[c]["score"] >= best - 2]
    common = set.intersection(*(set(per[c]["widths"]) for c in tied))
    w = {c: float(np.median([per[c]["widths"][k] for k in common])) if common else float("nan") for c in tied}
    fin = [x for x in w.values() if np.isfinite(x)]
    wmin = min(fin) if fin else np.inf
    ranked = sorted(tied, key=lambda c: ((0, 0.0) if np.isfinite(w[c]) and w[c] <= WIDTH_TOL * wmin
                                         else (1, w[c] if np.isfinite(w[c]) else np.inf), order.index(c)))
    return ranked[0], [(c, per[c]["score"], w[c]) for c in ranked]


def build_cache(data):
    cache, flagged, rule1_report = {}, [], {}
    for cell in C.CELLS:
        name = cell["name"]
        if name not in data:
            continue
        z = data[name]
        ok = np.array([e == "" for e in z["errors"]])
        nerr = int((~ok).sum())
        if nerr > ERROR_FLAG * ok.size:
            flagged.append(f"{name}: {nerr} of {ok.size} replicates errored ({nerr / ok.size:.2%})")
        for j, est in enumerate(cell["estimands"]):
            psi = z["psi"][ok, j]; truth = z["truth"][ok, j]; R = psi.size
            if R < 3:
                continue
            d = RL.inputs(z, ok, j, cell)
            libv = d["lib_var"]
            nb = int((z["lib_label"][ok, j] == BOUNDARY).sum())
            err = np.abs(psi - truth)
            mcsd = float(np.std(psi, ddof=1))
            M = boot_counts(R, zlib.crc32(f"d2|{name}|{est}".encode()))
            with np.errstate(invalid="ignore", divide="ignore"):
                rel3 = np.abs(d["v3"] - libv) / np.abs(libv)
                rel0 = np.abs(d["v0"] - libv) / np.abs(libv)
            fin = np.isfinite(libv)
            ident_all = {"V3": bool(np.all(fin) and np.all(rel3 <= SAME_TOL)),
                         "V0": bool(np.all(fin) and np.all(rel0 <= SAME_TOL))}
            entry = {"errors": nerr, "boundary": nb, "R": R, "agree": {},
                     "r1_ident": bool(np.all(rel3[fin] <= SAME_TOL)), "tw_rej": float(np.mean(d["pw"] < RL.TW_LEVEL)),
                     "tw_rej01": float(np.mean(d["pw"] < 0.01)), "d": d, "err": err, "mcsd": mcsd, "M": M,
                     "psi": psi, "truth": truth, "lib_label": z["lib_label"][ok, j]}
            if cell["rule1"]:
                rule1_report[(name, est)] = (float(np.nanmax(rel3)) if fin.any() else float("nan"), int((~fin).sum()))
            labs = {}
            for variant in ("plain", "l3"):
                entry[variant] = {}
                for c in RL.CANDIDATES:
                    lab, df, se, hw = RL.candidate(c, d, l3=(variant == "l3"))
                    labs[(variant, c)] = lab
                    ident = True if cell["kind"] == "jk1" else ident_all[RL.variance_name(c)]
                    entry[variant][c] = Reading(cell, est, lab, hw, se, df, err, psi, truth, M, ident, mcsd)
                    entry.setdefault("hw", {})[(variant, c)] = hw
            today = labs[("plain", "today")]
            entry["agree"] = {c: float(np.mean(labs[("plain", c)] == today)) for c in RL.CANDIDATES}
            entry["labs"] = labs
            entry["mutations"] = {}
            for mname, fn, wits in RL.MUTATIONS:
                if (name, est) in wits:
                    lab, df, se, hw = fn(d)
                    entry["mutations"][mname] = Reading(cell, est, lab, hw, se, df, err, psi, truth, M, False, mcsd,
                                                        mutation=True)
            entry["pw"] = d["pw"]; entry["jk1"] = d["jk1"]
            for k in ("d", "M", "psi", "truth", "err"):
                del entry[k]
            cache[(name, est)] = entry
    return cache, flagged, rule1_report


def fmt(x, p=3):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{p}f}"


def print_table(per, c, title):
    print(f"\n{title}")
    print("(2a: coverage over all replicates, a withheld replicate not covering; 2b and reported rows: over the "
          "supported replicates; plug-in: coverage and median half-width over the Monte Carlo SD of the "
          "few_cluster_plugin replicates)")
    print("| cell | estimand | R | errors | boundary | supported | withheld | rule | coverage (99% CP) | "
          "SE ratio (99% boot) | reading | plug-in n, coverage, half-width |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for (name, est), r in per[c]["rows"].items():
        cov = f"{fmt(r.get('cov'))} ({fmt(r['cov_ci'][0])}, {fmt(r['cov_ci'][1])})" if "cov_ci" in r else ""
        rat = f"{fmt(r.get('ratio'))} ({fmt(r['ratio_ci'][0])}, {fmt(r['ratio_ci'][1])})" if "ratio_ci" in r else ""
        rd = "" if r["rule"].startswith("reported") else r.get("reading", "pass" if r.get("ok") else "")
        pl = f"{r['n_plugin']}, {fmt(r['cov_plugin'])}, {fmt(r['hw_plugin'], 2)}" if r["n_plugin"] else ""
        print(f"| {name} | {est} | {r['R']} | {r['errors']} | {r['boundary']} | {r['share']:.3f} | {r['withheld']:.3f} | "
              f"{r['rule']} | {cov} | {rat} | {rd} | {pl} |")
    print(f"pool (D-d): {per[c]['pool_reading']}")


MUT_G1_SHARE = 0.5     # plan section 8, G1: a reading supported in at least half its replicates


def g1_clauses(lo, hi, clo, chi):
    """Section 8's G1 failure clauses (both sides of the band) and the coverage-upper-end clause, as
    the list of clauses that fire; empty when the reading passes G1 with coverage upper end >= 0.935."""
    out = []
    if not (np.isfinite(lo) and np.isfinite(hi)):
        out.append("SE ratio not read")
    else:
        if lo < 0.93:
            out.append("SE ratio lower end < 0.93 (too narrow)")
        if lo > 1.07:
            out.append("SE ratio lower end > 1.07 (too wide)")
        elif lo >= 0.93 and hi > 1.07 and not (1 < lo) and not (lo <= 1 and chi >= 0.95):
            out.append("SE ratio upper end > 1.07, not conservative, coverage upper end < 0.95")
    if clo < 0.92:
        out.append("coverage lower end < 0.92")
    if chi < 0.935:
        out.append("coverage upper end < 0.935")
    return out


def mutation_readings(cache):
    """Each G4 mutation at its witness (declaration, reading 5):

    - supported in at least 95% of replicates: section 8's G1 over all replicates (a withheld
      replicate does not cover), both sides of the band, and the coverage upper end;
    - supported in 50% to 95%: the same clauses over the supported replicates (section 8: a reading
      supported in at least half its replicates is read over them);
    - below 50%: over the supported replicates, the anti-conservative clauses only (coverage upper
      end below 0.935, SE-ratio lower end below 0.93, coverage lower end below 0.92).
    Each line names every clause that fired."""
    out = []
    for mname, fn, wits in RL.MUTATIONS:
        for (cn, est) in wits:
            if (cn, est) not in cache:
                out.append((mname, cn, est, None)); continue
            rd = cache[(cn, est)]["mutations"][mname]
            if rd.nsup < 2:
                out.append((mname, cn, est, f"supported {rd.share:.3f}: does not read supported; fires: NO")); continue
            if rd.share >= 0.95:
                g = rd.g1(); where = "G1 over all"
            else:
                g = rd.r2b(); where = "G1 over supported" if rd.share >= MUT_G1_SHARE else "over supported"
            (lo, hi), (clo, chi) = g["ratio_ci"], g["cov_ci"]
            if rd.share >= MUT_G1_SHARE:
                fired = g1_clauses(lo, hi, clo, chi)
            else:
                fired = [t for t, f in (("coverage upper end < 0.935", chi < 0.935),
                                        ("SE ratio lower end < 0.93 (too narrow)", lo < 0.93),
                                        ("coverage lower end < 0.92", clo < 0.92)) if f]
            txt = (f"supported {rd.share:.3f} ({rd.nsup}); {where}: cov {g['cov']:.3f} ({clo:.3f}, {chi:.3f}), "
                   f"SE ratio {g['ratio']:.3f} ({lo:.3f}, {hi:.3f})")
            out.append((mname, cn, est, f"{txt}; fires: {'yes: ' + '; '.join(fired) if fired else 'NO'}"))
    return out


def _jsonable(x):
    if isinstance(x, dict):
        return {(f"{k[0]}/{k[1]}" if isinstance(k, tuple) else str(k)): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return float(x) if np.isfinite(x) else None
    return x


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dir"); p.add_argument("--json"); p.add_argument("--allow-partial", action="store_true")
    a = p.parse_args()
    with open(DECISIONS) as fh:
        dec = json.load(fh)
    unset = dec.get("a") not in OPTIONS_A or dec.get("b") not in OPTIONS_B
    if unset and not a.allow_partial:
        raise SystemExit("decisions.json does not record Eric's answers to (a) and (b): a full selection is refused "
                         "(plan section 4, 'Candidates')")
    data, metas = load(a.dir, a.allow_partial)
    check_provenance(metas, a.allow_partial, unset, run_pin())
    head = subprocess.run(["git", "-C", HERE, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    print(f"plans HEAD now: {head}")
    print(f"recorded (plans commit, cleverly commit, plans dirty, seed prefix): {sorted(metas)}")
    print(f"decisions.json: {dec}" + ("  (unset: tables below use (a)(i) and (b) 'lead', the plan's "
                                      "recommendations, for a partial read only)" if unset else ""))
    cache, flagged, rule1_report = build_cache(data)
    if flagged:
        print("\nDIAGNOSE BEFORE SELECTION (error rate above 0.5%):")
        for f in flagged:
            print("  ", f)
    per_a = {opt: evaluate(data, opt, cache) for opt in OPTIONS_A}
    print("\nVerdicts under every declared option ((a) x (b)); controls are never selected:")
    print("| (a) | (b) selectable | passing selectable | selected | ranking (candidate, score, tie width) |")
    print("| --- | --- | --- | --- | --- |")
    for opt in OPTIONS_A:
        for bname, order in OPTIONS_B.items():
            win, ranked = select(per_a[opt], list(order))
            print(f"| {opt} | {bname} | {[c for c in order if per_a[opt][c]['pass']]} | {win or 'none'} | "
                  f"{[(c, s, round(w, 3) if np.isfinite(w) else None) for c, s, w in ranked]} |")
    A = dec["a"] if not unset else "i"
    Bn = dec["b"] if not unset else "lead"
    per = per_a[A]
    win, ranked = select(per, list(OPTIONS_B[Bn]))
    print(f"\nUnder (a) {A}, (b) {Bn}: " + (f"SELECTED {win}" if win else
                                          "NONE PASSES: the D2 table returns to plan review (plan section 4)"))
    print("\n| candidate | rule 1 label agreement (min) | rule 1 V3 identity | rule 2 failures | score | (D-c) readings | first failure |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for c in RL.CANDIDATES:
        r = per[c]
        print(f"| {c}{' (control)' if c in RL.CONTROLS else ''} | {r['r1_agree']:.4f} | {'yes' if r['r1_ident'] else 'NO'} | "
              f"{len(r['fail'])} | {r['score']} | {len(r['dc'])} | {r['fail'][0] if r['fail'] else ''} |")
    for c in RL.CANDIDATES:
        if per[c]["fail"]:
            print(f"\nrule 2 failures, {c}:")
            for f in per[c]["fail"]:
                print("  ", f)
    ctrl_ok = [c for c in RL.CONTROLS if per[c]["pass"]]
    print("\nControls that did not fail (printed; named in rev 6; they change no selection):", ctrl_ok or "none")
    nb = sum(1 for k in cache if k[1] == "att")
    nf = sum(1 for k in cache if k[0] in MIX_CELLS and k[1] != "att" and gating(k[0], k[1], A) != "gate")
    print(f"Readings out of the gates: (D-b) {nb} att readings; (D-f) under option {A}: {nf}")
    print("\nRule 1 identity, V3 against the library's variance (max relative difference, boundary replicates left out):")
    for k, (v, nbd) in rule1_report.items():
        print(f"  {k}: {v:.1e}" + (f" ({nbd} boundary)" if nbd else ""))
    for c in dict.fromkeys(["lead"] + ([win] if win else []) + ["today"]):
        print_table(per, c, f"D2 table, {c} (decision (a) option {A})")
    print("\nTw and the lead's coverage by Tw's outcome (supported replicates), with candidate 6 (no gate) on the same split:")
    print("| cell | estimand | Tw rejects (0.001) | (0.01) | lead: n, coverage where Tw rejects | where it does not | "
          "no gate: where Tw rejects | where it does not |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for (name, est), e in cache.items():
        if e["jk1"]:
            continue
        rj = e["pw"] < RL.TW_LEVEL
        cells_out = []
        for c in ("lead", "no gate"):
            rd = e["plain"][c]; sup = rd._sup; cov = rd._cov
            for m in (rj, ~rj):
                mm = sup & m
                cells_out.append(f"{int(mm.sum())}, {fmt(float(cov[mm].mean()) if mm.any() else float('nan'))}")
        if e["tw_rej"] > 0 or e["plain"]["lead"].nsup:
            print(f"| {name} | {est} | {e['tw_rej']:.3f} | {e['tw_rej01']:.3f} | {cells_out[0]} | {cells_out[1]} | "
                  f"{cells_out[2]} | {cells_out[3]} |")
    print("\nlead/W's relabelled replicates (supported under the lead, withheld under lead/W):")
    print("| cell | estimand | share relabelled | their coverage under the lead | their half-width (MC SD) | "
          "lead/W supported share, coverage |")
    print("| --- | --- | --- | --- | --- | --- |")
    for (name, est), e in cache.items():
        l1 = e["labs"][("plain", "lead")]; l2 = e["labs"][("plain", "lead/W")]
        moved = (l1 == RL.SUPPORTED) & (l2 != RL.SUPPORTED)
        if moved.any():
            rd = e["plain"]["lead"]; hw = e["hw"][("plain", "lead")]; rw = e["plain"]["lead/W"]
            print(f"| {name} | {est} | {moved.mean():.3f} | {rd._cov[moved].mean():.3f} | "
                  f"{np.median(hw[moved]) / e['mcsd']:.2f} | {rw.share:.3f}, {fmt(rw.cov_sup)} |")
    print("\nATT readings (D-b), reported under X151-F4: the lead's label and interval, and the stored library label")
    print("| cell | lead supported | coverage supported | coverage all (plug-in where not supported) | half-width supported | "
          "library label experimental |")
    print("| --- | --- | --- | --- | --- | --- |")
    for (name, est), e in cache.items():
        if est != "att":
            continue
        rd = e["plain"]["lead"]
        print(f"| {name} | {rd.share:.3f} | {fmt(rd.cov_sup)} | {rd.cov_all:.3f} | {fmt(rd.hw_sup, 2)} | "
              f"{np.mean(e['lib_label'] == EXPERIMENTAL):.3f} |")
    print("\nG4 mutations at their witnesses (not gating; plan section 8 recomputes its powers from these):")
    for mname, cn, est, txt in mutation_readings(cache):
        print(f"  {mname} @ {cn}/{est}: {txt if txt else 'witness cell not read'}")
    if a.json:
        out = {"plans_head": head, "provenance": sorted(metas), "decisions": dec, "selected": win,
               "verdicts": {opt: {bn: select(per_a[opt], list(o))[0] for bn, o in OPTIONS_B.items()} for opt in OPTIONS_A},
               "candidates": {opt: {c: per_a[opt][c] for c in RL.CANDIDATES} for opt in OPTIONS_A},
               "mutations": [list(m) for m in mutation_readings(cache)]}
        with open(a.json, "w") as fh:
            json.dump(_jsonable(out), fh, indent=1)


if __name__ == "__main__":
    main()
