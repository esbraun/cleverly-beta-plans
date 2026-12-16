#!/usr/bin/env python
"""X158-F6 acceptance-study reader (declaration.md, "Rules").

    python read.py [--results <dir>]

Reads ``<results>/<cell>/chunk_*.jsonl`` (and ``<results>/<cell>-confirm/`` when the
confirmation block ran) and prints, in order: completeness and refusals, the validity and
interval-identity checks, the oracle density check, C-interior with its controls, G1's screen per pair,
the band rule at the provisional floor 60 (and, only if 60 does not pass, at 80 and 120 and then
on the confirmation block), one-sided miss rates per pair and band, the readings, and the verdict
table.

The coverage indicator is the fixed TMLE's own interval, ``lo <= T <= hi``; a missing interval
counts as a miss.  A miss is "below" when ``hi < T`` (the estimate is low) and "above" when
``lo > T``.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from dataclasses import dataclass

import numpy as np
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from law import CELLS, FLOOR  # noqa: E402

Z = float(norm.ppf(0.975))
TARGET = 0.93
FINDING = 0.92
MAX_MCSE = 0.01
MIN_BAND = 900
MIN_GATED = 3000
REFUSAL_LIMIT = 0.01
VALIDITY_TOL = 1e-10
KISH_TOL = 1e-9
INTERVAL_TOL = 1e-9
DENSITY_BOUND = 0.10
PER_DRAW_BOUND = 0.1
EDGES = (30.0, 45.0, 60.0, 80.0, 120.0, 200.0, np.inf)
FALLBACK_FLOORS = (80.0, 120.0)
C_INTERIOR = ("alarm-a-2000", 0.8, 2.5)
#: Cells whose label never reads "supported" (the linear fluctuation is not a registered
#: supported configuration): read only, outside G1's screen, the band rule and the floor
#: decision (design review finding 4).
READING_ONLY = ("alarm-a-lin",)
#: The family-wise false-fail rate the per-band clause allows at a true 0.93 in every band.
BAND_ALPHA = 0.05
IND_PSI_TOL = 1e-5
IND_TOL = 1e-7


# ------------------------------------------------------------------------------ load


@dataclass
class CellData:
    name: str
    fits: list[dict]
    refused: list[dict]
    confirm: bool = False

    @property
    def cell(self):
        return CELLS[self.name]

    @property
    def n_total(self) -> int:
        return len(self.fits) + len(self.refused)

    @property
    def refusal_rate(self) -> float:
        return len(self.refused) / self.n_total if self.n_total else float("nan")

    def keys(self) -> list[tuple]:
        return [(q["h"], q["a0"], q["stratum"]) for q in self.fits[0]["rows"]] if self.fits else []

    def rows(self) -> list[tuple[int, dict]]:
        """Every (replicate index, pair record) of the cell."""
        return [(i, q) for i, r in enumerate(self.fits) for q in r["rows"]]

    def pair(self, key: tuple) -> dict[str, np.ndarray]:
        recs = [next(q for q in r["rows"] if (q["h"], q["a0"], q["stratum"]) == key)
                for r in self.fits]
        out = {k: np.array([q.get(k) for q in recs]) for k in recs[0]}
        return with_indicators(out)


def with_indicators(p: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    T = p["T"].astype(float)
    lo, hi = p["lo"].astype(float), p["hi"].astype(float)
    p["ct"] = (lo <= T) & (T <= hi)  # NaN compares False: a missing interval is a miss
    p["below"] = hi < T
    p["above"] = lo > T
    p["sup"] = p["label"] == "supported"
    p["co"] = np.abs(p["os"].astype(float) - T) <= Z * p["os_se"].astype(float)
    return p


def load(results: str) -> dict[tuple[str, bool], CellData]:
    data = {}
    for name, cell in CELLS.items():
        for confirm in (False, True):
            folder = os.path.join(results, name + ("-confirm" if confirm else ""))
            recs: dict[int, dict] = {}
            for path in sorted(glob.glob(os.path.join(folder, "chunk_*.jsonl"))):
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
                            continue  # a line cut by a restart; its seed is not in the ckpt
                        if r["seed"] not in done:
                            continue
                        if r["seed"] in recs:
                            raise SystemExit(f"{folder}: seed {r['seed']} appears twice")
                        if r.get("cell", name) != name:
                            raise SystemExit(f"{folder}: record of cell {r['cell']}")
                        recs[r["seed"]] = r
            if not recs:
                continue
            stream = set(cell.seeds(confirm))
            bad = sorted(s for s in recs if s not in stream)
            if bad:
                raise SystemExit(f"{folder}: seeds outside the declared stream: {bad[:5]}")
            ordered = [recs[s] for s in sorted(recs)]
            data[(name, confirm)] = CellData(
                name, [r for r in ordered if "refused" not in r],
                [r for r in ordered if "refused" in r], confirm)
    return data


# --------------------------------------------------------------------------- helpers


def binom_mcse(p: float, m: int) -> float:
    return float(np.sqrt(p * (1 - p) / m)) if m and np.isfinite(p) else float("nan")


def clustered(c: np.ndarray, m: np.ndarray) -> tuple[float, float]:
    """Pooled proportion ``sum c / sum m`` over replicates and its replicate-clustered MCSE."""
    tot = m.sum()
    if tot == 0:
        return float("nan"), float("inf")
    p = c.sum() / tot
    R = int((m > 0).sum())
    if R < 2:
        return float(p), float("inf")
    keep = m > 0
    se = np.sqrt(np.sum((c[keep] - p * m[keep]) ** 2) * R / (R - 1)) / tot
    return float(p), float(se)


def fmt(x: float, se: float | None = None, d: int = 3) -> str:
    if x is None or not np.isfinite(x):
        return "n/a"
    s = f"{x:.{d}f}"
    return s + (f" ({se:.{d + 1}f})" if se is not None and np.isfinite(se) else "")


def band_name(lo: float, hi: float) -> str:
    return f"[{lo:g}, {'inf' if hi == np.inf else f'{hi:g}'})"


VERDICTS: list[tuple[str, str, str]] = []


def verdict(what: str, outcome: str, detail: str = "") -> None:
    VERDICTS.append((what, outcome, detail))


def completeness(cd: CellData) -> str:
    return f"{cd.n_total}/{cd.cell.R} replicates" + ("" if cd.n_total == cd.cell.R
                                                      else " INCOMPLETE")


# ------------------------------------------------------------------- study validity


def validity(data: dict[str, CellData]) -> None:
    worst_v = worst_k = worst_i = worst_r = worst_p = 0.0
    n_rows = 0
    for cd in data.values():
        for _, q in cd.rows():
            n_rows += 1
            worst_v = max(worst_v, abs(q["validity_diff"]))
            worst_k = max(worst_k, abs(q["kish_diff"]))
            worst_p = max(worst_p, abs(q["ind_psi_diff"]))
            worst_r = max(worst_r, abs(q["ind_se_diff"]))
            if np.isfinite(q["se"]):
                worst_i = max(worst_i, abs(q["lo"] - (q["psi"] - Z * q["se"])),
                              abs(q["hi"] - (q["psi"] + Z * q["se"])))
    if n_rows == 0:
        verdict("Validity: records read", "STUDY INVALID", "no pair records found")
        return
    ok = worst_v <= VALIDITY_TOL and worst_k <= KISH_TOL
    verdict("Validity: target_pair and node Kish reproduce the library",
            "pass" if ok else "STUDY INVALID",
            f"max estimate diff {worst_v:.1e}, max Kish relative diff {worst_k:.1e}")
    verdict("Validity: the independent reimplementation reproduces the library's psi and SE",
            "pass" if worst_p <= IND_PSI_TOL and worst_r <= IND_TOL else "STUDY INVALID",
            f"max psi abs diff {worst_p:.1e}, max SE rel diff {worst_r:.1e}")
    verdict("Interval identity: interval = psi +- z se on every pair",
            "pass" if worst_i <= INTERVAL_TOL else "STUDY INVALID", f"max diff {worst_i:.1e}")


def density(data: dict[str, CellData]) -> None:
    for name, cd in data.items():
        if not cd.cell.oracle_density:
            continue
        st = np.array([r["dens"]["stat"] for r in cd.fits])
        nd = np.array([r["dens"]["node_max"] for r in cd.fits])
        q = np.percentile(st, [0, 50, 100])
        qn = np.percentile(nd, [0, 50, 100])
        verdict(f"Oracle density check: {name}",
                "pass" if q[1] < DENSITY_BOUND and qn[1] < DENSITY_BOUND else "FAIL (stop)",
                f"per-fit statistic min {q[0]:.2%} median {q[1]:.2%} max {q[2]:.2%}; "
                f"worst weighted node min {qn[0]:.2%} median {qn[1]:.2%} max {qn[2]:.2%}")


def c_interior(cd: CellData) -> None:
    _, h, a0 = C_INTERIOR
    p = cd.pair((h, a0, None))
    cov = float(p["ct"].mean())
    gap = float(np.mean(p["co"].astype(float) - p["ct"].astype(float)))
    per = {k: float(np.median(np.abs(p["psi"] - p[k]) / p["os_se"]))
           for k in ("os", "noR", "flip")}
    ok = cov >= TARGET and abs(gap) < 0.02 and per["os"] < PER_DRAW_BOUND
    verdict(f"C-interior ({h}, {a0}), alarm (a) n = 2,000", "pass" if ok else "STUDY INVALID",
            f"TMLE coverage {fmt(cov, binom_mcse(cov, p['ct'].size))}, one-step minus TMLE "
            f"{gap:+.4f}, per-draw median {per['os']:.4f}")
    for k, lab in (("noR", "without the residual"), ("flip", "residual sign flipped")):
        verdict(f"C-interior control: one-step {lab}",
                "fails as it should" if per[k] >= PER_DRAW_BOUND
                else "DID NOT FAIL: STUDY INVALID", f"per-draw median {per[k]:.3f}")


# ------------------------------------------------------------------------------- G1


def g1_pair(cd: CellData, key: tuple) -> tuple[str, str]:
    """G1's screen at one pair (design review finding 1): a clear shortfall is a finding.

    Every pair is screened on its supported fits, whatever share of the fits they are.  A
    finding is coverage + 2 MCSE below 0.92; coverage at or above 0.93 is "at target"; the zone
    between is reported and does not block.  Acceptance rests on the band rule.
    """
    p = cd.pair(key)
    sel = p["sup"]
    m, R = int(sel.sum()), sel.size
    cov = float(p["ct"][sel].mean()) if m else float("nan")
    se = binom_mcse(cov, m)
    below = float(p["below"][sel].mean()) if m else float("nan")
    above = float(p["above"][sel].mean()) if m else float("nan")
    detail = (f"supported {m}/{R} ({m / R if R else 0:.0%}), coverage {fmt(cov, se)}, miss "
              f"below {fmt(below)} above {fmt(above)}")
    if cd.refusal_rate > REFUSAL_LIMIT:
        return "inconclusive (refusals above 1%)", detail
    if not m:
        return "no supported fits", detail
    if cov + 2 * se < FINDING:
        return "finding (coverage + 2 MCSE below 0.92)", detail
    if cov >= TARGET:
        return "at target", detail
    return "reported (0.92 zone, does not block)", detail


def g1(data: dict[str, CellData]) -> str:
    print("\nG1 screen per pair (supported-conditional coverage of the fixed TMLE's interval)")
    outs = []
    for name, cd in data.items():
        if name in READING_ONLY:
            continue
        for key in cd.keys():
            o, d = g1_pair(cd, key)
            outs.append(o)
            h, a0, s = key
            print(f"  {name} ({h}, {a0}{'' if s is None else ', ' + s}): {o}; {d}")
    if any(o.startswith("finding") for o in outs):
        return "finding: a pair under-covers"
    if any(o.startswith("inconclusive") for o in outs):
        return "inconclusive (refusals)"
    return "no finding"


# ------------------------------------------------------------------------- band rule


def band_arrays(cd: CellData, supported_only: bool = False) -> dict[str, np.ndarray]:
    """Per pair record: replicate index, node Kish, covered, below, above."""
    rep, k, ct, bl, ab = [], [], [], [], []
    for i, q in cd.rows():
        if supported_only and q["label"] != "supported":
            continue
        rep.append(i)
        k.append(q["kish"])
        T, lo, hi = q["T"], q["lo"], q["hi"]
        if lo is None or hi is None or not (np.isfinite(lo) and np.isfinite(hi)):
            ct.append(False)  # a missing interval is a miss, on neither side
            bl.append(False)
            ab.append(False)
            continue
        ct.append(bool(lo <= T <= hi))
        bl.append(bool(hi < T))
        ab.append(bool(lo > T))
    return dict(rep=np.array(rep, dtype=int), kish=np.array(k, dtype=float),
                ct=np.array(ct), below=np.array(bl), above=np.array(ab), R=len(cd.fits))


def band_stat(arr: dict, mask: np.ndarray) -> dict:
    R = arr["R"]
    m = np.bincount(arr["rep"][mask], minlength=R).astype(float)
    c = np.bincount(arr["rep"][mask], weights=arr["ct"][mask].astype(float), minlength=R)
    est, se = clustered(c, m)
    n = int(mask.sum())
    return dict(n=n, est=est, se=se,
                below=float(arr["below"][mask].mean()) if n else float("nan"),
                above=float(arr["above"][mask].mean()) if n else float("nan"))


def merged_bands(arr: dict, F: float) -> list[tuple[float, float]]:
    """The bands at or above ``F``, a band under 900 fits merged with its neighbour.

    A thin band merges upward; the top band, if thin, merges downward.  Merging never crosses
    ``F``: bands below it are not read here.  A cell with fewer than 900 fits at or above ``F``
    in total keeps one band (read, and blocked if its MCSE exceeds 0.01).
    """
    edges = [e for e in EDGES if e >= F]
    if edges[0] != F:
        edges = [F, *edges]
    bands = list(zip(edges[:-1], edges[1:]))
    count = [int(((arr["kish"] >= lo) & (arr["kish"] < hi)).sum()) for lo, hi in bands]
    i = 0
    while i < len(bands) and len(bands) > 1:
        if count[i] >= MIN_BAND:
            i += 1
            continue
        j = i + 1 if i + 1 < len(bands) else i - 1
        a, b = sorted((i, j))
        bands[a:b + 1] = [(bands[a][0], bands[b][1])]
        count[a:b + 1] = [count[a] + count[b]]
        i = a
    return [(lo, hi) for (lo, hi), n in zip(bands, count) if n > 0]


def band_rule(data: dict[str, CellData], F: float, label: str) -> tuple[str, list[str]]:
    """The band rule at ``F`` (design review finding 2): per-band and pooled clauses.

    Per band (each cell's merged bands at or above ``F``, reading-only cells left out): an MCSE
    above 0.01, refusals above 1% or a cell with no fits at or above ``F`` are inconclusive; a
    band fails when coverage + z_B MCSE < 0.93, with z_B the one-sided Bonferroni quantile at
    ``BAND_ALPHA`` over the B bands read, so a true 0.93 in every band fails the clause with
    probability at most 5%.  Pooled: every fit with node Kish in [F, 2F) in every read cell,
    clustered by seed (paired cells share seeds), fails when coverage + MCSE < 0.93.  The upper
    end keeps the well-covered high-Kish fits from diluting a shortfall near the floor
    (re-check finding 4).
    """
    print(f"\nBand rule at F = {F:g} ({label}): cell | band: fits, coverage (MCSE), miss below"
          " / above")
    bad, read = [], []
    pc: dict[int, float] = {}
    pm: dict[int, float] = {}
    for name, cd in data.items():
        if name in READING_ONLY:
            continue
        arr = band_arrays(cd)
        seeds = np.array([r["seed"] for r in cd.fits], dtype=int)
        near_f = (arr["kish"] >= F) & (arr["kish"] < 2 * F)
        for sd, c in zip(seeds[arr["rep"][near_f]], arr["ct"][near_f]):
            pm[sd] = pm.get(sd, 0.0) + 1.0
            pc[sd] = pc.get(sd, 0.0) + float(c)
        bands = merged_bands(arr, F)
        parts = []
        if cd.refusal_rate > REFUSAL_LIMIT:
            bad.append(f"{name} inconclusive (refusals above 1%)")
        if not bands:
            bad.append(f"{name} inconclusive (no fits at or above F)")
        for lo, hi in bands:
            s = band_stat(arr, (arr["kish"] >= lo) & (arr["kish"] < hi))
            parts.append(f"{band_name(lo, hi)} {s['n']} {fmt(s['est'], s['se'])} "
                         f"{fmt(s['below'])}/{fmt(s['above'])}")
            read.append((name, lo, hi, s))
        print(f"  {name}: " + (" | ".join(parts) if parts else "no fits at or above F"))
    zb = float(norm.ppf(1 - BAND_ALPHA / max(len(read), 1)))
    for name, lo, hi, s in read:
        if s["se"] > MAX_MCSE:
            bad.append(f"{name} {band_name(lo, hi)} {fmt(s['est'], s['se'])} inconclusive")
        elif s["est"] + zb * s["se"] < TARGET:
            bad.append(f"{name} {band_name(lo, hi)} {fmt(s['est'], s['se'])} fails")
    keys = sorted(pm)
    est, se = clustered(np.array([pc[k] for k in keys]), np.array([pm[k] for k in keys]))
    print(f"  per-band clause: {len(read)} bands, z_B = {zb:.2f}; pooled in [F, 2F): "
          f"{int(sum(pm.values()))} fits over {len(keys)} seeds, coverage {fmt(est, se, 4)}")
    if not keys:
        bad.append("pooled inconclusive (no fits in [F, 2F))")
    elif est + se < TARGET:
        bad.append(f"pooled {fmt(est, se, 4)} fails")
    if not bad:
        return "pass", bad
    if any(b.endswith("fails") for b in bad):
        return "fails", bad
    return "inconclusive (blocks)", bad


def band_readings(data: dict[str, CellData]) -> None:
    """Unmerged bands from 30, all fits and supported fits (readings; [45, 60) included)."""
    print("\nBand readings (unmerged; all fits, then supported fits only): band: fits, "
          "coverage (MCSE), miss below / above")
    for name, cd in data.items():
        for sup in (False, True):
            arr = band_arrays(cd, supported_only=sup)
            parts = []
            for lo, hi in zip(EDGES[:-1], EDGES[1:]):
                mask = (arr["kish"] >= lo) & (arr["kish"] < hi)
                if mask.sum():
                    s = band_stat(arr, mask)
                    parts.append(f"{band_name(lo, hi)} {s['n']} {fmt(s['est'], s['se'])} "
                                 f"{fmt(s['below'])}/{fmt(s['above'])}")
            print(f"  {name} [{'supported' if sup else 'all'}]: " + " | ".join(parts))


def floor_decision(main: dict[str, CellData], confirm: dict[str, CellData]) -> None:
    out60, bad = band_rule(main, FLOOR, "provisional floor")
    verdict(f"Band rule at the provisional floor {FLOOR:g}", out60, "; ".join(bad))
    if out60 == "pass":
        verdict("Floor", f"{FLOOR:g} accepted", "no re-measure, no confirmation block")
        return
    chosen, outs = None, [out60]
    for F in FALLBACK_FLOORS:
        o, b = band_rule(main, F, "re-measure on this study's data")
        verdict(f"Band rule at F = {F:g} (re-measure)", o, "; ".join(b))
        outs.append(o)
        if o == "pass":
            chosen = F
            break
    if chosen is None:
        verdict("Floor", "no F in {60, 80, 120} passes: " + (
            "finding, back to the plan" if outs[-1] == "fails" else
            "inconclusive at 120 (not acceptance), back to the plan"))
        return
    if not confirm:
        verdict("Floor", f"candidate {chosen:g}: confirmation block not run yet",
                "driver.py --confirm on every cell, then read again")
        return
    missing = [n for n in main if n not in confirm]
    o, b = band_rule(confirm, chosen, "confirmation block")
    if missing:
        o = "inconclusive (confirmation block incomplete: " + ", ".join(missing) + ")"
    verdict(f"Band rule at F = {chosen:g} on the confirmation block", o, "; ".join(b))
    verdict("Floor", f"{chosen:g} confirmed" if o == "pass" else
            f"candidate {chosen:g} not confirmed: finding, back to the plan")


# -------------------------------------------------------------------------- readings


def readings(data: dict[str, CellData]) -> None:
    print("\nREADINGS per pair (all fits unless marked): R | supported | coverage all | "
          "coverage | supported | below / above (all) | one-step all | oracle-g one-step | "
          "node Kish median | population Kish")
    for name, cd in data.items():
        print(f"\n[{name}] {completeness(cd)}, refused {len(cd.refused)}")
        for key in cd.keys():
            p = cd.pair(key)
            R = p["ct"].size
            s = p["sup"]
            ms = int(s.sum())
            ca = float(p["ct"].mean())
            cs = float(p["ct"][s].mean()) if ms else float("nan")
            co = float(p["co"].mean())
            og = "-"
            if "os_g0" in p and p["os_g0"][0] is not None:
                cg = np.abs(p["os_g0"].astype(float) - p["T"]) <= Z * p["os_g0_se"].astype(float)
                og = fmt(float(cg.mean()))
            h, a0, st = key
            print(f"  ({h}, {a0}{'' if st is None else ', ' + st}) | {R} | {ms / R:.0%} | "
                  f"{fmt(ca, binom_mcse(ca, R))} | {fmt(cs, binom_mcse(cs, ms))} | "
                  f"{p['below'].mean():.3f} / {p['above'].mean():.3f} | {fmt(co)} | {og} | "
                  f"{np.median(p['kish'].astype(float)):.0f} | {float(p['pop_kish'][0]):.1f}")
    base = data.get("alarm-a-2000")
    if base is None:
        return
    print("\nPaired readings against alarm (a) n = 2,000 (same seeds and doses): coverage "
          "difference, all fits, per-replicate MCSE")
    for other in ("alarm-a-lin", "alarm-mis-2000"):
        cd = data.get(other)
        if cd is None:
            continue
        seeds = {r["seed"] for r in cd.fits} & {r["seed"] for r in base.fits}
        for key in base.keys():
            a = {r["seed"]: next(q for q in r["rows"] if (q["h"], q["a0"], q["stratum"]) == key)
                 for r in base.fits if r["seed"] in seeds}
            b = {r["seed"]: next(q for q in r["rows"] if (q["h"], q["a0"], q["stratum"]) == key)
                 for r in cd.fits if r["seed"] in seeds}
            d = np.array([float(b[s]["lo"] <= b[s]["T"] <= b[s]["hi"])
                          - float(a[s]["lo"] <= a[s]["T"] <= a[s]["hi"]) for s in sorted(seeds)])
            if d.size > 1:
                print(f"  {other} minus alarm-a-2000 {key[:2]}: "
                      f"{fmt(float(d.mean()), float(d.std(ddof=1) / np.sqrt(d.size)), 4)}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(HERE, "results"))
    args = ap.parse_args(argv)
    loaded = load(args.results)
    main_data = {n: cd for (n, c), cd in loaded.items() if not c}
    confirm = {n: cd for (n, c), cd in loaded.items() if c}
    print("CELLS")
    for name in CELLS:
        cd = main_data.get(name)
        print(f"  {name}: " + (f"{completeness(cd)}, refused {len(cd.refused)}/{cd.n_total} "
                               f"({cd.refusal_rate:.2%})" if cd else "no results")
              + (f"; confirmation block {completeness(confirm[name])}" if name in confirm
                 else ""))
        if cd and cd.refusal_rate > REFUSAL_LIMIT:
            verdict(f"Refusals: {name}", "above 1%: its G1 and bands read inconclusive")
    incomplete = [n for n in CELLS if n not in main_data or
                  main_data[n].n_total != CELLS[n].R]
    verdict("Completeness", "all cells complete" if not incomplete else
            "INCOMPLETE (verdicts provisional): " + ", ".join(incomplete))
    validity({**main_data, **{n + "-confirm": cd for n, cd in confirm.items()}})
    density(main_data)
    if "alarm-a-2000" in main_data:
        c_interior(main_data["alarm-a-2000"])
    g1_out = g1(main_data)
    verdict("G1 screen per pair", g1_out)
    floor_decision(main_data, confirm)
    floor_out = next(o for w, o, _ in reversed(VERDICTS) if w == "Floor")
    blocked = [w for w, o, _ in VERDICTS if o in ("STUDY INVALID", "FAIL (stop)")]
    accepted = floor_out.endswith(("accepted", "confirmed"))
    verdict("Acceptance", "STUDY INVALID" if blocked else
            ("finding (G1 screen)" if g1_out.startswith("finding") else
             (f"accepted: {floor_out}" if accepted and g1_out == "no finding" else
              f"not accepted: {floor_out}; G1 {g1_out}")), "; ".join(blocked))
    band_readings(main_data)
    readings(main_data)
    print("\nVERDICT TABLE")
    w = max(len(v[0]) for v in VERDICTS)
    for what, outcome, detail in VERDICTS:
        print(f"  {what:<{w}}  {outcome}" + (f"  [{detail}]" if detail else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
