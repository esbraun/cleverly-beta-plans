"""X151-F1 D1 selection: plan rev 4 section 4, rules 1 to 4, applied by code to the unit files.

  python d1_select.py DIR [--json OUT.json] [--allow-partial]

Reads every DIR/<cell>/*.npz that `d1.py run` wrote, checks that each cell holds its declared R
replicates from one plans commit and cleverly 7fec4e78 (unless --allow-partial, for smoke reads),
applies the rules and prints: the provenance, the ranked candidate table, the winner or "none
passes", and the D1 table of the winner and of today's control. Readings (declaration.md,
"Readings of the rule") are fixed here before the first D1 replicate:

- Rule 1 cells: equal100 `iid`, `re` and `cv`; equal201; floor9 and floor10, every estimand.
  The label (withheld, few_cluster_plugin, supported) equals today's (V0, raw J) in at least 99%
  of the cell's replicates. The variance identity: |V - library variance| <= 1e-12 x library
  variance in every replicate, for V1, V2, V3; for V3t where Ktest's test does not reject; V3a
  is exempt (rule 2 reads it).
- Rule 2(a): every (cell, estimand) with declared R >= 4,000 that the candidate supports in at
  least 95% of replicates passes G1 read over all replicates (a withheld replicate counts as not
  covering): SE ratio sqrt(mean se^2)/sd(psi) with its 99% percentile bootstrap interval
  [lo, hi] (2,000 resamples), coverage with its exact 99% Clopper-Pearson interval. It passes when
  lo >= 0.93 and the coverage lower end >= 0.92, and it reads calibrated (hi <= 1.07), conservative
  (1 < lo <= 1.07) or finite-sample red (lo <= 1 <= hi and coverage upper end >= 0.95).
- Rule 2(b): every other (cell, estimand) with at least 100 supported replicates: over the
  supported replicates, the coverage's exact 99% upper end >= 0.935 and the SE ratio's 99%
  bootstrap upper end >= 0.93. Fixed sizes read sqrt(mean se^2)/sd(psi); random sizes read
  1/sd(z), z the normal quantile of the studentised error under the replicate's own t(df) (a
  reference-df mode's df, `family.reference`, for the rev 4 candidates).
- Rule 3: the number of (cell, estimand) the candidate supports in at least 95% of replicates
  that pass G1 (R >= 4,000) or pass 2(b) with a point SE ratio in [0.96, 1.09] (R < 4,000).
- Rule 4: among the candidates passing rules 1 and 2 whose score is within 2 of the best: the
  smaller median, over the (cell, estimand) every tied candidate supports in at least 95% of
  replicates, of the median supported interval width over the cell's Monte Carlo SD of psi, where
  widths within 2% of the narrowest count as tied (plan rev 3.2); then the reference-df mode
  (plan rev 4: `@rT`, `@r`, `@rL`, then none); then design-only counts, then Krho, then KP; IK before CSS; V3t, V3a, V3, V2, V1; without the
  condition before with. A tie left after every key is broken by the declared list order
  (`family.CANDIDATES`) and printed as such.

Errored replicates (a recorded library exception) are left out of every denominator and counted.
A replicate whose estimate lies on the parameter's boundary (library label "boundary": the library
withholds SE, CI and df) is not an error: it stays in every denominator, the candidates are read
from its curve as in any other replicate, and the boundary count is printed per (cell, estimand).
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import subprocess
import sys
import zlib

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cells as C  # noqa: E402
import family as F  # noqa: E402

B = 2000
WIDTH_TOL = 1.02    # rule 4: widths within 2% of the narrowest tied candidate's count as tied
ERROR_FLAG = 0.005  # a (cell, estimand) with more errored replicates goes to diagnosis first
BOUNDARY = 4       # d1.LABEL_VOCAB.index("boundary")
VIDX = {v: i for i, v in enumerate(F.VARIANCES)}
DESIGN_ONLY = ("K0", "KA", "Kcarry", "Kclus", "Ktest", "Karm")


def cp(k, n, a=0.01):
    lo = stats.beta.ppf(a / 2, k, n - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(1 - a / 2, k + 1, n - k) if k < n else 1.0
    return float(lo), float(hi)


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
            metas.add((m["plans_commit"], m["cleverly_commit"], m.get("plans_dirty", False)))
        keys = [k for k in zs[0].files if k not in ("meta",)]
        data[cell["name"]] = {k: np.concatenate([z[k] for z in zs]) for k in keys}
    return data, metas


def boot_counts(R, seed):
    rng = np.random.default_rng(seed)
    return rng.multinomial(R, np.full(R, 1.0 / R), size=B).astype(np.float32)


def ratio_interval(M, x, sup, kind):
    """Point and 99% percentile bootstrap interval of the SE ratio over replicates `sup`.

    kind 'fixed': x = (psi, se); 'random': x = z."""
    s = sup.astype(np.float32)
    n_b = M @ s
    if kind == "fixed":
        psi, se = x
        sp = M @ (s * psi); sp2 = M @ (s * psi * psi); ss2 = M @ (s * se * se)
        var_b = (sp2 - sp * sp / n_b) / (n_b - 1)
        rb = np.sqrt(ss2 / n_b) / np.sqrt(var_b)
        pt = math.sqrt(np.mean(se[sup] ** 2)) / np.std(psi[sup], ddof=1)
    else:
        z = x
        sz = M @ (s * z); sz2 = M @ (s * z * z)
        var_b = (sz2 - sz * sz / n_b) / (n_b - 1)
        rb = 1 / np.sqrt(var_b)
        pt = 1 / np.std(z[sup], ddof=1)
    lo, hi = np.nanquantile(rb, [0.005, 0.995])
    return float(pt), float(lo), float(hi)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dir"); p.add_argument("--json"); p.add_argument("--allow-partial", action="store_true")
    a = p.parse_args()
    data, metas = load(a.dir, a.allow_partial)
    head = subprocess.run(["git", "-C", HERE, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    print(f"plans HEAD now: {head}")
    print(f"recorded (plans commit, cleverly commit, plans dirty): {sorted(metas)}")
    if len(metas) != 1 and not a.allow_partial:
        print("WARNING: the unit files record more than one provenance")
    NC = len(F.CANDIDATES)
    per = {c: {"r1_agree": 1.0, "r1_ident": True, "r2_fail": [], "score": 0, "widths": {}, "cells": {}}
           for c in range(NC)}
    ident_report = {}
    flagged = []
    boundary = []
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
            psi = z["psi"][ok, j]; truth = z["truth"][ok, j]; lab = z["label"][ok, j]; hw = z["hw"][ok, j].astype(float)
            var = z["var"][ok, j]; K = z["K"][ok, j]; libv = z["lib_var"][ok, j]; rej = z["rej"][ok, j]
            R = psi.size
            if R < 3:
                continue
            nb = int((z["lib_label"][ok, j] == BOUNDARY).sum())
            if nb:
                boundary.append(f"{name}/{est}: {nb} of {R} replicates on the boundary ({nb / R:.2%})")
            mcsd = np.std(psi, ddof=1)
            M = boot_counts(R, zlib.crc32(f"{name}|{est}".encode()))
            today = lab[:, 0]
            if cell["rule1"]:
                rel = np.abs(var - libv[:, None]) / libv[:, None]
                ident = {v: bool(np.all(rel[:, VIDX[v]] <= 1e-12)) for v in ("V0", "V1", "V2", "V3")}
                ident["V3t"] = bool(np.all(rel[rej == 0, VIDX["V3t"]] <= 1e-12))
                ident_report[(name, est)] = {v: float(np.nanmax(rel[:, VIDX[v]])) for v in F.VARIANCES}
            err = np.abs(psi - truth)
            cache = {}
            for c, (V, Kn) in enumerate(F.CANDIDATES):
                base = V[:-1] if (V.endswith("c") and V != "V0") else V
                sup = lab[:, c] == F.SUPPORTED
                share = float(sup.mean())
                cov = np.where(np.isfinite(hw[:, c]), err <= hw[:, c], False)
                if cell["kind"] == "jk1":
                    se = z["lib_se"][ok, j]; df = z["lib_df"][ok, j]
                else:
                    se = np.sqrt(var[:, VIDX[base]])
                    if F.split_mode(Kn)[1]:
                        fpv = z["fp"][ok, j]
                        df = np.array([F.reference(K[r], fpv[r], V, Kn)[1] for r in range(R)])
                    else:
                        k = K[:, F.count_column(V, Kn)]
                        df = np.where(np.floor(k + 0.5) < F.TREF, k - 2, np.inf)
                rec = {"share": share, "nsup": int(sup.sum()), "R": R, "errors": nerr}
                if cell["rule1"]:
                    agree = float(np.mean(lab[:, c] == today))
                    per[c]["r1_agree"] = min(per[c]["r1_agree"], agree)
                    if base in ("V0", "V1", "V2", "V3", "V3t") and not ident[base]:
                        per[c]["r1_ident"] = False
                kind = "random" if cell["random_size"] else "fixed"

                def reading(mask):
                    # fixed sizes: x = (psi, se) depends on the variance only, not on the count
                    key = (mask.tobytes(), base if cell["kind"] != "jk1" else "jk1", Kn if kind == "random" else "")
                    # (random sizes: the z reading depends on the candidate's df, so Kn, mode included)
                    if key not in cache:
                        if kind == "fixed":
                            x = (psi, np.where(np.isfinite(se), se, np.nan))
                        else:
                            tt = np.where(np.isfinite(df), stats.t.cdf((psi - truth) / se, np.where(np.isfinite(df), df, 1)),
                                          stats.norm.cdf((psi - truth) / se))
                            x = stats.norm.ppf(np.clip(tt, 1e-15, 1 - 1e-15))
                        m2 = mask & (np.isfinite(x[1]) if kind == "fixed" else np.isfinite(x))
                        cache[key] = ratio_interval(M, x, m2, kind)
                    return cache[key]

                if cell["R"] >= 4000 and share >= 0.95:
                    allm = np.ones(R, bool)
                    pt, lo, hi = reading(allm)
                    clo, chi = cp(int(cov.sum()), R)
                    calibrated = 0.93 <= lo and hi <= 1.07
                    conservative = 1 < lo <= 1.07
                    fsred = lo <= 1 <= hi and chi >= 0.95
                    g1 = lo >= 0.93 and clo >= 0.92 and (calibrated or conservative or fsred)
                    rec.update(rule="2a", ratio=pt, ratio_ci=(lo, hi), cov=float(cov.mean()), cov_ci=(clo, chi),
                               reading="calibrated" if calibrated else "conservative" if conservative else
                               "finite-sample red" if fsred else "red", g1=bool(g1))
                    if not g1:
                        per[c]["r2_fail"].append(f"{name}/{est} 2a {rec['reading']} ratio {pt:.3f} ({lo:.3f}, {hi:.3f}) cov {cov.mean():.3f} ({clo:.3f})")
                    else:
                        per[c]["score"] += 1
                elif sup.sum() >= 100:
                    pt, lo, hi = reading(sup)
                    cs = cov[sup]; clo, chi = cp(int(cs.sum()), cs.size)
                    ok2b = chi >= 0.935 and hi >= 0.93
                    rec.update(rule="2b", ratio=pt, ratio_ci=(lo, hi), cov=float(cs.mean()), cov_ci=(clo, chi), ok=bool(ok2b))
                    if not ok2b:
                        per[c]["r2_fail"].append(f"{name}/{est} 2b ratio {pt:.3f} (hi {hi:.3f}) cov {cs.mean():.3f} (hi {chi:.3f})")
                    elif share >= 0.95 and 0.96 <= pt <= 1.09 and cell["R"] < 4000:
                        per[c]["score"] += 1
                if sup.sum() >= 1 and share >= 0.95:
                    per[c]["widths"][(name, est)] = float(np.median(2 * hw[sup, c]) / mcsd)
                per[c]["cells"][(name, est)] = rec
    # rank
    passing = [c for c in range(1, NC) if per[c]["r1_agree"] >= 0.99 and per[c]["r1_ident"] and not per[c]["r2_fail"]]
    best = max((per[c]["score"] for c in passing), default=None)
    tied = [c for c in passing if per[c]["score"] >= best - 2] if best is not None else []
    common = set.intersection(*(set(per[c]["widths"]) for c in tied)) if tied else set()
    for c in range(NC):
        w = [per[c]["widths"][k] for k in common if k in per[c]["widths"]]
        per[c]["width"] = float(np.median(w)) if w else float("nan")

    finite = [per[c]["width"] for c in tied if np.isfinite(per[c]["width"])]
    w_min = min(finite) if finite else np.inf

    def key(c):
        V, Kfull = F.CANDIDATES[c]
        Kn, mode = F.split_mode(Kfull)
        prox = Kn.split("_")[0]
        cls = 0 if prox in DESIGN_ONLY else 1 if prox == "Krho" else 2
        form = 0 if Kn.endswith("_ik") else 1
        mord = ("rT", "r", "rL", "").index(mode)
        cond = V.endswith("c")
        vbase = V[:-1] if cond else V
        vord = ("V3t", "V3a", "V3", "V2", "V1").index(vbase)
        w = per[c]["width"]
        if np.isfinite(w) and w <= WIDTH_TOL * w_min:
            return (0, 0.0, mord, cls, form, vord, int(cond), c)    # width-tied: the declared order decides
        return (1, w if np.isfinite(w) else np.inf, mord, cls, form, vord, int(cond), c)

    ranked = sorted(tied, key=key)
    print()
    if boundary:
        print("Boundary replicates (library withholds SE; kept in every denominator):")
        for b in boundary:
            print("  ", b)
        print()
    if flagged:
        print("DIAGNOSE BEFORE SELECTION (error rate above 0.5%; declaration, readings of the rule 6):")
        for f in flagged:
            print("  ", f)
        print("The ranking below is provisional until these cells are diagnosed.\n")
    print("| rank | candidate | rule 1 label agreement (min) | rule 1 identity | rule 2 failures | score | tie width | first rule 2 failure |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    order = ranked + sorted([c for c in range(NC) if c not in ranked], key=lambda c: (-(c in passing), len(per[c]["r2_fail"]), -per[c]["score"], c))
    for i, c in enumerate(order):
        V, Kn = F.CANDIDATES[c]
        r = per[c]
        print(f"| {i + 1 if c in ranked else ''} | {V}/{Kn} | {r['r1_agree']:.4f} | {'yes' if r['r1_ident'] else 'NO'} | "
              f"{len(r['r2_fail'])} | {r['score']} | {r['width']:.4f} | {r['r2_fail'][0] if r['r2_fail'] else ''} |")
    print()
    if not ranked:
        print("WINNER: none passes rules 1 and 2 (plan section 4: the D1 table returns to plan review)")
        win = None
    else:
        win = ranked[0]
        tie_left = len(ranked) > 1 and key(ranked[0])[:-1] == key(ranked[1])[:-1]
        print(f"WINNER: {F.CANDIDATES[win][0]}/{F.CANDIDATES[win][1]} (score {per[win]['score']}, best {best}, "
              f"tied set {len(ranked)}){'; a tie remained after rule 4 and the declared list order broke it' if tie_left else ''}")
    print("\nRule 1 identity, max relative difference per variance:")
    for k, v in ident_report.items():
        print(" ", k, {x: f"{y:.1e}" for x, y in v.items()})
    for c in ([win] if win is not None else []) + [0]:
        V, Kn = F.CANDIDATES[c]
        print(f"\nD1 table, {V}/{Kn}:" + (" (on JK1 cells today's control is the raw-J cluster rule at the default"
                                            " floor 10, not the library's label)" if c == 0 else ""))
        print("| cell | estimand | R | errors | supported share | rule | coverage (99% CP) | SE ratio (99% boot) | reading |")
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for (name, est), rec in per[c]["cells"].items():
            if "rule" in rec:
                print(f"| {name} | {est} | {rec['R']} | {rec['errors']} | {rec['share']:.3f} | {rec['rule']} | {rec['cov']:.3f} "
                      f"({rec['cov_ci'][0]:.3f}, {rec['cov_ci'][1]:.3f}) | {rec['ratio']:.3f} ({rec['ratio_ci'][0]:.3f}, "
                      f"{rec['ratio_ci'][1]:.3f}) | {rec.get('reading', 'pass' if rec.get('ok') else 'FAIL')} |")
            else:
                print(f"| {name} | {est} | {rec['R']} | {rec['errors']} | {rec['share']:.3f} | (under 100 supported) | | | |")
    if "cvp_equal12x15" in data:   # reported, not a rule 1 cell
        lab = data["cvp_equal12x15"]["label"]
        print("\ncvp label share equal to today's, per candidate (reported):",
              {f"{V}/{K}": round(float(np.mean(lab[:, :, c] == lab[:, :, 0])), 3) for c, (V, K) in enumerate(F.CANDIDATES)
               if c in ([win] if win is not None else [])})
    if a.json:
        out = {"plans_head": head, "provenance": sorted(metas), "winner": None if win is None else F.CANDIDATES[win],
               "candidates": [{"candidate": F.CANDIDATES[c], "r1_agree": per[c]["r1_agree"], "r1_ident": per[c]["r1_ident"],
                               "r2_fail": per[c]["r2_fail"], "score": per[c]["score"], "width": per[c]["width"],
                               "cells": {f"{k[0]}/{k[1]}": v for k, v in per[c]["cells"].items()}} for c in range(NC)]}
        with open(a.json, "w") as fh:
            json.dump(out, fh, indent=1, default=float)


if __name__ == "__main__":
    main()
