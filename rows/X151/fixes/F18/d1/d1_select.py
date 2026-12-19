"""X151-F18 D-F18-2: development selection of the calibration count k_min (plan step 4).

Plan: plans ``rows/X151/fixes/F18/plan.md`` rev 5, section 5, step 4, with section 4.2's D7
witness rule. Eric 2026-12-19: D1 "R1s: fix SE level, keep shape", D2 "On by default", D6 "P04
with the default arm, D-F18-2", D10 "One joint run with F5's change".

The library (cleverly-tmle ``claude/x151-f18-calibrated-g`` at the brief's commit) reads the
influence curve and the arm counts at the calibrated variance propensity, whose level sets each
hold at least ``PROPENSITY_CALIBRATION_MIN_TREATED`` counted rows. The point estimate never moves,
so each draw is fitted once and every variant reuses its nuisance fits (``CachedTMLE``) and only
re-runs targeting, the calibration and the interval: a variant costs a targeting step, not a fit.

Variants, per draw:

- ``k1``, ``k5``, ``k10``, ``k20``: the shipped fit with the constant set to the candidate.
- ``raw``: the curve and the counts at the fitted, auto-bounded mechanism (today's estimator),
  which D7's rule compares against, paired.
- ``known``: ``raw`` with the true propensity swapped into the same fit (laws with a closed-form
  propensity only), which the rule's "cells F18 does not affect" reads.

Cells: the sparse-arm-support study's gated cells and its two scale cells (the rule's bars), the
P04 scale arms ``scale_IS`` (in sample), ``scale_rigidQ`` (a rigid outcome model) and
``scale_noise30`` (30 noise covariates in g only), also bars, and D7's reported witness cells,
which enter D7's rule only. Seeds: ``[18, 5, root, rep]`` for the development block and
``[18, 6, root, rep]`` for the held-out block, where ``root`` is the study's cell seed root.

Usage (from the cleverly-tmle checkout at the brief's commit, with this file's folder on the path)::

    PYTHONPATH=src:. python d1_select.py time <cell> <reps> [<jobs>]
    PYTHONPATH=src:. python d1_select.py run <block> <shard> <shards> <jobs> <out_dir> [<reps>]
    PYTHONPATH=src:. python d1_select.py summarize <out_dir> <out.json> [<block> ...]
    PYTHONPATH=src:. python d1_select.py cells

``run`` appends one JSON line per draw to ``<out_dir>/<block>/<cell>.jsonl`` and skips draws
already there, so a restarted run resumes. Shards split the units by measured cost.
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

CANDIDATES: tuple[int, ...] = (1, 5, 10, 20)
VARIANTS: tuple[str, ...] = ("raw", "known", *(f"k{k}" for k in CANDIDATES))
R: int = 600
BLOCKS: dict[str, int] = {"dev": 5, "held": 6}
NOISE: int = 30

#: D7's named witnesses (plan section 4.2); every cell carrying the ATT joins them.
D7_NAMED: tuple[str, ...] = (
    "SATT0.02_3",
    "SATT0.03_3",
    "SATT0.015_3",
    "SATT0.02_4",
    "SATT0.01_3",
    "S0.01_4",
    "IS_S0.03_3",
    "L0.01_noid",
    "L0.01_id",
    "mix6_noid",
    "ATT6_0.9_noid",
    "ct_equal100",
    "iid_equal100_noid",
    "IS_L0.02_noid",
)
#: The P04 scale arms that join the bars: name -> (cross_fit, modifier).
SCALE_ARMS: dict[str, tuple[bool, str]] = {
    "scale_IS": (False, "none"),
    "scale_rigidQ": (True, "rigid_q"),
    "scale_noise30": (True, "noise"),
}
SCALE_TRUTH: str = "scale_L0.0065_noid"

#: The rule's numbers (plan step 4); none is tuned here.
CELL_COVERAGE: float = 0.940
POOLED_COVERAGE: float = 0.945
RATIO_FLOOR: float = 0.97
UNAFFECTED_GAP: float = 0.03
UNAFFECTED_RISE: float = 0.03
OVER_WIDE: float = 1.15
GATE: float = 0.935


# ---------------------------------------------------------------------------------------------
# The cell pool


def _study() -> Any:
    from tests.studies import sparse_arm_support as s

    return s


def pool() -> dict[str, tuple[Any, str]]:
    """Every cell of the pool: name -> (Cell, role), role ``bar`` or ``witness``.

    A gated cell and a scale cell read the k_min rule's bars; a reported cell enters only as a D7
    witness (named, or carrying the ATT). A gated cell that is also a D7 witness reads both.
    """
    s = _study()
    out: dict[str, tuple[Any, str]] = {}
    by_name = {c.name: c for c in s.CELLS}
    for cell in s.CELLS:
        if cell.kind == "sl":
            continue
        carries_att = any(e.split("[")[0] == "att" for e in cell.estimands)
        if cell.gated or cell.kind == "scale":
            out[cell.name] = (cell, "bar")
        elif cell.name in D7_NAMED or carries_att:
            out[cell.name] = (cell, "witness")
    scale = by_name[SCALE_TRUTH]
    for name, (cross_fit, _modifier) in SCALE_ARMS.items():
        out[name] = (replace(scale, name=name, cross_fit=cross_fit), "bar")
    missing = [name for name in D7_NAMED if name not in out]
    if missing:
        raise RuntimeError(f"D7 witnesses missing from the study's cells: {missing}")
    return out


def witnesses() -> set[str]:
    """The D7 witnesses: named, or carrying the ATT, gated or reported."""
    out = set()
    for name, (cell, _role) in pool().items():
        if name in D7_NAMED or any(e.split("[")[0] == "att" for e in cell.estimands):
            out.add(name)
    return out


def _root(name: str) -> int:
    return int(_study().seed_root(name))


def seeds(block: str, name: str, rep: int) -> tuple[np.random.Generator, int, np.random.Generator]:
    """The draw generator, the fit's random_state and the noise generator of one draw."""
    ss = np.random.SeedSequence([18, BLOCKS[block], _root(name), rep])
    draw_ss, fold_ss, noise_ss = ss.spawn(3)
    random_state = int(fold_ss.generate_state(1, dtype=np.uint32)[0] % (2**31 - 1))
    return np.random.default_rng(draw_ss), random_state, np.random.default_rng(noise_ss)


# ---------------------------------------------------------------------------------------------
# The cached estimator: one nuisance fit per draw, reused by every variant

_STORE: dict[str, Any] = {}


def _cached_class() -> type:
    """The one ``CachedTMLE`` class of the process (a variant toggles its class attribute)."""
    if "class" not in _CLASS:
        _CLASS["class"] = _make_cached_class()
    return _CLASS["class"]


_CLASS: dict[str, type] = {}


def _make_cached_class() -> type:
    from cleverly.estimators import TMLE
    from cleverly.estimators._nuisance import Propensity

    class CachedTMLE(TMLE):
        """TMLE whose nuisance fits are recorded on the first fit of a draw and replayed after."""

        def _nuisances(self, data, folds, scaler, config, intermediate_value, seed=None):
            calls = _STORE.setdefault("calls", [])
            index = _STORE.get("index", 0)
            _STORE["index"] = index + 1
            if index == len(calls):
                calls.append(
                    super()._nuisances(data, folds, scaler, config, intermediate_value, seed=seed)
                )
            nuisance, extra = calls[index]
            swap = _STORE.get("swap")
            if swap is not None:
                prop = nuisance.propensity
                cols = np.column_stack([swap[float(a)] for a in prop.arms])
                nuisance = replace(nuisance, propensity=Propensity(cols, prop.arms, simplex=False))
            return nuisance, extra

    return CachedTMLE


def true_propensity(law: dict[str, Any], d: Any) -> dict[float, np.ndarray] | None:
    """The true propensity of each arm on ``d``'s rows, or ``None`` for a law without one."""
    from scipy.stats import norm

    from tests.studies import sparse_arm_support_laws as laws

    t = law["type"]
    if t in ("mix", "weighted"):
        p1 = np.where(d["v"].to_numpy() == 1, law["hi"], law["lo"])
        return {1.0: p1, 0.0: 1.0 - p1}
    if t == "smooth":
        p1 = laws._smooth(law, norm.cdf(d[laws.COV[0]].to_numpy()))
        return {1.0: p1, 0.0: 1.0 - p1}
    if t == "arm3":
        p2 = np.where(d["v"].to_numpy() == 1, law["p_high"], law["p_low"])
        p1 = (1.0 - p2) / 2.0
        return {2.0: p2, 1.0: p1, 0.0: p1}
    return None


# ---------------------------------------------------------------------------------------------
# One draw


def _fit(cell: Any, d: Any, cov: list[str], random_state: int, modifier: str) -> Any:
    """The study's fit of ``cell`` (``laws.fit``), or a P04 scale arm's, under ``CachedTMLE``."""
    import cleverly.estimators as estimators

    from tests.studies import cluster_mass_concentration_laws as d2
    from tests.studies import sparse_arm_support_laws as laws

    cached = _cached_class()
    previous = estimators.TMLE
    estimators.TMLE = cached
    try:
        if modifier == "none":
            return laws.fit(
                cell.law,
                d,
                cov,
                estimands=cell.estimands,
                cross_fit=cell.cross_fit,
                clustered=cell.clustered,
                learner=cell.learner,
                random_state=random_state,
            )
        q, g = d2.learners()
        columns = list(cov)
        if modifier == "rigid_q":
            q = _rigid_q()
        elif modifier == "noise":
            columns = list(cov) + [f"z{k}" for k in range(NOISE)]
            q = _first_columns(1 + len(cov), q)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return (
                cached(
                    estimands=cell.estimands,
                    cross_fit=cell.cross_fit,
                    random_state=random_state,
                    outcome_learner=q,
                    treatment_learner=g,
                )
                .fit(d, outcome="Y", treatment="A", covariates=columns)
                .single()
            )
    finally:
        estimators.TMLE = previous


def _rigid_q() -> Any:
    """P04 a6: logistic on A, W0-W5 and A*W3, with no v (the outcome X is [A, w0..w5, v])."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import FunctionTransformer

    def features(x: Any) -> np.ndarray:
        x = np.asarray(x, dtype=float)
        return np.column_stack([x[:, 0:7], x[:, 0] * x[:, 4]])

    return Pipeline(
        [("f", FunctionTransformer(features)), ("m", LogisticRegression(max_iter=2000))]
    )


def _first_columns(k: int, learner: Any) -> Any:
    """P04 a7: ``learner`` on the first ``k`` columns of the outcome design (noise dropped)."""
    from sklearn.compose import ColumnTransformer
    from sklearn.pipeline import Pipeline

    sel = ColumnTransformer([("s", "passthrough", list(range(k)))], remainder="drop")
    return Pipeline([("sel", sel), *learner.steps])


def _ci(e: Any) -> tuple[float, float]:
    from cleverly.exceptions import CapabilityError

    try:
        ci = e.ci
    except CapabilityError:
        return math.nan, math.nan
    return (float(ci[0]), float(ci[1])) if ci is not None else (math.nan, math.nan)


def _read(result: Any, estimands: tuple[str, ...]) -> dict[str, dict[str, float]]:
    """Per estimand: point, interval, df, SE, labels, leverage and calibration record."""
    from cleverly._inference_status import SPARSE_ARM_STATUS, supplies_inference

    out = {}
    names = estimands if all(e in result.estimates for e in estimands) else tuple(result.estimates)
    for est in names:
        e = result[est]
        lo, hi = _ci(e)
        lev = e.leverage
        cal = e.propensity_calibration
        df = e.effective_df
        se = e.std_error
        mult = float(lev.multiplier) if lev is not None and lev.scales_variance else 1.0
        out[est] = {
            "psi": float(e.psi),
            "lo": lo,
            "hi": hi,
            "df": float(df) if df is not None else math.inf,
            "se": float(se) if se is not None else math.nan,
            "se_ic": float(se) / math.sqrt(mult) if se is not None else math.nan,
            "mult": mult,
            "c_fac": float(lev.factor_count) if lev is not None else math.nan,
            "c_lab": float(lev.label_count) if lev is not None else math.nan,
            "lab": float(e.inference == SPARSE_ARM_STATUS),
            "sup": float(supplies_inference(e.inference)),
            "shift": float(cal.shift) if cal is not None else math.nan,
            "max_w": float(cal.max_weight_ratio) if cal is not None else math.nan,
        }
    return out


def _regions(result: Any, d: Any, cell: Any) -> dict[str, Any]:
    """t_R (treated rows of the low region) and each candidate's straddle flag, arm 1.

    A level set straddles when it holds rows of both regions (``v`` = 0 and 1). Laws without a
    region (``smooth``, ``d2``) read ``None``.
    """
    from cleverly.estimators._propensity_calibration import calibrate

    if "v" not in d.columns:
        return {"t_R": None, "straddle": None}
    prop = result.repeats[0].nuisance.propensity
    arm = 2.0 if 2.0 in prop.arms else 1.0
    raw = np.asarray(prop.values, dtype=float)[:, prop.column_for(arm)]
    a = d["A"].to_numpy().astype(float)
    y = (a == arm).astype(float)
    w = np.asarray(result.data.weights, dtype=float)
    v = d["v"].to_numpy()
    cluster = d["cl"].to_numpy() if cell.clustered else None
    straddle = {}
    for k in CANDIDATES:
        _, ids = calibrate(raw, y, w, k, cluster=cluster)
        low = np.unique(ids[v == 0])
        high = np.unique(ids[v == 1])
        straddle[f"k{k}"] = bool(np.intersect1d(low, high).size)
    return {"t_R": int(((v == 0) & (y == 1)).sum()), "straddle": straddle}


def one_draw(block: str, name: str, rep: int) -> dict[str, Any]:
    """Every variant of draw ``rep`` of ``name`` in ``block``."""
    import cleverly.estimators  # noqa: F401  (the package attribute ``tmle`` is a function)

    from tests.studies import sparse_arm_support_laws as laws

    tmle = sys.modules["cleverly.estimators.tmle"]
    cell, _role = pool()[name]
    modifier = SCALE_ARMS.get(name, (None, "none"))[1]
    rng, random_state, noise_rng = seeds(block, name, rep)
    d, cov = laws.draw(cell.law, rng)
    if modifier == "noise":
        for k in range(NOISE):
            d[f"z{k}"] = noise_rng.standard_normal(len(d))
    truth = true_propensity(cell.law, d)
    _STORE.clear()
    start = time.time()
    cached = _cached_class()
    readings: dict[str, Any] = {}
    first = None
    shipped_k = tmle.PROPENSITY_CALIBRATION_MIN_TREATED
    for variant in VARIANTS:
        if variant == "known" and truth is None:
            continue
        _STORE["index"] = 0
        _STORE["swap"] = truth if variant == "known" else None
        calibrates = variant not in ("raw", "known")
        k = int(variant[1:]) if calibrates else shipped_k
        previous = cached._calibrates_variance
        tmle.PROPENSITY_CALIBRATION_MIN_TREATED = k
        cached._calibrates_variance = calibrates
        try:
            result = _fit(cell, d, cov, random_state, modifier)
        finally:
            tmle.PROPENSITY_CALIBRATION_MIN_TREATED = shipped_k
            cached._calibrates_variance = previous
        if first is None:
            first = result
        readings[variant] = _read(result, cell.estimands)
        if _STORE["index"] != len(_STORE["calls"]):
            raise RuntimeError(f"{name} rep {rep}: {variant} replayed {_STORE['index']} fits")
    _STORE["swap"] = None
    gap = max(
        abs(readings[v][e]["psi"] - readings["raw"][e]["psi"])
        for v in readings
        if v != "known"
        for e in readings["raw"]
    )
    return {
        "rep": rep,
        "seconds": time.time() - start,
        "psi_gap": gap,
        "regions": _regions(first, d, cell),
        "variants": readings,
    }


# ---------------------------------------------------------------------------------------------
# Running


def _unit(task: tuple[str, str, int, int, str]) -> tuple[str, int, int, float]:
    block, name, a, b, out_dir = task
    path = Path(out_dir) / block / f"{name}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if path.exists():
        with path.open() as fh:
            for line in fh:
                try:
                    done.add(json.loads(line)["rep"])
                except (json.JSONDecodeError, KeyError):
                    continue
    start = time.time()
    lines = []
    for rep in range(a, b):
        if rep in done:
            continue
        lines.append(json.dumps(one_draw(block, name, rep)))
        if len(lines) >= 10:
            with path.open("a") as fh:
                fh.write("\n".join(lines) + "\n")
            lines = []
    if lines:
        with path.open("a") as fh:
            fh.write("\n".join(lines) + "\n")
    return name, a, b, time.time() - start


#: Draws per unit, and the relative cost of a unit's draw (scale cells are n = 8,000).
UNIT: dict[str, int] = {"cf": 50, "is": 50, "scale": 20}
COST: dict[str, float] = {"cf": 1.0, "is": 0.4, "scale": 6.0}


def units(block: str, out_dir: str, reps: int = R) -> list[tuple[tuple[str, str, int, int, str], float]]:
    out = []
    for name, (cell, _role) in pool().items():
        size = UNIT.get(cell.kind, 50)
        for a in range(0, reps, size):
            b = min(reps, a + size)
            out.append(((block, name, a, b, out_dir), COST.get(cell.kind, 1.0) * (b - a)))
    return out


def shard(all_units: list, i: int, k: int) -> list:
    """Greedy longest-first split of the units over ``k`` shards; shard ``i``'s units."""
    loads = [0.0] * k
    mine = []
    for task, cost in sorted(all_units, key=lambda u: -u[1]):
        j = int(np.argmin(loads))
        loads[j] += cost
        if j == i:
            mine.append(task)
    return mine


def run(block: str, i: int, k: int, jobs: int, out_dir: str, reps: int = R) -> None:
    tasks = shard(units(block, out_dir, reps), i, k)
    print(f"shard {i}/{k}: {len(tasks)} units", flush=True)
    with ProcessPoolExecutor(jobs) as ex:
        for name, a, b, secs in ex.map(_unit, tasks):
            print(f"{name} [{a},{b}) {secs:.0f}s", flush=True)


def timing(name: str, reps: int, jobs: int = 1) -> None:
    start = time.time()
    rows = [one_draw("dev", name, 10_000 + r) for r in range(reps)]
    each = [r["seconds"] for r in rows]
    print(
        f"{name}: {np.mean(each):.1f}s a draw (all variants), max psi gap "
        f"{max(r['psi_gap'] for r in rows):.2e}, wall {time.time() - start:.0f}s",
        flush=True,
    )


# ---------------------------------------------------------------------------------------------
# The rule


def _load(out_dir: str, blocks: list[str]) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {}
    for block in blocks:
        for path in sorted((Path(out_dir) / block).glob("*.jsonl")):
            with path.open() as fh:
                rows = [json.loads(line) for line in fh if line.strip()]
            seen = {}
            for row in rows:
                seen[row["rep"]] = row
            out.setdefault(path.stem, []).extend(seen[r] for r in sorted(seen))
    return out


def _z(rows: list[dict[str, Any]], variant: str, est: str, truth: float) -> dict[str, np.ndarray]:
    keep = [r for r in rows if variant in r["variants"] and est in r["variants"][variant]]
    z = {
        key: np.array([r["variants"][variant][est][key] for r in keep], dtype=float)
        for key in ("psi", "lo", "hi", "df", "se", "se_ic", "mult", "lab", "sup", "max_w")
    }
    z["truth"] = np.full(len(keep), truth)
    return z


def _paired_gap(cover_a: np.ndarray, cover_b: np.ndarray) -> tuple[float, float]:
    """Coverage of ``b`` minus ``a`` and its paired SE, from the discordant covers."""
    n = len(cover_a)
    if n == 0:
        return math.nan, math.nan
    b = float(np.sum(cover_b & ~cover_a))
    c = float(np.sum(cover_a & ~cover_b))
    gap = (b - c) / n
    se = math.sqrt(max(b + c - (b - c) ** 2 / n, 0.0)) / n
    return gap, se


def summarize(out_dir: str, out_path: str, blocks: list[str]) -> None:
    s = _study()
    cells = pool()
    data = _load(out_dir, blocks)
    truths = s.inputs()["truths"]
    witness = witnesses()
    per: dict[str, Any] = {}
    for name, rows in sorted(data.items()):
        cell, role = cells[name]
        truth = truths[SCALE_TRUTH if name in SCALE_ARMS else name]
        t_r = [r["regions"]["t_R"] for r in rows if r["regions"]["t_R"] is not None]
        q05 = float(np.quantile(t_r, 0.05)) if t_r else math.inf
        entry: dict[str, Any] = {
            "role": role,
            "witness": name in witness,
            "draws": len(rows),
            "max_psi_gap": max(r["psi_gap"] for r in rows),
            "t_R_q05": q05,
            "estimands": {},
        }
        for k in CANDIDATES:
            flags = [r["regions"]["straddle"][f"k{k}"] for r in rows if r["regions"]["straddle"]]
            entry.setdefault("straddle_share", {})[f"k{k}"] = (
                float(np.mean(flags)) if flags else None
            )
        for est in cell.estimands:
            if est not in truth:
                continue
            item: dict[str, Any] = {}
            sd = None
            covers = {}
            for variant in VARIANTS:
                z = _z(rows, variant, est, float(truth[est]))
                if not len(z["psi"]):
                    continue
                sd = float(np.std(z["psi"], ddof=1)) if sd is None else sd
                mask = s.supported(z)
                cov = s.covers(z)
                covers[variant] = (cov, mask)
                ratio = s.se_ratio(z, mask, s.boot_seed(name, est))
                hw = s.half_width(z)
                with np.errstate(invalid="ignore"):
                    over = float(np.mean(hw[mask] > OVER_WIDE * sd)) if mask.any() else math.nan
                finite = z["max_w"][np.isfinite(z["max_w"])]
                item[variant] = {
                    **s.coverage(mask, cov, GATE),
                    "coverage_all": float(np.mean(cov)),
                    "ratio": ratio["ratio"],
                    "ratio_ci": ratio["ratio_ci"],
                    "over_wide_share": over,
                    "max_w_q": (
                        [float(x) for x in np.quantile(finite, [0.05, 0.5, 0.95, 1.0])]
                        if finite.size
                        else None
                    ),
                    "label_share": float(np.mean(z["lab"])),
                }
            for k in CANDIDATES:
                variant = f"k{k}"
                if variant not in covers or "raw" not in covers:
                    continue
                cov_k, mask_k = covers[variant]
                cov_r, _ = covers["raw"]
                gap, se = _paired_gap(cov_k, cov_r)
                item[variant]["d7_gap_vs_raw"] = gap
                item[variant]["d7_gap_se"] = se
            entry["estimands"][est] = item
        per[name] = entry
    verdict = _rule(per)
    Path(out_path).write_text(json.dumps({"blocks": blocks, "cells": per, "rule": verdict}, indent=1))
    print(json.dumps(verdict, indent=1))


def _rule(per: dict[str, Any]) -> dict[str, Any]:
    """Plan step 4's rule over the bar cells, and D7's witness rule (section 4.2)."""
    out: dict[str, Any] = {"candidates": {}}
    unaffected = []
    for name, entry in per.items():
        if entry["role"] != "bar":
            continue
        for est, item in entry["estimands"].items():
            if "known" in item and "raw" in item:
                if abs(item["raw"]["ratio"] - item["known"]["ratio"]) <= UNAFFECTED_GAP:
                    unaffected.append((name, est))
    out["unaffected"] = [f"{n}:{e}" for n, e in unaffected]
    raw_median = (
        float(np.median([per[n]["estimands"][e]["raw"]["ratio"] for n, e in unaffected]))
        if unaffected
        else math.nan
    )
    passing = []
    for k in CANDIDATES:
        variant = f"k{k}"
        fails: list[str] = []
        ratios, n_all, k_all = [], 0, 0
        for name, entry in per.items():
            if entry["role"] != "bar":
                continue
            if k > entry["t_R_q05"]:
                continue  # read on this cell as a straddle witness only
            for est, item in entry["estimands"].items():
                reading = item.get(variant)
                if reading is None:
                    continue
                if reading["n"] and reading["coverage"] < CELL_COVERAGE:
                    fails.append(f"{name}:{est} coverage {reading['coverage']:.3f}")
                if reading["ratio_ci"][1] < RATIO_FLOOR:
                    fails.append(f"{name}:{est} SE/SD {reading['ratio']:.3f}")
                if math.isfinite(reading["ratio"]):
                    ratios.append(reading["ratio"])
                n_all += reading["n"]
                k_all += round(reading["coverage"] * reading["n"]) if reading["n"] else 0
        pooled = k_all / n_all if n_all else math.nan
        if not pooled >= POOLED_COVERAGE:
            fails.append(f"pooled coverage {pooled:.4f}")
        rise = math.nan
        if unaffected:
            values = [
                per[n]["estimands"][e][variant]["ratio"]
                for n, e in unaffected
                if variant in per[n]["estimands"][e]
            ]
            rise = float(np.median(values)) - raw_median
            if rise > UNAFFECTED_RISE:
                fails.append(f"unaffected median SE/SD rise {rise:.3f}")
        mean_ratio = float(np.mean(ratios)) if ratios else math.nan
        out["candidates"][variant] = {
            "fails": fails,
            "pooled_coverage": pooled,
            "mean_ratio": mean_ratio,
            "unaffected_rise": rise,
        }
        if not fails:
            passing.append((mean_ratio, k))
    out["chosen"] = min(passing)[1] if passing else None
    # D7: at the chosen k (or every candidate when none passes), on every witness and estimand.
    d7 = {}
    for k in [out["chosen"]] if out["chosen"] is not None else list(CANDIDATES):
        variant = f"k{k}"
        fired = []
        for name, entry in per.items():
            if not entry["witness"]:
                continue
            for est, item in entry["estimands"].items():
                reading = item.get(variant)
                if reading is None or "d7_gap_vs_raw" not in reading:
                    continue
                if (
                    reading["coverage"] < GATE
                    and reading["d7_gap_vs_raw"] > 2 * reading["d7_gap_se"]
                ):
                    fired.append(f"{name}:{est}")
        d7[variant] = fired
    out["d7_fired"] = d7
    return out


def main(argv: list[str]) -> None:
    cmd = argv[0]
    if cmd == "cells":
        for name, (cell, role) in pool().items():
            print(f"{name:22s} {role:8s} {cell.kind:6s} cf={cell.cross_fit} id={cell.clustered} "
                  f"{','.join(cell.estimands)}")
    elif cmd == "time":
        timing(argv[1], int(argv[2]), int(argv[3]) if len(argv) > 3 else 1)
    elif cmd == "run":
        reps = int(argv[6]) if len(argv) > 6 else R
        run(argv[1], int(argv[2]), int(argv[3]), int(argv[4]), argv[5], reps)
    elif cmd == "summarize":
        summarize(argv[1], argv[2], argv[3:] or ["dev"])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    main(sys.argv[1:])
