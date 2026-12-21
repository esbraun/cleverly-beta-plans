"""Read the X310 pilot (plan rev 5, section 5.1, items 1-7). Descriptive; gates nothing.

Usage::

    python rows/X310/pilot/x310_read.py --inputs DIR [DIR ...] --output OUT

Reads every ``records/<cell>/<draw>.json`` under the inputs (shards merge by union; a
duplicate (cell, draw) is an error) and writes ``OUT/summary.json``, ``OUT/summary.md``,
``OUT/rows.csv.gz`` (one row per draw x fit x estimand) and ``OUT/k2_deviations.csv.gz``
(item 7).  Intervals are draw-level bootstraps (``BOOT`` resamples, fixed seed).
"""

from __future__ import annotations

import argparse
import json
import math
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

BOOT = 2000
BLOWUP = 5.0
TRIM = 0.1
RATE_SHARE = 0.2
RATE_RATIO = (450 / 250) ** 0.25
K_SPLITS = {10: 2, 5: 2, 2: 5}


def _c_m(m: int, draws: int = 1_000_000) -> float:
    """``c_m``: under Gaussian splits, the 10%-trimmed mean over draws of ``c_m`` times the
    within-draw median of ``(psi_i - psi_j)^2 / 2`` estimates the split variance."""
    rng = np.random.default_rng(310 + m)
    x = rng.standard_normal((draws, m))
    i, j = np.triu_indices(m, 1)
    med = np.median((x[:, i] - x[:, j]) ** 2 / 2.0, axis=1)
    return float(1.0 / stats.trim_mean(med, TRIM))


C_M = {m: _c_m(m) for m in sorted(set(K_SPLITS.values()))}


def load(inputs: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows: list[dict[str, Any]] = []
    fits: list[dict[str, Any]] = []
    seen: set[tuple[str, int]] = set()
    for root in inputs:
        for path in sorted(Path(root).glob("records/*/*.json")):
            rec = json.loads(path.read_text())
            key = (rec["cell"], int(rec["draw"]))
            if key in seen:
                raise SystemExit(f"duplicate record {key} in {path}")
            seen.add(key)
            for f in rec["fits"]:
                base = {
                    "cell": rec["cell"],
                    "estimator": rec["estimator"],
                    "arm": rec["arm"],
                    "draw": int(rec["draw"]),
                    "fit": f["fit"],
                    "K": int(f["K"]),
                    "split": int(f["split"]),
                    "repeats": int(f["repeats"]),
                    "seconds": f.get("seconds"),
                    "cpu_seconds": f.get("cpu_seconds"),
                    "realized_folds": f.get("realized_folds"),
                    "error": f.get("error"),
                }
                fits.append(
                    {
                        **base,
                        "warnings": f.get("warnings"),
                        "nuisance": f.get("nuisance"),
                        "shares": f.get("shares"),
                        "nuisance_error": f.get("nuisance_error"),
                    }
                )
                for r in f.get("rows", []):
                    rows.append({**base, **r})
    return pd.DataFrame(rows), pd.DataFrame(fits)


def _boot_idx(draws: np.ndarray, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.integers(0, len(draws), size=(BOOT, len(draws)))


def _interval(values: np.ndarray, level: float) -> list[float]:
    values = values[np.isfinite(values)]
    if values.size == 0:
        return [math.nan, math.nan]
    a = (1 - level) / 2
    return [float(np.quantile(values, a)), float(np.quantile(values, 1 - a))]


def calibration(sub: pd.DataFrame, seed: int) -> dict[str, Any]:
    """Item 1 for one (cell, estimand, K): SE ratio (error SD over RMS SE) with a draw-level
    bootstrap 99% interval, and shipped coverage, over every split of that K."""
    ok = sub.dropna(subset=["psi", "se", "lo", "hi"])
    out: dict[str, Any] = {
        "fits": int(len(sub)),
        "with_se": int(len(ok)),
        "se_withheld": int(sub["psi"].notna().sum() - len(ok)),
        "failed": int(sub["psi"].isna().sum()),
    }
    if len(ok) < 3:
        return out
    by = {d: g for d, g in ok.groupby("draw")}
    draws = np.array(sorted(by))
    err = {d: (g["psi"] - g["truth"]).to_numpy() for d, g in by.items()}
    se2 = {d: (g["se"] ** 2).to_numpy() for d, g in by.items()}
    cov = {d: ((g["lo"] <= g["truth"]) & (g["truth"] <= g["hi"])).to_numpy() for d, g in by.items()}

    def stat(ds: np.ndarray) -> tuple[float, float]:
        e = np.concatenate([err[d] for d in ds])
        s = np.concatenate([se2[d] for d in ds])
        c = np.concatenate([cov[d] for d in ds])
        return float(np.std(e, ddof=1) / np.sqrt(np.mean(s))), float(np.mean(c))

    ratio, coverage = stat(draws)
    boots = np.array([stat(draws[i]) for i in _boot_idx(draws, seed)])
    out.update(
        {
            "se_ratio": ratio,
            "se_ratio_ci99": _interval(boots[:, 0], 0.99),
            "coverage": coverage,
            "coverage_ci99": _interval(boots[:, 1], 0.99),
            "bias_over_se": float(
                np.mean(np.concatenate(list(err.values())))
                / np.sqrt(np.mean(np.concatenate(list(se2.values()))))
            ),
        }
    )
    return out


def split_table(sub: pd.DataFrame, k: int) -> pd.DataFrame:
    """Draws x splits of psi (and SE) for one K, single split fits only, complete draws."""
    part = sub[(sub["K"] == k) & (sub["repeats"] == 1)]
    psi = part.pivot_table(index="draw", columns="split", values="psi")
    se = part.pivot_table(index="draw", columns="split", values="se")
    psi = psi.dropna()
    return pd.concat({"psi": psi, "se": se.reindex(psi.index)}, axis=1)


def r_stats(sub: pd.DataFrame, seed: int) -> dict[str, Any]:
    """Items 2 and 3: r_K, rr_K with bootstrap 95% intervals, r_2 - r_10 with a 99% upper
    bound, and the paired shift mean(psi_k2 - psi_k10) / mean SE(k10) with a 95% interval."""
    tables = {k: split_table(sub, k) for k in K_SPLITS}
    common = sorted(set.intersection(*(set(t.index) for t in tables.values())))
    out: dict[str, Any] = {"draws": len(common)}
    if len(common) < 5:
        return out
    draws = np.array(common)
    var = {}
    med = {}
    se2 = {}
    mean_psi = {}
    for k, t in tables.items():
        t = t.loc[common]
        psi = t["psi"].to_numpy()
        m = psi.shape[1]
        var[k] = np.var(psi, axis=1, ddof=1)
        i, j = np.triu_indices(m, 1)
        med[k] = C_M[m] * np.median((psi[:, i] - psi[:, j]) ** 2 / 2.0, axis=1)
        se2[k] = np.nanmean(t["se"].to_numpy() ** 2, axis=1)
        mean_psi[k] = psi.mean(axis=1)
    se10 = np.sqrt(se2[10])

    def stat(idx: np.ndarray) -> dict[str, float]:
        res = {}
        for k in K_SPLITS:
            s = np.nanmean(se2[k][idx])
            res[f"r_{k}"] = float(np.mean(var[k][idx]) / s)
            res[f"rr_{k}"] = float(stats.trim_mean(med[k][idx], TRIM) / s)
        res["r_2_minus_r_10"] = res["r_2"] - res["r_10"]
        res["rr_2_minus_rr_10"] = res["rr_2"] - res["rr_10"]
        res["r_5_minus_r_10"] = res["r_5"] - res["r_10"]
        res["shift"] = float(np.mean(mean_psi[2][idx] - mean_psi[10][idx]) / np.nanmean(se10[idx]))
        return res

    point = stat(np.arange(len(draws)))
    boots = [stat(i) for i in _boot_idx(draws, seed)]
    for name, value in point.items():
        series = np.array([b[name] for b in boots])
        out[name] = value
        out[f"{name}_ci95"] = _interval(series, 0.95)
        if "minus" in name:
            out[f"{name}_ub99"] = float(np.nanquantile(series, 0.99))
    return out


def _wilson_upper(x: int, n: int, z: float = 1.959964) -> float:
    if n == 0:
        return math.nan
    p = x / n
    centre = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return float((centre + half) / (1 + z * z / n))


def blowups(sub: pd.DataFrame) -> dict[str, Any]:
    """Item 4: |psi - truth| / SE > 5 on k2 s0 against k10 s0, paired by draw; the k10
    baseline pooled over s0 and s1 with a Wilson 95% upper bound.  A fit with no SE is
    counted apart."""

    def z(part: pd.DataFrame) -> pd.Series:
        part = part.set_index("draw")
        return (part["psi"] - part["truth"]).abs() / part["se"]

    k2 = z(sub[(sub["fit"] == "k2") & (sub["split"] == 0)])
    k10 = z(sub[(sub["fit"] == "k10") & (sub["split"] == 0)])
    both = pd.concat({"k2": k2, "k10": k10}, axis=1).dropna()
    b2, b10 = both["k2"] > BLOWUP, both["k10"] > BLOWUP
    pool = sub[(sub["fit"] == "k10")]
    pz = ((pool["psi"] - pool["truth"]).abs() / pool["se"]).dropna()
    hits = int((pz > BLOWUP).sum())
    return {
        "paired_draws": int(len(both)),
        "k2_only": int((b2 & ~b10).sum()),
        "k10_only": int((~b2 & b10).sum()),
        "both": int((b2 & b10).sum()),
        "k2_rate": float(b2.mean()) if len(both) else math.nan,
        "k10_rate": float(b10.mean()) if len(both) else math.nan,
        "k10_baseline": {
            "hits": hits,
            "fits": int(len(pz)),
            "rate": hits / len(pz) if len(pz) else math.nan,
            "upper95": _wilson_upper(hits, int(len(pz))),
        },
        "max_z_k2": float(k2.max()) if k2.notna().any() else math.nan,
        "max_z_k10": float(k10.max()) if k10.notna().any() else math.nan,
    }


def discordance(sub: pd.DataFrame) -> dict[str, int]:
    """Item 6: coverage of k2 s0 against k10 s0, paired by draw (reported only)."""

    def cov(part: pd.DataFrame) -> pd.Series:
        part = part.set_index("draw").dropna(subset=["lo", "hi"])
        return (part["lo"] <= part["truth"]) & (part["truth"] <= part["hi"])

    a = cov(sub[(sub["fit"] == "k2") & (sub["split"] == 0)])
    b = cov(sub[(sub["fit"] == "k10") & (sub["split"] == 0)])
    both = pd.concat({"k2": a, "k10": b}, axis=1).dropna()
    return {
        "draws": int(len(both)),
        "k2_covers_k10_misses": int((both["k2"] & ~both["k10"]).sum()),
        "k2_misses_k10_covers": int((~both["k2"] & both["k10"]).sum()),
    }


def deviations(sub: pd.DataFrame) -> pd.DataFrame:
    """Item 7: (psi_k2,s - mean_s psi_k2,s) / SE_k2,s for every complete draw."""
    t = split_table(sub, 2)
    psi = t["psi"].to_numpy()
    se = t["se"].to_numpy()
    dev = (psi - psi.mean(axis=1, keepdims=True)) / se
    out = pd.DataFrame(dev, index=t.index, columns=[f"s{s}" for s in t["psi"].columns])
    return out.reset_index()


# ---------------------------------------------------------------------- rate reading


def _bound(cell: str, nu: dict[str, float], estimand: str) -> float:
    est = cell.split(":")[0]
    if est == "tmle":
        return nu["ratio_err_a1"] * nu["rmse_q_a1"] + nu["ratio_err_a0"] * nu["rmse_q_a0"]

    def reg(label: str) -> float:
        return sum(nu[f"{label}_mech_err_n{t}"] * nu[f"{label}_rmse_q{t}"] for t in (1, 2))

    if est == "ipsi":
        return reg("double") + (reg("natural") if estimand.startswith("ate") else 0.0)
    return reg("always") + (reg("never") if estimand.startswith("ate") else 0.0)


def rate_reading(cell: str, fits: pd.DataFrame, rows: pd.DataFrame) -> dict[str, Any]:
    """Item 5 for an adaptive arm: mean nuisance ingredients of the s0 fits at 450 (k10) and
    250 (k2) training rows, each RMSE's ratio k2 / k10 (needs >= 1.16), and the remainder
    bound B at 250 rows against 0.2 * the k10 fits' mean SE (B <= 0.2 SE reaches the rate)."""
    est = cell.split(":")[0]
    s0 = fits[(fits["cell"] == cell) & (fits["split"] == 0) & (fits["repeats"] == 1)]
    means = {}
    for k in (10, 5, 2):
        part = s0[s0["K"] == k]["nuisance"].dropna()
        if part.empty:
            return {"available": False}
        means[k] = pd.DataFrame(list(part)).mean().to_dict()
    ratios = {name: means[2][name] / means[10][name] for name in means[10] if means[10][name] > 0}
    out: dict[str, Any] = {
        "available": True,
        "means": {f"k{k}": v for k, v in means.items()},
        "ratio_k2_over_k10": ratios,
        "ratio_floor": RATE_RATIO,
        "ratios_pass": bool(all(v >= RATE_RATIO for v in ratios.values())),
    }
    cell_rows = rows[rows["cell"] == cell]
    se10 = cell_rows[(cell_rows["fit"] == "k10")].groupby("estimand")["se"].mean()
    bounds: dict[str, Any] = {}
    if est == "blip":
        from tests.studies import blip_projection as bp

        for k in (10, 2):
            table = []
            for _, f in s0[s0["K"] == k].dropna(subset=["nuisance"]).iterrows():
                se = cell_rows[
                    (cell_rows["fit"] == "k10")
                    & (cell_rows["split"] == 0)
                    & (cell_rows["draw"] == f["draw"])
                ].set_index("estimand")["se"]
                table.append(
                    {
                        "fit": "n_sl",
                        "error": "",
                        "seconds": f["seconds"],
                        **f["nuisance"],
                        **{f"se:{name}": se.get(name, np.nan) for name in se10.index},
                    }
                )
            got = bp.learned_bound(pd.DataFrame(table))
            bounds[f"k{k}"] = {name: v for name, v in got["bound_sd"].items()}
        out["bound_over_se"] = bounds
        out["reaches_rate"] = bool(out["ratios_pass"] and max(bounds["k2"].values()) <= RATE_SHARE)
        out["bound_note"] = (
            "blip: learned_bound's conservative B (positivity floor), in k10 SE units"
        )
        return out
    for name, se in se10.items():
        bounds[name] = {f"k{k}": _bound(cell, means[k], name) / se for k in (10, 2)}
    out["bound_over_se"] = bounds
    out["reaches_rate"] = bool(
        out["ratios_pass"] and max(b["k2"] for b in bounds.values()) <= RATE_SHARE
    )
    return out


def shares(cell: str, fits: pd.DataFrame) -> dict[str, Any]:
    part = fits[(fits["cell"] == cell) & (fits["repeats"] == 1)].dropna(subset=["shares"])
    if part.empty:
        return {}
    out = {}
    for k, g in part.groupby("K"):
        table = pd.DataFrame(list(g["shares"]))
        out[f"k{k}"] = {
            "mean": table.mean().to_dict(),
            "q90": table.quantile(0.9).to_dict(),
            "max": table.max().to_dict(),
        }
    return out


def main() -> None:
    warnings.simplefilter("ignore", RuntimeWarning)
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", nargs="+", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    rows, fits = load(args.inputs)
    rows.to_csv(out / "rows.csv.gz", index=False)
    summary: dict[str, Any] = {"c_m": C_M, "cells": {}}
    devs = []
    md = ["# X310 pilot reading", ""]
    for c_index, (cell, crow) in enumerate(rows.groupby("cell", sort=False)):
        cfit = fits[fits["cell"] == cell]
        entry: dict[str, Any] = {
            "draws": int(crow["draw"].nunique()),
            "failed_fits": cfit.groupby("fit")["error"]
            .apply(lambda s: int(s.notna().sum()))
            .to_dict(),
            "errors": sorted({str(e)[:200] for e in cfit["error"].dropna()})[:10],
            "seconds": cfit.groupby("fit")["seconds"]
            .describe(percentiles=[0.9])[["mean", "90%", "max"]]
            .round(2)
            .to_dict("index"),
            "realized_folds": cfit.groupby("fit")["realized_folds"]
            .apply(lambda s: sorted({int(x) for x in s.dropna()}))
            .to_dict(),
            "estimands": {},
        }
        if cell.endswith(":ad"):
            entry["rate"] = rate_reading(cell, fits, rows)
        entry["shares"] = shares(cell, fits)
        for e_index, (name, sub) in enumerate(crow.groupby("estimand", sort=False)):
            seed = 1000 * c_index + e_index
            est_entry: dict[str, Any] = {
                "truth": float(sub["truth"].iloc[0]),
                "calibration": {
                    f"k{k}": calibration(sub[(sub["K"] == k) & (sub["repeats"] == 1)], seed + k)
                    for k in K_SPLITS
                },
                "split_noise": r_stats(sub, seed),
                "blowups": blowups(sub),
                "discordance": discordance(sub),
                "support": sub.groupby("fit")["support"]
                .value_counts()
                .unstack(fill_value=0)
                .to_dict("index"),
                "inference": sub.groupby("fit")["inference"]
                .value_counts()
                .unstack(fill_value=0)
                .to_dict("index"),
            }
            r11 = sub[sub["repeats"] == 11]
            if not r11.empty:
                est_entry["calibration"]["k2r11"] = calibration(r11, seed + 11)
            entry["estimands"][name] = est_entry
            dev = deviations(sub)
            dev.insert(0, "estimand", name)
            dev.insert(0, "cell", cell)
            devs.append(dev)
            cal = est_entry["calibration"]
            sn = est_entry["split_noise"]
            md.append(f"## {cell} {name} (truth {est_entry['truth']:.5f})")
            md.append("")
            md.append("| K | fits | SE withheld | SE ratio [99%] | coverage [99%] |")
            md.append("| --- | --- | --- | --- | --- |")
            for k, c in cal.items():
                if "se_ratio" in c:
                    md.append(
                        f"| {k} | {c['fits']} | {c['se_withheld']} | {c['se_ratio']:.3f} "
                        f"[{c['se_ratio_ci99'][0]:.3f}, {c['se_ratio_ci99'][1]:.3f}] | "
                        f"{c['coverage']:.3f} [{c['coverage_ci99'][0]:.3f}, {c['coverage_ci99'][1]:.3f}] |"
                    )
                else:
                    md.append(f"| {k} | {c['fits']} | {c['se_withheld']} | - | - |")
            if "r_2" in sn:
                md.append("")
                md.append(
                    "r_10 {r_10:.4f}, r_5 {r_5:.4f}, r_2 {r_2:.4f}; rr_10 {rr_10:.4f}, rr_5 {rr_5:.4f}, "
                    "rr_2 {rr_2:.4f}; r_2 - r_10 {r_2_minus_r_10:.4f} (99% UB {r_2_minus_r_10_ub99:.4f}); "
                    "shift {shift:+.4f} SE".format(**sn)
                )
            b = est_entry["blowups"]
            md.append(
                f"Blow-ups (|z|>5): k2 s0 only {b['k2_only']}, k10 s0 only {b['k10_only']}, both {b['both']} "
                f"of {b['paired_draws']}; k10 baseline {b['k10_baseline']['hits']}/{b['k10_baseline']['fits']} "
                f"(95% UB {b['k10_baseline']['upper95']:.4f})."
            )
            md.append("")
        summary["cells"][cell] = entry
        if "rate" in entry and entry["rate"].get("available"):
            md.append(
                f"Rate reading {cell}: reaches rate {entry['rate']['reaches_rate']}, "
                f"ratios pass {entry['rate']['ratios_pass']}"
            )
            md.append("")
    if devs:
        pd.concat(devs).to_csv(out / "k2_deviations.csv.gz", index=False)
    (out / "summary.json").write_text(json.dumps(summary, indent=1, default=str))
    (out / "summary.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
