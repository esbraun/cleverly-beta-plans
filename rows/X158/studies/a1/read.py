#!/usr/bin/env python
"""X158 A1 reader (A1-plan.md Rev 9): every gate, control and reading, as declared.

    python read.py [--results <dir>] [--pilot]

Reads ``<results>/<cell>/chunk_*.jsonl`` and prints the verdict table: refusals, the oracle
density check, C-interior with its per-draw clause and mutation controls, G1 to G4, the candidate
fix acceptance, then the readings with MCSE.  ``--pilot`` reads the contrast pilot
(``contrast-pilot``) and the designed chances of G4's general instrument at R = 4,000.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys

import numpy as np
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from law import CELLS  # noqa: E402

Z = float(norm.ppf(0.975))
MIN_GATED = 3000
MIN_FIX = 1000
REFUSAL_LIMIT = 0.01
G1_PAIRS = [(0.8, 3.5), (1.2, 3.5), (0.8, 4.0), (1.2, 4.0)]
TAIL_PAIRS = [(0.8, 4.0), (1.2, 4.0)]
TAIL_READING_PAIRS = [(0.8, 3.5), (1.2, 3.5)]
BANDS = {
    "Kish about 32": [(0.4, 0.1), (0.4, 4.9)],
    "Kish about 175": [(1.0, 0.5), (1.0, 4.5)],
}
BAND_ALARM_MATCH = {"Kish about 32": [(0.8, 4.0), (1.2, 4.0)],
                    "Kish about 175": [(0.8, 3.5), (1.2, 3.5)]}
CONTRAST_READINGS = [(0.5, 0.25), (0.5, 4.75), (1.0, 0.1)]
CINTERIOR = (0.8, 2.5)
GATED_CELLS = ("alarm-a-2000", "alarm-a-4000", "contrast", "dial")


# ------------------------------------------------------------------------------ load


class CellData:
    def __init__(self, name: str, recs: list[dict]):
        self.name = name
        self.cell = CELLS[name]
        self.refused = [r for r in recs if "refused" in r]
        self.fits = [r for r in recs if "rows" in r]
        self.n_total = len(recs)

    @property
    def refusal_rate(self) -> float:
        return len(self.refused) / self.n_total if self.n_total else float("nan")

    def pair(self, h: float, a0: float) -> dict[str, np.ndarray]:
        rows = [next(q for q in r["rows"] if q["h"] == h and q["a0"] == a0) for r in self.fits]
        keys = rows[0].keys() if rows else []
        out = {k: np.array([q[k] for q in rows]) for k in keys}
        if rows:
            T = out["T"]
            out["ct"] = (out["lo"] <= T) & (T <= out["hi"])
            out["co"] = np.abs(out["os"] - T) <= Z * out["os_se"]
            out["c0"] = np.abs(out["rt_g0"] - T) <= Z * out["rt_g0_se"]
            out["cg"] = np.abs(out["os_g0"] - T) <= Z * out["os_g0_se"]
            out["sup"] = out["label"] == "supported"
            out["s"] = (out["psi"] - out["os"]) / out["os_se"]
        return out

    def pairs(self) -> list[tuple[float, float]]:
        return [(q["h"], q["a0"]) for q in self.fits[0]["rows"]] if self.fits else []


def load(results: str) -> dict[str, CellData]:
    data = {}
    for name in CELLS:
        recs: dict[int, dict] = {}
        for path in sorted(glob.glob(os.path.join(results, name, "chunk_*.jsonl"))):
            ckpt = path[: -len(".jsonl")] + ".ckpt"
            done = set()
            if os.path.exists(ckpt):
                with open(ckpt) as fh:
                    done = {int(s) for s in fh.read().split()}
            with open(path) as fh:
                for line in fh:
                    try:
                        r = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if r["seed"] in done:
                        if r["seed"] in recs:
                            raise SystemExit(f"{name}: seed {r['seed']} appears twice")
                        recs[r["seed"]] = r
        if recs:
            bad = [s for s in recs if s not in set(CELLS[name].seeds)]
            if bad:
                raise SystemExit(f"{name}: seeds outside the declared stream: {bad[:5]}")
            data[name] = CellData(name, [recs[s] for s in sorted(recs)])
    return data


# --------------------------------------------------------------------------- helpers


def binom_mcse(p: float, m: int) -> float:
    return float(np.sqrt(p * (1 - p) / m)) if m else float("nan")


def paired(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """Mean of ``a - b`` (indicators or numbers) and its per-replicate MCSE."""
    d = a.astype(float) - b.astype(float)
    return float(d.mean()), float(d.std(ddof=1) / np.sqrt(d.size)) if d.size > 1 else np.nan


def fmt(x: float, se: float | None = None, d: int = 3) -> str:
    if x is None or not np.isfinite(x):
        return "n/a"
    s = f"{x:.{d}f}"
    return s + (f" ({se:.{d + 1}f})" if se is not None and np.isfinite(se) else "")


def classify(x: float, hi: float, lo: float, yes: str, no: str) -> str:
    return yes if x >= hi else (no if x < lo else "inconclusive")


def combine_pair(a: str, b: str) -> str:
    if a == b:
        return a
    if a == "inconclusive":
        return b
    if b == "inconclusive":
        return a
    return "conflicting"


def across(outcomes: list[str]) -> str:
    s = sorted(set(outcomes))
    return s[0] if len(s) == 1 else "mixed (" + " + ".join(s) + ")"


VERDICTS: list[tuple[str, str, str]] = []


def verdict(what: str, outcome: str, detail: str = "") -> None:
    VERDICTS.append((what, outcome, detail))


def refusal_note(cd: CellData) -> str:
    return f"refused {len(cd.refused)}/{cd.n_total} ({cd.refusal_rate:.2%})"


def too_many_refusals(*cells: CellData) -> bool:
    return any(c.refusal_rate > REFUSAL_LIMIT for c in cells)


def completeness(cd: CellData) -> str:
    return f"{cd.n_total}/{cd.cell.R} replicates" + ("" if cd.n_total == cd.cell.R else
                                                      " INCOMPLETE")


# ----------------------------------------------------------------------------- gates


def gate_coverage(cd: CellData, label: str) -> tuple[str, dict]:
    """G1 / G3: TMLE coverage among supported replicates at the four pairs."""
    per = {}
    for pr in G1_PAIRS:
        p = cd.pair(*pr)
        m = int(p["sup"].sum())
        cov = float(p["ct"][p["sup"]].mean()) if m else float("nan")
        per[pr] = dict(m=m, cov=cov, mcse=binom_mcse(cov, m), readable=m >= MIN_GATED)
        print(f"  {label} {pr}: supported {m}/{p['sup'].size}, TMLE coverage | supported "
              f"{fmt(cov, per[pr]['mcse'])}" + ("" if m >= MIN_GATED else
                                               " (fewer than 3,000: inconclusive here)"))
    readable = [v for v in per.values() if v["readable"]]
    if too_many_refusals(cd):
        out = "inconclusive (refusals above 1%)"
    elif any(v["cov"] < 0.92 for v in readable):
        out = "finding: wrong interval at a supported label (major)"
    elif len(readable) == 4 and all(v["cov"] >= 0.93 for v in readable):
        out = "alarm cleared"
    else:
        out = "inconclusive"
    # Pooled coverage across the four pairs, replicate-clustered MCSE (a reading).
    P = [cd.pair(*pr) for pr in G1_PAIRS]
    c = np.sum([(p["ct"] & p["sup"]).astype(float) for p in P], axis=0)
    m = np.sum([p["sup"].astype(float) for p in P], axis=0)
    pooled = c.sum() / m.sum()
    R = c.size
    se = np.sqrt(np.sum((c - pooled * m) ** 2) * R / (R - 1)) / m.sum()
    print(f"  {label} pooled coverage | supported across the four pairs (reading): "
          f"{fmt(pooled, se)} over {int(m.sum())} pair-replicates")
    return out, per


def g2(cd: CellData, g1: dict) -> str:
    gated = [pr for pr, v in g1.items() if v["readable"] and v["cov"] < 0.92]
    for pr in G1_PAIRS:
        p = cd.pair(*pr)
        s = p["sup"]
        gap, se = paired(p["co"][s], p["ct"][s])
        os_cov = float(p["co"][s].mean())
        if gap >= 0.05 and os_cov >= 0.93:
            kind = "TMLE substitution (fix to the estimator)"
        elif gap >= 0.05:
            kind = "both (estimator; label answers the influence-curve shortfall)"
        elif gap < 0.02 and os_cov < 0.93:
            kind = "influence curve (fix to the label)"
        else:
            kind = "both named, reported"
        tag = "gated" if pr in gated else "not gated (G1 no shortfall here)"
        print(f"  G2 {pr} [{tag}]: one-step | supported {fmt(os_cov, binom_mcse(os_cov, s.sum()))}"
              f", paired gap {fmt(gap, se)} -> {kind}")
        g1[pr].update(gap=gap, os=os_cov)
    if not gated:
        return "not read (G1 finds no shortfall at a readable pair)"
    if too_many_refusals(cd):
        return "inconclusive (refusals above 1%)"
    est = any(g1[pr]["gap"] >= 0.05 for pr in gated)
    lab = any(g1[pr]["os"] < 0.93 for pr in gated)
    if est and lab:
        return "fix to the estimator; the label clause also applies (one-step below 0.93)"
    if est:
        return "fix to the estimator (TMLE substitution)"
    if lab:
        return "label clause: the influence curve; the fix goes to the label"
    return "both named, reported (no gap at least 0.05, no one-step below 0.93)"


def pair_outcome(d: float, ds: float, enough: bool = True) -> str:
    """One tail pair: ``d`` (0.05 / 0.02) and ``ds`` (0.06 / 0.02), combined (the nine cases)."""
    if not enough:
        return "inconclusive"
    od = classify(d, 0.05, 0.02, "tail-attributed", "not tail-attributed")
    o_s = classify(ds, 0.06, 0.02, "tail-attributed", "not tail-attributed")
    return combine_pair(od, o_s)


def tail_reading(outs: list[str]) -> str:
    """Across the pairs: common or mixed outcome, and what it reads as."""
    s = set(outs)
    if s <= {"not tail-attributed", "inconclusive"} and "not tail-attributed" in s:
        return "no tail-specific gap shown"
    if s == {"inconclusive"}:
        return "inconclusive"
    return "finding to diagnose (tail-attributed or conflicting involved)"


def band_reading(outs: list[str]) -> str:
    """G4 general, one Kish band: its pairs' common outcome or "mixed", and what it reads as."""
    s = set(outs)
    if s == {"general"}:
        return "general"
    if s == {"not general"}:
        return "not general"
    if s == {"inconclusive"}:
        return "inconclusive"
    if s == {"not general", "inconclusive"}:
        return "mixed (not general + inconclusive) -> no general defect shown at this Kish"
    return f"{across(outs)} -> general defect at one pair of this band: finding to diagnose"


def g4_tail(alarm: CellData, dial: CellData) -> str:
    def per_pair(pr):
        pa, pd_ = alarm.pair(*pr), dial.pair(*pr)
        ga, sa = paired(pa["co"], pa["ct"])
        gd, sd = paired(pd_["co"], pd_["ct"])
        d, dse = ga - gd, float(np.hypot(sa, sd))
        s_a, s_d = float(pa["s"].mean()), float(pd_["s"].mean())
        ds = s_a - s_d
        dsse = float(np.hypot(pa["s"].std(ddof=1) / np.sqrt(pa["s"].size),
                              pd_["s"].std(ddof=1) / np.sqrt(pd_["s"].size)))
        enough = pa["s"].size >= MIN_GATED and pd_["s"].size >= MIN_GATED
        od = classify(d, 0.05, 0.02, "tail-attributed", "not tail-attributed") if enough \
            else "inconclusive"
        o_s = classify(ds, 0.06, 0.02, "tail-attributed", "not tail-attributed") if enough \
            else "inconclusive"
        out = pair_outcome(d, ds, enough)
        sup_gap, sup_se = paired(pa["co"][pa["sup"]], pa["ct"][pa["sup"]])
        print(f"  {pr}: alarm gap {fmt(ga, sa)} (supported-conditional {fmt(sup_gap, sup_se)}), "
              f"dial gap {fmt(gd, sd)}; d {fmt(d, dse)} -> {od}; s alarm {s_a:+.3f} dial "
              f"{s_d:+.3f}, ds {fmt(ds, dsse)} -> {o_s}; pair: {out}"
              + ("" if enough else " (fewer than 3,000 replicates)"))
        return out

    print("  G4 tail, gated dose-4.0 pairs (all replicates):")
    outs = [per_pair(pr) for pr in TAIL_PAIRS]
    gated = across(outs)
    res = "inconclusive (refusals above 1%)" if too_many_refusals(alarm, dial) else \
        f"{gated} -> {tail_reading(outs)}"
    print("  G4 tail, (x, 3.5) pairs (readings; Kish not matched):")
    outs35 = [per_pair(pr) for pr in TAIL_READING_PAIRS]
    verdict("G4 tail reading, (x, 3.5) pairs", f"{across(outs35)} -> {tail_reading(outs35)}",
            "reading")
    return res


def g4_general(contrast: CellData, alarm: CellData | None) -> dict[str, str]:
    res = {}
    for band, prs in BANDS.items():
        outs = []
        for pr in prs:
            p = contrast.pair(*pr)
            gap, se = paired(p["co"], p["ct"])
            enough = p["co"].size >= MIN_GATED
            o = classify(gap, 0.05, 0.02, "general", "not general") if enough else "inconclusive"
            outs.append(o)
            print(f"  {band} {pr}: TMLE {fmt(float(p['ct'].mean()))}, one-step "
                  f"{fmt(float(p['co'].mean()))}, gap {fmt(gap, se)} -> {o}"
                  + ("" if enough else " (fewer than 3,000 replicates)"))
            if alarm is not None:
                for apr in BAND_ALARM_MATCH[band]:
                    q = alarm.pair(*apr)
                    ag, ase = paired(q["co"], q["ct"])
                    print(f"      law-attributed (reading): alarm {apr} gap {fmt(ag)} minus "
                          f"contrast gap = {fmt(ag - gap, float(np.hypot(ase, se)))}")
        res[band] = ("inconclusive (refusals above 1%)" if too_many_refusals(contrast)
                     else band_reading(outs))
    return res


def c_interior(cd: CellData) -> None:
    p = cd.pair(*CINTERIOR)
    cov = float(p["ct"].mean())
    gap, se = paired(p["co"], p["ct"])
    per_draw = {k: float(np.median(np.abs(p["psi"] - p[k]) / p["os_se"]))
                for k in ("os", "noR", "flip")}
    ok = cov >= 0.93 and abs(gap) < 0.02 and per_draw["os"] < 0.1
    verdict("C-interior (0.8, 2.5), alarm (a) n = 2,000", "pass" if ok else "STUDY INVALID",
            f"TMLE coverage {fmt(cov, binom_mcse(cov, p['ct'].size))}, paired gap "
            f"{fmt(gap, se, 4)}, per-draw median {per_draw['os']:.4f} over {p['ct'].size}")
    for k, lab in (("noR", "without the residual"), ("flip", "residual sign flipped")):
        fails = per_draw[k] >= 0.1
        verdict(f"C-interior control: one-step {lab}",
                "fails as it should" if fails else "DID NOT FAIL: STUDY INVALID",
                f"per-draw median {per_draw[k]:.3f}")


def density(data: dict[str, CellData]) -> None:
    for name, cd in data.items():
        st = np.array([r["dens"]["stat"] for r in cd.fits])
        mx = np.array([r["dens"]["max"] for r in cd.fits])
        q = np.percentile(st, [0, 25, 50, 75, 100])
        desc = (f"per-fit statistic min {q[0]:.3%} q1 {q[1]:.3%} median {q[2]:.3%} q3 {q[3]:.3%}"
                f" max {q[4]:.3%}; per-fit max ratio error median {np.median(mx):.2f}, "
                f"max {mx.max():.2f}")
        if cd.cell.oracle:
            verdict(f"Oracle density check: {name}", "pass" if q[2] < 0.10 else "FAIL (stop)",
                    desc)
        else:
            verdict(f"Density error (reading): {name}", "reading", desc)


def fix_acceptance(cd: CellData) -> str:
    outs = []
    for pr in G1_PAIRS:
        p = cd.pair(*pr)
        sel = p["node_kish"] >= 50
        m = int(sel.sum())
        cov = float(p["ct"][sel].mean()) if m else float("nan")
        o = ("inconclusive" if m < MIN_FIX else ("reaches 0.93" if cov >= 0.93 else "below 0.93"))
        outs.append(o)
        print(f"  fix {pr}: node Kish >= 50 in {m}/{sel.size}, TMLE coverage among them "
              f"{fmt(cov, binom_mcse(cov, m))} -> {o}")
    if too_many_refusals(cd):
        return "inconclusive (refusals above 1%)"
    if "below 0.93" in outs:
        return "node-Kish label not accepted"
    if all(o == "reaches 0.93" for o in outs):
        return "node-Kish label accepted"
    return "inconclusive"


# -------------------------------------------------------------------------- readings


def readings(data: dict[str, CellData]) -> None:
    print("\nREADINGS (with MCSE; cells of 1,600 replicates are reported, not narrated)")
    hdr = ("pair", "R", "sup", "TMLE all", "TMLE|sup", "1-step all", "gap all", "gap|sup",
           "s mean", "Kish smp", "Kish node", "Kish pop", "g0 rt-psi", "g0 flips")
    for name, cd in data.items():
        print(f"\n[{name}] {completeness(cd)}, {refusal_note(cd)}; role: {cd.cell.role}")
        print("  " + " | ".join(hdr))
        for pr in cd.pairs():
            p = cd.pair(*pr)
            R = p["ct"].size
            s = p["sup"]
            ms = int(s.sum())
            cs = float(p["ct"][s].mean()) if ms else np.nan
            ga, gse = paired(p["co"], p["ct"])
            gs, gsse = paired(p["co"][s], p["ct"][s]) if ms > 1 else (np.nan, np.nan)
            move = np.std(p["rt_g0"] - p["psi"], ddof=1) / np.std(p["os"], ddof=1)
            flips = float(np.mean(p["c0"] != p["ct"]))
            print("  " + " | ".join([
                f"{pr}", str(R), f"{ms / R:.0%}",
                fmt(float(p["ct"].mean()), binom_mcse(float(p["ct"].mean()), R)),
                fmt(cs, binom_mcse(cs, ms)),
                fmt(float(p["co"].mean()), binom_mcse(float(p["co"].mean()), R)),
                fmt(ga, gse), fmt(gs, gsse),
                f"{p['s'].mean():+.3f} ({p['s'].std(ddof=1) / np.sqrt(R):.3f})",
                f"{np.median(p['kish']):.0f}", f"{np.median(p['node_kish']):.0f}",
                f"{p['pop_kish'][0]:.1f}", f"{move:.4f}", f"{flips:.2%}",
            ]))


def pilot(cd: CellData) -> None:
    """Designed chances of G4's general instrument at R = 4,000, plug-in from the pilot."""
    print(f"\nCONTRAST PILOT ({completeness(cd)}, {refusal_note(cd)})")
    R = 4000
    for band, prs in BANDS.items():
        probs = []
        for pr in prs:
            p = cd.pair(*pr)
            gap, se = paired(p["co"], p["ct"])
            sd = se * np.sqrt(p["co"].size)
            s4 = max(sd / np.sqrt(R), 1e-12)
            pg = 1 - norm.cdf((0.05 - gap) / s4)
            pn = norm.cdf((0.02 - gap) / s4)
            probs.append((pg, pn, 1 - pg - pn))
            print(f"  {band} {pr}: pilot gap {fmt(gap, se)}, TMLE {p['ct'].mean():.3f}, "
                  f"one-step {p['co'].mean():.3f}; at R = 4,000: general {pg:.3f}, "
                  f"not general {pn:.3f}, inconclusive {1 - pg - pn:.3f}")
        (g1, n1, i1), (g2_, n2, i2) = probs
        print(f"  {band} band (pairs taken as independent): common general {g1 * g2_:.3f}, "
              f"common not general {n1 * n2:.3f}, common inconclusive {i1 * i2:.3f}, "
              f"mixed not general + inconclusive {n1 * i2 + i1 * n2:.3f}, mixed involving "
              f"general {g1 * (n2 + i2) + g2_ * (n1 + i1):.3f}")
    for pr in CONTRAST_READINGS:
        p = cd.pair(*pr)
        gap, se = paired(p["co"], p["ct"])
        print(f"  reading {pr}: TMLE {p['ct'].mean():.3f}, gap {fmt(gap, se)}, supported "
              f"{p['sup'].mean():.0%}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(HERE, "results"))
    ap.add_argument("--pilot", action="store_true")
    args = ap.parse_args(argv)
    data = load(args.results)
    if args.pilot:
        if "contrast-pilot" not in data:
            raise SystemExit("no contrast-pilot results")
        pilot(data["contrast-pilot"])
        return 0
    data.pop("contrast-pilot", None)
    print("CELLS")
    for name in CELLS:
        if name in data:
            print(f"  {name}: {completeness(data[name])}, {refusal_note(data[name])}"
                  + (" (gated: above 1% makes its gates inconclusive)"
                     if name in GATED_CELLS and data[name].refusal_rate > REFUSAL_LIMIT else ""))
        elif name != "contrast-pilot":
            print(f"  {name}: no results")
    density(data)
    a2 = data.get("alarm-a-2000")
    if a2:
        c_interior(a2)
        print("\nG1 (alarm (a), n = 2,000)")
        g1_out, g1 = gate_coverage(a2, "G1")
        verdict("G1: do supported pairs cover?", g1_out)
        print("G2")
        verdict("G2: what drives it?", g2(a2, g1))
    a4 = data.get("alarm-a-4000")
    if a4:
        print("\nG3 (alarm (a), n = 4,000)")
        verdict("G3: does it survive at n = 4,000?", gate_coverage(a4, "G3")[0])
        print("Candidate fix acceptance (node-Kish label)")
        verdict("Fix acceptance: node-Kish label", fix_acceptance(a4))
    if a2 and "dial" in data:
        print("\nG4 tail (dial n = 900 against alarm n = 2,000)")
        verdict("G4 tail (dose-4.0 pairs)", g4_tail(a2, data["dial"]))
    if "contrast" in data:
        print("\nG4 general (contrast law, n = 2,000)")
        for band, r in g4_general(data["contrast"], a2).items():
            verdict(f"G4 general, {band}", r)
    readings(data)
    print("\nVERDICT TABLE")
    w = max(len(v[0]) for v in VERDICTS) if VERDICTS else 10
    for what, outcome, detail in VERDICTS:
        print(f"  {what:<{w}}  {outcome}" + (f"  [{detail}]" if detail else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
