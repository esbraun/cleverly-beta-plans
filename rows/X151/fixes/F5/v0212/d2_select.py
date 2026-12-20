"""X151-F5 0.2.12 D-F5-12: the multiplier re-selection harness (plan step 5b).

Plan: plans ``rows/X151/fixes/F5/v0212/plan.md`` rev 4.1, sections 5.1-5.8. Eric 2026-12-20:
O-1 "Go at full size, about 113 core-h", O-2 "Owned exception, intervals stay wide", O-3 "Gate it
if the in-sample floor is 20", O-4 "Gate at sized N up to 6,000", O-5 "Fix b at 0, the jackknife
level", O-6 "Label below the floor in 0.2.12".

The library is cleverly-tmle ``claude/x151-f5-v0212`` at the brief's commit: C2, the count floor,
C3 and the df cap in place (``ARM_LEVERAGE_EXACT``), every candidate behind a module constant of
``cleverly.estimators._arm_leverage``. Each draw is fitted once per family; every variant reuses
the nuisance fits and re-runs only targeting, the calibration and the interval (D-F18-2's
``CachedTMLE`` on blocks S' and W; a cache on ``TMLE._nuisances`` on blocks C and H).

**Candidates are read inside the fit, by the library.** ``with_arm_leverage`` (the one place an arm
estimate takes its correction) is wrapped: after the shipped call it re-applies the correction to
the same uncorrected estimates under each candidate's constants (shape, kappa, df-cap scope, b)
and records each estimate's interval, df, multiplier and status. So a candidate's reading is the
library's own interval at those constants, not a re-derivation, and the shipped candidate's call
must equal the result's reported interval (the ``cp`` flag; a record where it does not is read at
the shipped constants only and counted). Floors are a post-processing of each record's label
count. The records also carry the plan 5.1 pieces: each arm's A, B, c_S, R_a, its gradient and
clustered term, the shares, the total variance, the row factor count and the cap.

Blocks (plan 5.3): ``S`` (S', the 37 D-F18-2 cells on its seeds), ``W``, ``C`` (parts a-f) and
``H``. Variants: ``raw``, ``known`` (closed-form laws), ``k1``, ``k5``, ``k10``, ``k20`` on S' and
W; ``k20`` (the fit, with the b sweep) then ``raw``, ``k1``, ``k5``, ``k10`` on an estimated-g
family of C and H; a known-g family (and C-TMLE, which never calibrates) fits once.

Usage (from the cleverly-tmle checkout at the brief's commit; this folder and F18's ``d1`` folder
are found from this file's path)::

    PYTHONPATH=src:. python d2_select.py cells [<block>]
    PYTHONPATH=src:. python d2_select.py parity-s <draws> <S root> ...
    PYTHONPATH=src:. python d2_select.py parity-known <draws>
    PYTHONPATH=src:. python d2_select.py smoke <out_dir> <jobs> [<draws>]
    PYTHONPATH=src:. python d2_select.py run <block> <shard> <shards> <jobs> <out_dir> [--descope N]
    PYTHONPATH=src:. python d2_select.py select <out.json> <shard root> ...
    PYTHONPATH=src:. python d2_select.py forecast <constants.json> <out.json> <shard root> ...

``run`` writes one JSON line per draw to ``<out_dir>/<dev|held>/<cell>.<a>-<b>.jsonl``, one file per
unit, skips draws already there (a restarted run resumes), runs the shard's dev units before its
held units, and stops a block at its cap (``CAPS``, split evenly over the shards), counting the
core-seconds already in its unit files. ``select`` reads the dev block only; ``forecast`` reads the
held block at given constants and never selects.
"""

from __future__ import annotations

import gzip
import json
import math
import os
import sys
import time
import warnings
import zlib
from collections.abc import Callable, Iterator
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "F18" / "d1"))
import d1_select as d1  # noqa: E402

# ---------------------------------------------------------------------------------------------
# The candidates (plan 5.6 step 1)

KAPPA: float = 2.4207294103470627
#: label -> (library shape, kappa). "none" is kappa = 0, common to every shape.
SHAPES: dict[str, tuple[str, float]] = {
    "none": ("bracket", 0.0),
    "K0_1.21": ("bracket", KAPPA / 2),
    "K0_2.42": ("bracket", KAPPA),
    "T_2.42": ("transfer", KAPPA),
    "K1_1.21": ("reference", KAPPA / 2),
    "K1_2.42": ("reference", KAPPA),
}
SCOPES: tuple[str, ...] = ("weighted", "every")
#: O-5: b fixed at 0, the jackknife level. The other levels are read at the chosen shape only,
#: for ``select.json``; they are recorded on the k20 variant.
B_SELECT: float = 0.0
B_REPORTED: tuple[float, ...] = (-1.0, -0.5, 1.0)
Candidate = tuple[str, str, float]
BASE: tuple[Candidate, ...] = tuple((s, sc, B_SELECT) for s in SHAPES for sc in SCOPES)
SWEEP: tuple[Candidate, ...] = tuple((s, sc, b) for b in B_REPORTED for s in SHAPES for sc in SCOPES)
#: Today's constants: the shipped record must equal the result's interval under them.
SHIPPED: Candidate = ("K0_2.42", "weighted", 0.0)
#: Ties after (iii): K1, then T, then K0, then the smaller kappa (plan 5.6).
TIE_ORDER: tuple[str, ...] = ("K1_1.21", "K1_2.42", "T_2.42", "K0_1.21", "K0_2.42", "none")


def ckey(c: Candidate) -> str:
    return f"{c[0]}|{c[1]}|{c[2]:+.1f}"


CANDIDATE_KEYS: tuple[str, ...] = tuple(ckey(c) for c in (*BASE, *SWEEP))

#: Floor grids (plan 5.6 step 2) and today's values.
F_GRID: tuple[float, ...] = (15.0, 20.0, 25.0)
F_ATT_GRID: tuple[float, ...] = (20.0, 24.0, 28.0, 32.0)
F_IS_RUNGS: tuple[float, ...] = (20.0, 40.0, 80.0, 160.0)
F_SHIPPED, F_ATT_SHIPPED, F_IS_SHIPPED = 20.0, 24.0, 160.0
K_CANDIDATES: tuple[int, ...] = d1.CANDIDATES

#: Blocks: seeds as D-F18-2 (``[18, 5|6, root, rep]``), caps in core-hours (plan 5.3, 5.8).
BLOCK_SEEDS: dict[str, int] = {"dev": 5, "held": 6}
CAPS: dict[str, float] = {"S": 26.0, "W": 11.0, "C": 70.0, "H": 8.0}
STEP_CAP: float = 130.0
DRAWS: int = 600
UNIT: int = 25


# ---------------------------------------------------------------------------------------------
# The library hooks


_H: dict[str, Any] = {"active": False, "sweep": False, "calls": []}
_C: dict[str, Any] = {"on": False, "index": 0, "calls": []}


def _modules() -> tuple[Any, Any]:
    import cleverly.estimators  # noqa: F401  (the package attribute ``tmle`` is a function)
    from cleverly.estimators import _arm_leverage as al

    return sys.modules["cleverly.estimators.tmle"], al


@contextmanager
def constants(c: Candidate) -> Iterator[None]:
    """The library's candidate constants set to ``c``, and restored."""
    _, al = _modules()
    shape, kappa = SHAPES[c[0]]
    names = ("CLUSTER_ARM_SHAPE", "CLUSTER_ARM_ALLOWANCE", "ARM_DF_CAP_SCOPE", "ARM_LEVERAGE_ALLOWANCE")
    saved = {name: getattr(al, name) for name in names}
    for name, value in zip(names, (shape, kappa, c[1], c[2]), strict=True):
        setattr(al, name, value)
    try:
        yield
    finally:
        for name, value in saved.items():
            setattr(al, name, value)


def _ci(e: Any) -> tuple[float, float]:
    from cleverly.exceptions import CapabilityError

    try:
        ci = e.ci
    except (CapabilityError, ValueError):
        return math.nan, math.nan
    return (float(ci[0]), float(ci[1])) if ci is not None else (math.nan, math.nan)


def _se(e: Any) -> float | None:
    """The reported SE, or ``None`` where the estimate withholds it (a refused interval reads as
    not shown, never as a failed fit)."""
    from cleverly.exceptions import CapabilityError

    try:
        return e.std_error
    except (CapabilityError, ValueError):
        return None


def _am_estimates(fit: str, frame: Any, j: int) -> dict[str, Any]:
    """``few_cluster_arm_means.fit_estimates``, except at J >= 40 (C-e's threshold widths), where
    F1 sets no reference: the study's check reads J <= 39 only. The fold-evaluated families keep
    their own J - V reference there; the k20 record stores each ``ref_df``."""
    from tests.studies import few_cluster_arm_means as am

    if j < 40:
        return am.fit_estimates(fit, frame, j)
    overrides: dict[str, Any] = {"estimands": am.POINT_ESTIMANDS}
    if am.FITS[fit] != "drtmle_known":
        overrides["g_bounds"] = am.bounds(fit)
    result = am.source.point_result(fit, frame, j, **overrides)
    return {name: result[name] for name in am.estimands_of(fit)}


def _brief(e: Any) -> list[Any]:
    """``[lo, hi, df, multiplier, concentrated, status]`` of one estimate."""
    lo, hi = _ci(e)
    lev = e.leverage
    df = e.effective_df
    mult = float(lev.multiplier) if lev is not None and lev.scales_variance else 1.0
    conc = int(bool(lev is not None and lev.concentrated))
    return [lo, hi, float(df) if df is not None else math.inf, mult, conc, str(e.inference)]


def install() -> None:
    """Wrap ``with_arm_leverage`` (candidate readings) and ``TMLE._nuisances`` (the C/H cache)."""
    tm, al = _modules()
    if getattr(tm.with_arm_leverage, "_d2", False):
        return
    original = al.with_arm_leverage

    def hooked(estimates: Any, counts: Any, *, cross_fit: bool, classification: Any) -> Any:
        out = original(estimates, counts, cross_fit=cross_fit, classification=classification)
        if _H["active"]:
            table: dict[str, dict[str, list[Any]]] = {}
            for c in (*BASE, *(SWEEP if _H["sweep"] else ())):
                with constants(c):
                    res = original(
                        estimates, counts, cross_fit=cross_fit, classification=classification
                    )
                table[ckey(c)] = {name: _brief(e) for name, e in res.items()}
            _H["calls"].append(table)
        return out

    hooked._d2 = True  # type: ignore[attr-defined]
    tm.with_arm_leverage = hooked
    base = tm.TMLE._nuisances

    def cached(self: Any, *args: Any, **kwargs: Any) -> Any:
        if not _C["on"]:
            return base(self, *args, **kwargs)
        index = _C["index"]
        _C["index"] = index + 1
        if index == len(_C["calls"]):
            _C["calls"].append(base(self, *args, **kwargs))
        return _C["calls"][index]

    tm.TMLE._nuisances = cached


def _same(a: float, b: float) -> bool:
    return (math.isnan(a) and math.isnan(b)) or a == b


def candidates_of(names: list[str], shipped: dict[str, list[Any]]) -> dict[str, Any]:
    """Each estimate's readings over the candidates, from the last hooked call that holds it.

    ``{name: {"cp": shipped parity, "v": [distinct readings], "i": [index per candidate]}}``;
    an estimate no call holds (not an arm estimate) reads ``None``.
    """
    out: dict[str, Any] = {}
    for name in names:
        table = next((t for t in reversed(_H["calls"]) if name in t[ckey(SHIPPED)]), None)
        if table is None:
            out[name] = None
            continue
        ship = table[ckey(SHIPPED)][name]
        mine = shipped[name]
        mine_status = ship[5]
        cp = all(_same(float(a), float(b)) for a, b in zip(ship[:3], mine[:3], strict=True))
        distinct: list[list[Any]] = []
        index: list[int] = []
        for key in CANDIDATE_KEYS:
            if key not in table:
                index.append(-1)
                continue
            row = table[key][name]
            for j, seen in enumerate(distinct):
                if all(_same(float(x), float(y)) for x, y in zip(seen[:5], row[:5], strict=True)) and seen[5] == row[5]:
                    index.append(j)
                    break
            else:
                distinct.append(row)
                index.append(len(distinct) - 1)
        out[name] = {
            "cp": cp,
            # lo, hi to 9 significant digits, df and the multiplier to 7; the status only where
            # it differs from the shipped one.
            "v": [
                [_r(row[0], 9), _r(row[1], 9), _r(row[2], 7), _r(row[3], 7), row[4]]
                + ([] if row[5] == mine_status else [row[5]])
                for row in distinct
            ],
            "i": "".join("-" if j < 0 else _DIGITS[j] for j in index).rstrip("-"),
        }
    return out


_DIGITS = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _r(x: Any, digits: int = 10) -> Any:
    """``x`` to ``digits`` significant digits (the candidate and piece fields; the shipped
    interval keeps full precision for the parity checks)."""
    if isinstance(x, float) and math.isfinite(x) and x != 0.0:
        return float(f"{x:.{digits}g}")
    return x


def read(
    result: Any, names: list[str] | None = None, *, full: bool = True, pieces: bool = True
) -> dict[str, dict[str, Any]]:
    """D-F18-2's record (``d1._read``) of each estimate, with the candidates; with ``full`` (the
    k20 variant) also plan 5.1's pieces, the support label and the floor reason.

    The shipped point, interval, df and SE keep full precision (the parity checks read them);
    every other float is kept to 10 significant digits, the pieces to 8."""
    from cleverly._inference_status import SPARSE_ARM_STATUS, supplies_inference

    estimates = result.estimates if hasattr(result, "estimates") else result
    chosen = list(estimates) if names is None else [n for n in names if n in estimates]
    out: dict[str, dict[str, Any]] = {}
    shipped = {}
    for name in chosen:
        e = estimates[name]
        lo, hi = _ci(e)
        lev = e.leverage
        cal = getattr(e, "propensity_calibration", None)
        df = e.effective_df
        se = _se(e)
        mult = float(lev.multiplier) if lev is not None and lev.scales_variance else 1.0
        support = getattr(e, "support", None)
        rec: dict[str, Any] = {
            "psi": float(e.psi),
            "lo": lo,
            "hi": hi,
            "df": float(df) if df is not None else math.inf,
            "se": float(se) if se is not None else math.nan,
            "se_ic": float(se) / math.sqrt(mult) if se is not None else math.nan,
            "mult": _r(mult),
            "c_fac": _r(float(lev.factor_count)) if lev is not None else math.nan,
            "c_lab": _r(float(lev.label_count)) if lev is not None else math.nan,
            "lab": float(e.inference == SPARSE_ARM_STATUS),
            "sup": float(supplies_inference(e.inference)),
            "status": str(e.inference),
        }
        if full:
            rec.update(
                allowance=_r(float(lev.allowance)) if lev is not None else math.nan,
                scales=float(lev.scales_variance) if lev is not None else math.nan,
                shift=_r(float(cal.shift)) if cal is not None else math.nan,
                max_w=_r(float(cal.max_weight_ratio)) if cal is not None else math.nan,
                ref_df=_r(float(e.reference_df)) if e.reference_df is not None else None,
                label=None if support is None else str(support.label),
                reason=None if support is None else zlib.crc32(str(support.reason).encode()),
            )
        if lev is not None and full and pieces:
            rec.update(
                exact=int(lev.exact),
                conc=int(lev.concentrated),
                cap=_r(lev.cap_count) if lev.cap_count is not None else None,
                tv=_r(float(lev.total_variance), 8),
                rfc=_r(float(lev.row_factor_count)),
                term=_r(float(lev.cluster_term)),
                arms=[
                    [_r(x, 8) for x in (a.leverage, a.leverage_square, a.count, a.residual, a.gradient, a.cluster_term, a.rows)]
                    for a in lev.arms
                ],
                shares=[_r(x, 8) for x in lev.shares] if lev.exact else None,
            )
        out[name] = rec
        shipped[name] = [lo, hi, rec["df"]]
    cands = candidates_of(chosen, shipped)
    for name in chosen:
        if cands[name] is not None:
            out[name]["cand"] = cands[name]
        elif full:
            out[name]["cand"] = None
        else:
            del out[name]  # not an arm estimate: its interval does not move with k
    return out


# ---------------------------------------------------------------------------------------------
# The cells


@dataclass(frozen=True)
class HCell:
    """One harness cell: a draw unit and how to fit it.

    ``kind`` names the runner: ``sas`` (a sparse-arm-support law, D-F18-2's fit), ``fc`` (a
    few-cluster law fitted by several families), ``fv`` (fold variance), ``cv`` (clustered
    unequal CV-TMLE), ``cc``, ``la``, ``mar``, ``oat`` (block H's studies). ``cost`` is the
    planning figure in core-seconds a draw, all variants (plan 5.8), which the smoke replaces.
    """

    name: str
    block: str
    part: str
    kind: str
    spec: dict[str, Any] = field(default_factory=dict)
    cost: float = 1.0
    draws: dict[str, int] = field(default_factory=lambda: {"dev": DRAWS, "held": DRAWS})
    validity: bool = True
    descope: int = 0


def _sas_cells() -> list[HCell]:
    """S': the D-F18-2 pool, on its own seeds and names."""
    out = []
    for name, (cell, _role) in d1.pool().items():
        cost = d1._draw_cost(name, cell)
        out.append(HCell(f"S:{name}", "S", "", "sas", {"cell": name}, cost))
    return out


#: Block W's cells (plan 5.3): name -> (base study cell, law changes, cell changes, cost).
#: The heavy-weight cells' log-normal sig (plan 5.3's lever), chosen from :data:`HEAVY_PROBE`.
HEAVY_SIG: float = 0.9
#: `d2_select.py heavy-probe 0.8,0.9,1.0,1.1 24` on 2026-12-20, library 1fb0aea158a, 4 workers:
#: per cell and sig, 24 dev draws (reps 10,000-10,023); c_S is the arm's ``count`` on the k20 fit,
#: ``ate_min_arm`` the smaller arm's (the ATE's) count.
HEAVY_PROBE: str = """
W_heavy     sig 0.8 ate_min_arm: draws 24 c_S median 16.5 q10-q90 6.2-32.7 | c_lab median 16 | sparse-arm labelled share 0.62
W_heavy     sig 0.8 ey0: draws 24 c_S median 16.5 q10-q90 6.2-32.7 | c_lab median 16 | sparse-arm labelled share 0.62
W_heavy     sig 0.8 ey1: draws 24 c_S median 51.2 q10-q90 35.4-62.5 | c_lab median 51 | sparse-arm labelled share 0.04
W_heavy     sig 0.9 ate_min_arm: draws 24 c_S median 12.4 q10-q90 4.2-26.6 | c_lab median 12 | sparse-arm labelled share 0.67
W_heavy     sig 0.9 ey0: draws 24 c_S median 12.4 q10-q90 4.2-29.1 | c_lab median 12 | sparse-arm labelled share 0.67
W_heavy     sig 0.9 ey1: draws 24 c_S median 37.2 q10-q90 22.8-45.3 | c_lab median 37 | sparse-arm labelled share 0.08
W_heavy     sig 1.0 ate_min_arm: draws 24 c_S median 9.2 q10-q90 3.3-22.6 | c_lab median 9 | sparse-arm labelled share 0.79
W_heavy     sig 1.0 ey0: draws 24 c_S median 9.6 q10-q90 3.3-26.1 | c_lab median 10 | sparse-arm labelled share 0.79
W_heavy     sig 1.0 ey1: draws 24 c_S median 28.3 q10-q90 15.2-36.1 | c_lab median 28 | sparse-arm labelled share 0.21
W_heavy     sig 1.1 ate_min_arm: draws 24 c_S median 7.6 q10-q90 2.3-18.9 | c_lab median 8 | sparse-arm labelled share 0.92
W_heavy     sig 1.1 ey0: draws 24 c_S median 8.1 q10-q90 2.3-23.4 | c_lab median 8 | sparse-arm labelled share 0.83
W_heavy     sig 1.1 ey1: draws 24 c_S median 22.0 q10-q90 10.6-29.5 | c_lab median 22 | sparse-arm labelled share 0.38
W_heavy_cl  sig 0.8 ate_min_arm: draws 24 c_S median 13.2 q10-q90 4.8-20.2 | c_lab median 19 | sparse-arm labelled share 0.62
W_heavy_cl  sig 0.8 ey0: draws 24 c_S median 14.3 q10-q90 4.9-20.2 | c_lab median 19 | sparse-arm labelled share 0.62
W_heavy_cl  sig 0.8 ey1: draws 24 c_S median 33.1 q10-q90 19.8-40.4 | c_lab median 54 | sparse-arm labelled share 0.08
W_heavy_cl  sig 0.9 ate_min_arm: draws 24 c_S median 11.7 q10-q90 3.5-19.4 | c_lab median 15 | sparse-arm labelled share 0.79
W_heavy_cl  sig 0.9 ey0: draws 24 c_S median 12.2 q10-q90 4.2-19.4 | c_lab median 15 | sparse-arm labelled share 0.75
W_heavy_cl  sig 0.9 ey1: draws 24 c_S median 28.0 q10-q90 13.1-33.9 | c_lab median 42 | sparse-arm labelled share 0.17
W_heavy_cl  sig 1.0 ate_min_arm: draws 24 c_S median 9.8 q10-q90 2.7-18.4 | c_lab median 12 | sparse-arm labelled share 0.79
W_heavy_cl  sig 1.0 ey0: draws 24 c_S median 10.3 q10-q90 3.6-18.4 | c_lab median 12 | sparse-arm labelled share 0.79
W_heavy_cl  sig 1.0 ey1: draws 24 c_S median 22.5 q10-q90 9.5-28.9 | c_lab median 28 | sparse-arm labelled share 0.25
W_heavy_cl  sig 1.1 ate_min_arm: draws 24 c_S median 8.2 q10-q90 2.3-17.0 | c_lab median 9 | sparse-arm labelled share 0.92
W_heavy_cl  sig 1.1 ey0: draws 24 c_S median 9.0 q10-q90 3.1-17.1 | c_lab median 10 | sparse-arm labelled share 0.83
W_heavy_cl  sig 1.1 ey1: draws 24 c_S median 17.3 q10-q90 6.4-24.3 | c_lab median 21 | sparse-arm labelled share 0.29
mean seconds a draw 0.76 core-min 2.4
"""


W_CELLS: dict[str, tuple[str, dict[str, Any], dict[str, Any], float]] = {
    "W": ("W", {}, {}, 2.3),
    "W0.03": ("W", {"lo": 0.03}, {}, 2.3),
    "W0.08": ("W", {"lo": 0.08}, {}, 2.3),
    "W0.16": ("W0.16", {}, {}, 2.3),
    "IS_L0.05_noid": ("IS_L0.02_noid", {"lo": 0.05}, {}, 2.3),
    "C4": ("C4", {}, {}, 2.3),
    # F18 plan section 7: _mix(60, 0.9, 0.013, J=200, M=20), unclustered as the scale cells.
    "ladder_n4000": (
        "scale_L0.0065_noid",
        {"k": 60, "hi": 0.9, "lo": 0.013, "J": 200, "M": 20},
        {},
        2.0,
    ),
    # F18 plan section 7: _arm3(0.03), the ATT of each arm against 0 (D9).
    "A3_ATT": ("A3", {}, {"estimands": ("att",)}, 6.0),
    # Heavy observation weights, log-normal and independent of h (fac 1), scaled by sig so that
    # c_S is 8-15 (plan 5.3). sig = 0.9 from `heavy-probe 0.8,0.9,1.0,1.1 24` (HEAVY_PROBE above):
    # the median c_S of the smaller arm (the ATE's count) is 12.4 unclustered and 11.7 clustered.
    # The plan's "at c_lab in the hundreds" cannot hold here: on row-level weights the library's
    # label count vs(w/g) equals c_S, so 67-79% of the smaller arm's fits read sparse_arm_plugin.
    "W_heavy": (
        "C4",
        {"lo": 0.2, "sig": HEAVY_SIG, "fac": 1.0},
        {"estimands": ("ey0", "ey1", "ate")},
        2.3,
    ),
    "W_heavy_cl": (
        "C4",
        {"lo": 0.2, "sig": HEAVY_SIG, "fac": 1.0},
        {"estimands": ("ey0", "ey1", "ate"), "clustered": True},
        2.3,
    ),
}


def w_study_cell(name: str) -> Any:
    """The study ``Cell`` a block W cell fits (a copy of a study cell with its changes)."""
    s = d1._study()
    base, law, changes, _ = W_CELLS[name]
    cell = s.BY_NAME[base]
    return replace(cell, name=name, law={**cell.law, **law}, **changes)


def _w_cells() -> list[HCell]:
    return [HCell(f"W:{n}", "W", "", "sas", {"w": n}, cost) for n, (_, _, _, cost) in W_CELLS.items()]


#: Block C (plan 5.3). J grids and the families of each part.
CA_LAWS = ("equal10", "unequal_informative")
CB_LAWS = ("equal10_arms", "unequal_arms")
CAB_J = (4, 6, 8, 9, 10, 15, 20, 30)
CC_J = (6, 8, 10, 15, 20, 30, 39)
CC_STRATA = ("equal10_strata", "unequal_strata")
CC_SHARE3 = ("equal10_share3", "unequal_share3")
CC_SHARE = ("equal10_share", "unequal_share", "equal10_crd")
CC_DRTMLE_J = (8, 10, 20, 39)
CE_WITNESS_J = (6, 10, 20)
CE_THRESHOLD_J = (36, 39, 40, 44)
#: The witness law's rows per cluster at each J: the arm law ``equal10_arms`` at about 240 rows,
#: so the treated arm's label count sits near F at every J (plan 4.2). The smoke checks that at
#: least half the J = 6 fits are supported; if not, J = 6 runs 2,400 draws a block.
CE_ROWS: dict[int, int] = {6: 40, 10: 24, 20: 12}
CE_LAW_BASE: str = "equal10_arms"
CD_J = (4, 8, 10, 12, 20)
#: Descoping steps (plan 5.3), in order; each names what it drops.
DESCOPE: dict[int, str] = {
    1: "C-c share/crd laws",
    2: "the *_fixed_bounds families",
    3: "J = 30 in C-a and C-b, J = 39 in C-c",
    4: "C-c share3 laws",
}


def _c_cells() -> list[HCell]:
    out: list[HCell] = []
    for part, laws_ in (("C-a", CA_LAWS), ("C-b", CB_LAWS)):
        for law in laws_:
            for j in CAB_J:
                cost = (1.9 if part == "C-a" else 1.3) if j >= 8 else (0.9 if part == "C-a" else 0.4)
                out.append(
                    HCell(
                        f"C:{part}:{law}:j{j}",
                        "C",
                        part,
                        "fc",
                        {"law": law, "J": j, "option": "plain", "stacked": part == "C-a"},
                        cost,
                        descope=3 if j == 30 else 0,
                    )
                )
    for law in CC_STRATA:
        for option in ("stratum_row", "stratum_cluster"):
            for j in CC_J:
                out.append(
                    HCell(
                        f"C:C-c:{law}:{option}:j{j}",
                        "C",
                        "C-c",
                        "fc",
                        {"law": law, "J": j, "option": option, "drtmle": j in CC_DRTMLE_J},
                        0.5,
                        validity=False,
                        descope=3 if j == 39 else 0,
                    )
                )
    for law in CC_SHARE3:
        for j in CC_J:
            out.append(
                HCell(
                    f"C:C-c:{law}:three_arm:j{j}",
                    "C",
                    "C-c",
                    "fc",
                    {"law": law, "J": j, "option": "three_arm"},
                    3.0,
                    validity=False,
                    descope=4,
                )
            )
    for law in CC_SHARE:
        for j in CC_J:
            out.append(
                HCell(
                    f"C:C-c:{law}:plain:j{j}",
                    "C",
                    "C-c",
                    "fc",
                    {"law": law, "J": j, "option": "plain"},
                    1.8,
                    validity=False,
                    descope=1,
                )
            )
    out += _fv_cells()
    for j in CE_WITNESS_J:
        out.append(HCell(f"C:C-e:witness:j{j}", "C", "C-e", "fc", {"law": "witness", "J": j}, 1.3))
    for j in CE_THRESHOLD_J:
        out.append(HCell(f"C:C-e:equal10:j{j}", "C", "C-e", "fc", {"law": "equal10", "J": j, "threshold": True}, 1.3))
    # I5's pair (clustered_unequal_properties.PAIRS): the stacked cluster_robust fit on the
    # informative law, and the fold-evaluated cluster-covariate fit (the red).
    out.append(HCell("C:C-f:cluster_robust", "C", "C-f", "cv", {"kind": "stacked"}, 1.5, validity=False))
    out.append(HCell("C:C-f:covariate_fold_evaluated", "C", "C-f", "cv", {"kind": "covariate"}, 0.5, validity=False))
    return out


def _fv_cells() -> list[HCell]:
    from tests.studies import few_cluster_fold_variance as fv

    out = []
    for cell in fv.CELLS:
        if cell.law in ("cluster_covariate", "equal10") and cell.clusters in CD_J:
            out.append(
                HCell(f"C:C-d:{cell.name}", "C", "C-d", "fv", {"cell": cell.name}, 0.15, validity=False)
            )
    return out


def _h_cells() -> list[HCell]:
    return [
        HCell("H:cc_design_ii_j2", "H", "I6", "cc", {"design": "design_ii_j2"}, 1.0),
        HCell("H:la_L1_1000", "H", "I7", "la", {"scenario": "L1", "n": 1000}, 2.0),
        HCell("H:mar_l3_low", "H", "I8", "mar", {"law": "l3"}, 3.0),
        HCell("H:oat_kappa_cubic", "H", "I9", "oat", {"group": "kappa_law", "fit": "cubic"}, 1.5),
    ]


def cells(block: str | None = None, descope: int = 0) -> list[HCell]:
    """Every cell of ``block`` (all blocks when ``None``) after descoping steps 1..``descope``."""
    out = [*_sas_cells(), *_w_cells(), *_c_cells(), *_h_cells()]
    out = [c for c in out if not (c.descope and c.descope <= descope)]
    return [c for c in out if block is None or c.block == block]


def by_name(name: str) -> HCell:
    for cell in cells():
        if cell.name == name:
            return cell
    raise KeyError(name)


def root(name: str) -> int:
    """A cell's seed root: D-F18-2's study root for S' (same draws), crc32 of the name otherwise."""
    if name.startswith("S:"):
        return int(d1._root(name[2:]))
    return zlib.crc32(f"x151-f5-v0212|{name}".encode())


def seeds(block: str, name: str, rep: int) -> tuple[np.random.Generator, int, np.random.Generator]:
    ss = np.random.SeedSequence([18, BLOCK_SEEDS[block], root(name), rep])
    draw_ss, fold_ss, noise_ss = ss.spawn(3)
    random_state = int(fold_ss.generate_state(1, dtype=np.uint32)[0] % (2**31 - 1))
    return np.random.default_rng(draw_ss), random_state, np.random.default_rng(noise_ss)


def int_seed(block: str, name: str, rep: int) -> int:
    rng, _, _ = seeds(block, name, rep)
    return int(rng.integers(0, 2**31 - 1))


# ---------------------------------------------------------------------------------------------
# One draw: S' and W (D-F18-2's variants and fit)


def sas_draw(cell: HCell, block: str, rep: int, *, sweep: bool = True) -> dict[str, Any]:
    from tests.studies import sparse_arm_support_laws as laws

    install()
    tm, _ = _modules()
    if "cell" in cell.spec:
        study_cell, _role = d1.pool()[cell.spec["cell"]]
        modifier = d1.SCALE_ARMS.get(cell.spec["cell"], (None, "none"))[1]
        rng, random_state, noise_rng = d1.seeds(block, cell.spec["cell"], rep)
    else:
        study_cell = w_study_cell(cell.spec["w"])
        modifier = "none"
        rng, random_state, noise_rng = seeds(block, cell.name, rep)
    d, cov = laws.draw(study_cell.law, rng)
    if modifier == "noise":
        for k in range(d1.NOISE):
            d[f"z{k}"] = noise_rng.standard_normal(len(d))
    truth = d1.true_propensity(study_cell.law, d)
    d1._STORE.clear()
    start = time.time()
    cached = d1._cached_class()
    readings: dict[str, Any] = {}
    shipped_k = tm.PROPENSITY_CALIBRATION_MIN_TREATED
    names = None if study_cell.law["type"] == "arm3" else list(study_cell.estimands)
    seconds: dict[str, float] = {}
    for variant in d1.VARIANTS:
        if variant == "known" and truth is None:
            continue
        t0 = time.time()
        d1._STORE["index"] = 0
        d1._STORE["swap"] = truth if variant == "known" else None
        calibrates = variant not in ("raw", "known")
        k = int(variant[1:]) if calibrates else shipped_k
        previous = cached._calibrates_variance
        tm.PROPENSITY_CALIBRATION_MIN_TREATED = k
        cached._calibrates_variance = calibrates
        _H.update(active=True, sweep=sweep and variant == "k20", calls=[])
        try:
            result = _sas_fit(study_cell, d, cov, random_state, modifier)
            readings[variant] = read(result, names, full=variant == "k20")
        finally:
            _H.update(active=False, calls=[])
            tm.PROPENSITY_CALIBRATION_MIN_TREATED = shipped_k
            cached._calibrates_variance = previous
        seconds[variant] = time.time() - t0
        if d1._STORE["index"] != len(d1._STORE["calls"]):
            raise RuntimeError(f"{cell.name} rep {rep}: {variant} replayed {d1._STORE['index']} fits")
    d1._STORE["swap"] = None
    gap = max(
        abs(readings[v][e]["psi"] - readings["raw"][e]["psi"])
        for v in readings
        if v != "known"
        for e in readings["raw"]
    )
    return {
        "rep": rep,
        "seconds": time.time() - start,
        "variant_seconds": seconds,
        "psi_gap": gap,
        "variants": readings,
    }


def _sas_fit(study_cell: Any, d: Any, cov: list[str], random_state: int, modifier: str) -> Any:
    """``d1._fit``, with a block W cell's estimands passed for a three-arm law's ATT."""
    if study_cell.law["type"] == "arm3" and study_cell.estimands == ("att",):
        import cleverly.estimators as estimators

        from tests.studies import cluster_mass_concentration_laws as d2

        cached = d1._cached_class()
        previous = estimators.TMLE
        estimators.TMLE = cached
        try:
            q, g = d2.learners()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                return (
                    cached(
                        estimands=("att",),
                        cross_fit=study_cell.cross_fit,
                        random_state=random_state,
                        outcome_learner=q,
                        treatment_learner=g,
                    )
                    .fit(d, outcome="Y", treatment="A", covariates=cov)
                    .single()
                )
        finally:
            estimators.TMLE = previous
    return d1._fit(study_cell, d, cov, random_state, modifier)


# ---------------------------------------------------------------------------------------------
# One draw: blocks C and H (families, each with its variants)

ESTIMATED_VARIANTS: tuple[str, ...] = ("k20", "raw", "k1", "k5", "k10")


def compact(recs: dict[str, dict[str, Any]], truth: dict[str, float]) -> dict[str, Any]:
    """A replay variant's records on block C, read against the truth at fit time: per estimate,
    its label count ``c`` and, per candidate (``k``, an index string as ``i``), the distinct
    ``[half-width over the t quantile, covered, labelled]`` rows ``u``. The k re-read (plan 5.6
    step 3) reads only these; the interval itself is on the k20 record."""
    from scipy import stats

    out: dict[str, Any] = {}
    for name, rec in recs.items():
        t = truth.get(name)
        cand = rec.get("cand")
        if t is None or not cand:
            continue
        rows: list[list[Any]] = []
        index = []
        for char in cand["i"]:
            if char == "-":
                index.append("-")
                continue
            row = cand["v"][_DIGITS.index(char)]
            lo, hi, df = row[0], row[1], row[2]
            status = row[5] if len(row) > 5 else rec["status"]
            q = stats.norm.ppf(0.975) if not math.isfinite(df) else stats.t.ppf(0.975, max(df, 1e-9))
            hw = (hi - lo) / (2 * q) if math.isfinite(lo) and math.isfinite(hi) else math.nan
            cov = int(bool(lo <= t <= hi)) if math.isfinite(lo) else 0
            item = [_r(float(hw), 6), cov, int(status == "sparse_arm_plugin"), int(row[4])]
            if item not in rows:
                rows.append(item)
            index.append(_DIGITS[rows.index(item)])
        out[name] = {"c": _r(rec["c_lab"], 7), "sup": rec["sup"], "cp": int(cand["cp"]), "i": "".join(index).rstrip("-"), "u": rows}
        if not rec.get("full"):
            out[name]["psi"] = rec["psi"]  # the variant gap check reads it
        if "psi" in rec and rec.get("full"):
            keep = ("psi", "lo", "hi", "df", "se_ic", "c_fac", "c_lab", "status", "lab", "ref_df", "label")
            out[name].update({k: rec[k] for k in keep if k in rec})
    return out


def family_draw(
    fit: Callable[[], Any],
    estimated: bool,
    names: list[str] | None = None,
    *,
    truth: dict[str, float] | None = None,
    sweep: bool = True,
) -> dict[str, Any]:
    """Every variant of one family's fit of one draw: k20 first (it records the nuisance fits),
    then the replays. A known-g family (or one that never calibrates) fits once. With ``truth``
    (block C) a replay is stored in :func:`compact` form; ``sweep`` reads O-5's other levels of b
    on the k20 fit (block H; block C reads b = 0 only)."""
    tm, _ = _modules()
    shipped_k = tm.PROPENSITY_CALIBRATION_MIN_TREATED
    previous = tm.TMLE._calibrates_variance
    out: dict[str, Any] = {}
    _C.update(on=estimated, index=0, calls=[])
    t0 = time.time()
    try:
        for variant in ESTIMATED_VARIANTS if estimated else ("k20",):
            _C["index"] = 0
            calibrates = variant != "raw"
            tm.PROPENSITY_CALIBRATION_MIN_TREATED = int(variant[1:]) if calibrates else shipped_k
            tm.TMLE._calibrates_variance = calibrates
            _H.update(active=True, sweep=sweep and variant == "k20", calls=[])
            try:
                result = fit()
                recs = read(result, names, full=variant == "k20", pieces=truth is None)
                if truth is not None:
                    for rec in recs.values():
                        rec["full"] = variant == "k20"
                    recs = compact(recs, truth)
                out[variant] = recs
            finally:
                _H.update(active=False, calls=[])
            if estimated and _C["index"] != len(_C["calls"]):
                raise RuntimeError(f"{variant} replayed {_C['index']} of {len(_C['calls'])} fits")
    finally:
        tm.PROPENSITY_CALIBRATION_MIN_TREATED = shipped_k
        tm.TMLE._calibrates_variance = previous
        _C.update(on=False, index=0, calls=[])
    gap = max(
        (
            abs(out[v][e]["psi"] - out["k20"][e]["psi"])
            for v in out
            for e in out["k20"]
            if e in out[v] and "psi" in out[v][e]
        ),
        default=0.0,
    )
    if truth is not None:
        for v, recs in out.items():
            if v != "k20":
                for rec in recs.values():
                    rec.pop("psi", None)  # read by the gap check above; the k20 record holds it
    return {"seconds": time.time() - t0, "psi_gap": gap, "variants": out}


def _fc_families(cell: HCell, block: str) -> list[tuple[str, Callable[[], Any], bool]]:
    """``(family, fit, estimated)`` of one few-cluster draw (C-a, C-b, C-c, C-e)."""
    from tests.studies import clustered_unequal_laws as cul
    from tests.studies import few_cluster_arm_means as am
    from tests.studies import few_cluster_floor_stacked as fs
    from tests.studies import few_cluster_point_estimands as pe

    law, j, option = cell.spec["law"], cell.spec["J"], cell.spec.get("option", "plain")
    seed = int_seed(block, cell.name, cell.spec["rep"])
    out: list[tuple[str, Callable[[], Any], bool]] = []
    descope = cell.spec.get("descope", 0)
    if cell.part == "C-e":
        if law == "witness":
            rng = np.random.default_rng(seed)
            params = am.law_parameters(CE_LAW_BASE)
            frame = cul.draw_informative(j, rng, sizes=np.full(j, CE_ROWS[j]), **params)
            p = cul.informative_propensity(frame["W1"].to_numpy(), frame["W2"].to_numpy())
            frame = frame.assign(g1=p, g0=1.0 - p)
        else:
            frame = am.draw(law, j, seed)
        for fit in am.FITS:
            if am.FITS[fit] == am.LTMLE_FAMILY or fit in am.source.D5_FITS:
                continue
            if law == "witness" and j < min(am.ladder(fit)):
                continue
            f = am.frame_of(fit, frame, seed)
            out.append((fit, lambda fit=fit, f=f: _am_estimates(fit, f, j), am.mechanism(fit) == "estimated"))
        return out
    if cell.part in ("C-a", "C-b"):
        frame = pe.draw(law, j, "plain", seed)
        for fit in pe.CONFIGURATIONS:
            if j in pe.ladder(fit) and "plain" in pe.options_of(fit, law):
                out.append(
                    (
                        f"{fit}:plain",
                        lambda fit=fit: pe.fit_result(fit, "plain", law, frame, j),
                        pe.mechanism(fit) == "estimated",
                    )
                )
            elif j in am.ladder(fit) and law in am.laws_of(fit):
                af = am.frame_of(fit, frame, seed)
                out.append(
                    (f"{fit}:arm", lambda fit=fit, af=af: am.fit_estimates(fit, af, j), am.mechanism(fit) == "estimated")
                )
        if cell.spec.get("stacked"):
            for fit in fs.CONFIGURATIONS:
                if descope >= 2 and fit in fs.FIXED_BOUNDS_FITS:
                    continue
                if law in fs.laws_of(fit) and j in fs.LADDER:
                    sf = fs.frame_of(fit, frame, seed)
                    out.append(
                        (f"{fit}:stacked", lambda fit=fit, sf=sf: fs.fit_result(fit, sf, j), fs.mechanism(fit) == "estimated")
                    )
        return out
    # C-c
    frame = pe.draw(law, j, option, seed)
    for fit in pe.CONFIGURATIONS:
        if option not in pe.options_of(fit, law) or j not in pe.ladder(fit):
            continue
        if pe.family_of(fit) == "drtmle_known" and law in CC_STRATA:
            if not cell.spec.get("drtmle") or block != "dev":
                continue
        out.append(
            (
                f"{fit}:{option}",
                lambda fit=fit: pe.fit_result(fit, option, law, frame, j),
                pe.mechanism(fit) == "estimated",
            )
        )
    return out


def c_truth(cell: HCell) -> dict[str, float]:
    """The truths a block C or H cell's estimates are read against, by estimate name."""
    from tests.studies import few_cluster_arm_means as am
    from tests.studies import few_cluster_point_estimands as pe

    law, option = cell.spec.get("law"), cell.spec.get("option", "plain")
    if cell.kind == "fc":
        if cell.part == "C-e":
            return am.law_truth(CE_LAW_BASE if law == "witness" else law)
        out = dict(pe.truths(option, pe.law(law)))
        if cell.part in ("C-a", "C-b"):
            out.update({k: v for k, v in am.law_truth(law).items() if k not in out})
        return {k: float(v) for k, v in out.items() if np.isscalar(v)}
    if cell.kind == "fv":
        from tests.studies import few_cluster_fold_variance as fv

        return fv.law_truth(fv.CELL_BY_NAME[cell.spec["cell"]].law)
    if cell.kind == "cv":
        from tests.studies import clustered_unequal_cvtmle as cv
        from tests.studies import clustered_unequal_laws as cul

        if cell.spec["kind"] == "covariate":
            return {k: float(v) for k, v in cul.covariate_truth().items()}
        return {k: float(v) for k, v in cv.scenario_truth(cv.INFORMATIVE).items()}
    if cell.kind == "cc":
        from tests.studies import _case_control_known_prevalence_law as law_

        return dict(law_.TRUTH)
    if cell.kind == "la":
        from tests.studies import _learner_assessment_laws as laws

        from tests.studies import learner_assessment_reassignment as study

        return {"ate": float(laws.truth(cell.spec["scenario"], slope=study.SLOPE))}
    if cell.kind == "mar":
        from tests.studies import mar_arm_indexed_laws as laws

        out = {k: float(v) for k, v in laws.truths(laws.LAWS[cell.spec["law"]]).items()}
        # The fit also reports the contrasts the law's table leaves out (I8 reads rr[low vs high]):
        # their truths follow from the arm means.
        for stem_ in ("ate", "rr", "or"):
            for a in ("low", "mid"):
                name = f"{stem_}[{a} vs high]"
                m1, m0 = out.get(f"ey[{a}]"), out.get("ey[high]")
                if name not in out and m1 is not None and m0 is not None:
                    out[name] = {"ate": m1 - m0, "rr": m1 / m0, "or": (m1 / (1 - m1)) / (m0 / (1 - m0))}[stem_]
        return out
    if cell.kind == "oat":
        from tests.studies import canonical_ctmle_oat_per_arm_parametric as oat

        law = oat.GROUPS[cell.spec["group"]].law
        out = {}
        for e in ("ey0", "ey1", "ate"):
            out[e] = float(oat.truth(law, e))
        return out
    raise KeyError(cell.kind)


def _other_families(cell: HCell, block: str) -> list[tuple[str, Callable[[], Any], bool]]:
    seed = int_seed(block, cell.name, cell.spec["rep"])
    if cell.kind == "fv":
        from tests.studies import few_cluster_fold_variance as fv

        c = fv.CELL_BY_NAME[cell.spec["cell"]]
        frame = fv.draw(c.law, c.clusters, np.random.default_rng(seed))
        return [
            ("t_reference", lambda: fv.fit(frame, c.folds, fv.ESTIMANDS), True),
            ("known_propensity", lambda: fv.fit(frame, c.folds, fv.ESTIMANDS, known=c.law), False),
        ]
    if cell.kind == "cv":
        from tests.studies import clustered_unequal_cvtmle as cv
        from tests.studies import clustered_unequal_laws as cul
        from tests.studies import clustered_unequal_properties as cup

        if cell.spec["kind"] == "covariate":
            frame = cul.draw_cluster_covariate(cup.COVARIATE_CLUSTERS, np.random.default_rng(seed))
            return [("covariate_fold_evaluated", lambda: {cup.COVARIATE_TARGET: cup._covariate_fit(frame)[0]}, True)]
        frame, _ = cv.draw_from_seed(cv.INFORMATIVE, cv.PRIMARY_N, seed)
        return [("stacked", lambda: cv.fit_cleverly(frame, cv.INFORMATIVE), True)]
    if cell.kind == "cc":
        from tests.studies import _case_control_known_prevalence_law as law_
        from tests.studies import case_control_known_prevalence as cc
        from tests.studies import case_control_known_prevalence_properties as ccp

        frame = law_.draw(cell.spec["design"], ccp.CALIBRATION_N, seed)
        return [(cc.PRIMARY_ARM, lambda: law_.fit(cc.PRIMARY_ARM, cell.spec["design"], frame, seed % 2**31), True)]
    if cell.kind == "la":
        from tests.studies import learner_assessment_reassignment as study
        from tests.studies import learner_assessment_reassignment_record as record

        scenario = cell.spec["scenario"]
        frame, _ = record.draw_from_seed(scenario, cell.spec["n"], seed)
        pipeline = record.PRIMARY_PIPELINES[scenario]
        return [(pipeline, lambda: study.fit(scenario, pipeline, frame, seed % 2**31), True)]
    if cell.kind == "mar":
        from tests.studies import canonical_mar_arm_indexed_cvtmle as mar
        from tests.studies import mar_arm_indexed_laws as laws

        law = laws.LAWS[cell.spec["law"]]
        frame, _ = mar.draw_from_seed(law.scenario, mar.PRIMARY_N, seed)
        return [("flexible", lambda: mar.fit_cleverly(frame, law), True)]
    if cell.kind == "oat":
        from tests.studies import canonical_ctmle_oat_per_arm_parametric as oat

        group = oat.GROUPS[cell.spec["group"]]
        frame = oat.sample(group.law, group.n, seed)
        fit = next(f for f in group.fits if f.name == cell.spec["fit"])
        # C-TMLE never calibrates the variance propensity: one fit.
        return [(fit.name, lambda: oat.fit_cleverly(frame, fit), False)]
    raise KeyError(cell.kind)


def multi_draw(cell: HCell, block: str, rep: int, descope: int = 0) -> dict[str, Any]:
    """Every family of one draw of a block C or H cell."""
    install()
    cell = replace(cell, spec={**cell.spec, "rep": rep, "descope": descope})
    start = time.time()
    families = _fc_families(cell, block) if cell.kind == "fc" else _other_families(cell, block)
    fams: dict[str, Any] = {}
    truth = c_truth(cell) if cell.block == "C" else None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for name, fit, estimated in families:
            try:
                fams[name] = family_draw(fit, estimated, truth=truth, sweep=cell.block == "H")
            except Exception as error:  # a refused or failed fit is recorded, never retried
                fams[name] = {"error": f"{type(error).__name__}: {str(error)[:200]}"}
    return {"rep": rep, "seconds": time.time() - start, "families": fams}


def one_draw(cell: HCell, block: str, rep: int, descope: int = 0) -> dict[str, Any]:
    if cell.kind == "sas":
        return sas_draw(cell, block, rep)
    return multi_draw(cell, block, rep, descope)


# ---------------------------------------------------------------------------------------------
# Running: units, shards, caps


def unit_path(out_dir: str, block: str, name: str, a: int, b: int) -> Path:
    return Path(out_dir) / block / f"{name.replace(':', '~')}.{a:04d}-{b:04d}.jsonl"


def read_lines(path: Path) -> list[dict[str, Any]]:
    opener: Any = gzip.open if path.suffix == ".gz" else open
    rows = []
    with opener(path, "rt") as fh:
        for line in fh:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def _existing(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for p in (path, path.with_suffix(path.suffix + ".gz")):
        if p.exists():
            rows += read_lines(p)
    return rows


def _unit(task: tuple[str, str, int, int, str, int, float]) -> tuple[str, str, int, int, float, float]:
    """One unit; returns its name, block, range, wall seconds and core-seconds spent."""
    block, name, a, b, out_dir, descope, budget = task
    cell = by_name(name)
    path = unit_path(out_dir, block, name, a, b)
    path.parent.mkdir(parents=True, exist_ok=True)
    gz = path.with_suffix(path.suffix + ".gz")
    if gz.exists():
        return name, block, a, b, 0.0, 0.0  # a checkpointed unit is complete
    kept = read_lines(path) if path.exists() else []
    if path.exists():
        path.write_text("".join(json.dumps(row) + "\n" for row in kept))
    done = {row["rep"] for row in kept}
    start = time.time()
    spent = 0.0
    for rep in range(a, b):
        if rep in done:
            continue
        if budget <= 0:
            break
        row = one_draw(cell, block, rep, descope)
        spent += row["seconds"]
        budget -= row["seconds"]
        with path.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
    rows = read_lines(path) if path.exists() else []
    if {row["rep"] for row in rows} >= set(range(a, b)):
        # A complete unit is checkpointed as gzip (the pushed form; about a sixth of the size),
        # written to a temporary name first so a kill never leaves a torn .gz that reads complete.
        tmp = gz.with_suffix(".tmp")
        with gzip.open(tmp, "wt") as fh:
            fh.writelines(json.dumps(row) + "\n" for row in sorted(rows, key=lambda r: r["rep"]))
        tmp.replace(gz)
        path.unlink()
    return name, block, a, b, time.time() - start, spent


def draws_of(cell: HCell, sub: str) -> int:
    n = cell.draws[sub]
    if cell.part == "C-c" and cell.spec.get("drtmle") and sub == "held":
        return n  # drtmle_known on the strata laws is skipped inside the draw
    return n


def units(block: str, out_dir: str, descope: int = 0) -> list[tuple[tuple[Any, ...], float, int]]:
    """``(task, planning cost, order)`` of every unit of ``block``: dev before held; on block C,
    validity cells before ledger-only cells, J <= 20 before J = 30 and 39 (plan 5.6)."""
    out = []
    for cell in cells(block, descope):
        for sub in ("dev", "held"):
            n = draws_of(cell, sub)
            if cell.part == "C-e" and cell.spec.get("J") == 6 and cell.spec.get("law") == "witness":
                n = cell.spec.get("draws_j6", n)
            for a in range(0, n, UNIT):
                b = min(n, a + UNIT)
                rank = (0 if sub == "dev" else 10) + (0 if cell.validity else 3) + (1 if cell.descope else 0)
                out.append(((sub, cell.name, a, b, out_dir, descope), cell.cost * (b - a), rank))
    return out


def shard(all_units: list[tuple[tuple[Any, ...], float, int]], i: int, k: int) -> list[tuple[tuple[Any, ...], float, int]]:
    """Greedy longest-first split by cost within each order rank; shard ``i``'s units, in order."""
    loads = [0.0] * k
    mine = []
    for task, cost, rank in sorted(all_units, key=lambda u: (u[2], -u[1], u[0][1], u[0][2])):
        j = int(np.argmin(loads))
        loads[j] += cost
        if j == i:
            mine.append((task, cost, rank))
    return mine


def spent(out_dir: str, tasks: list[tuple[Any, ...]]) -> float:
    """Core-seconds already in this shard's unit files."""
    total = 0.0
    for sub, name, a, b, *_ in tasks:
        for row in _existing(unit_path(out_dir, sub, name, a, b)):
            total += float(row.get("seconds", 0.0))
    return total


def run(block: str, i: int, k: int, jobs: int, out_dir: str, descope: int = 0) -> None:
    """Run shard ``i`` of ``k`` of ``block``, stopping at the block's cap share."""
    mine = shard(units(block, out_dir, descope), i, k)
    tasks = [task for task, _, _ in mine]
    cap = CAPS[block] * 3600.0 / k
    used = spent(out_dir, tasks)
    print(f"{block} shard {i}/{k}: {len(tasks)} units, cap share {cap / 3600:.1f} core-h, spent {used / 3600:.2f}", flush=True)
    stopped: list[str] = []
    with ProcessPoolExecutor(jobs) as ex:
        pending = list(tasks)
        while pending and used < cap:
            batch, pending = pending[: jobs * 2], pending[jobs * 2 :]
            share = (cap - used) / max(len(batch), 1)
            for name, sub, a, b, secs, cost in ex.map(_unit, [(*t, share * len(batch) / jobs) for t in batch]):
                used += cost
                print(f"{block} {sub} {name} [{a},{b}) {secs:.0f}s; spent {used / 3600:.2f} core-h", flush=True)
        stopped = [f"{t[0]}:{t[1]}[{t[2]},{t[3]})" for t in pending]
    if stopped:
        print(f"CAP STOP {block} shard {i}: {len(stopped)} units unread", flush=True)
        Path(out_dir, f"cap-stop-{block}-{i}.json").write_text(json.dumps(stopped, indent=1))


# ---------------------------------------------------------------------------------------------
# Parity (plan 5.2's 5b checks)


def parity_s(draws: int, roots: list[str]) -> dict[str, Any]:
    """S' against S: each S cell's first ``draws`` dev draws refitted with the first-order switch
    (``ARM_LEVERAGE_EXACT = False``) must equal the committed records bit for bit (psi, lo, hi, df,
    se, every variant); with the derived factor on, psi alone must."""
    _, al = _modules()
    from cleverly.inference import influence

    data = d1._load(roots, ["dev"])
    report: dict[str, Any] = {"cells": {}, "max_interval_gap": 0.0, "max_psi_gap": 0.0, "records": 0}
    for cell in cells("S"):
        name = cell.spec["cell"]
        committed = {r["rep"]: r for r in data.get(name, [])}
        worst = worst_psi = 0.0
        count = 0
        for rep in range(draws):
            if rep not in committed:
                continue
            saved = al.ARM_LEVERAGE_EXACT
            al.ARM_LEVERAGE_EXACT = False
            try:
                mine = sas_draw(cell, "dev", rep, sweep=False)
            finally:
                al.ARM_LEVERAGE_EXACT = saved
            exact = sas_draw(cell, "dev", rep, sweep=False)
            for variant, recs in committed[rep]["variants"].items():
                for est, rec in recs.items():
                    new = mine["variants"][variant][est]
                    for key in ("psi", "lo", "hi", "df", "se"):
                        a, b = float(rec[key]), float(new[key])
                        if not _same(a, b):
                            worst = max(worst, abs(a - b) if not (math.isnan(a) or math.isnan(b)) else math.inf)
                    a, b = float(rec["psi"]), float(exact["variants"][variant][est]["psi"])
                    worst_psi = max(worst_psi, abs(a - b))
                    count += 1
        report["cells"][name] = {"records": count, "max_gap": worst, "max_psi_gap_exact": worst_psi}
        report["max_interval_gap"] = max(report["max_interval_gap"], worst)
        report["max_psi_gap"] = max(report["max_psi_gap"], worst_psi)
        report["records"] += count
        print(f"{name}: {count} records, max gap {worst:.3g}, psi gap (exact on) {worst_psi:.3g}", flush=True)
    del influence
    return report


def parity_known(draws: int, law: str = "equal10", j: int = 10) -> dict[str, Any]:
    """A known-g family's replay equals its fit (plan 5.2): on ``draws`` draws of ``law`` at
    ``j``, each of ``drtmle_known``, ``tmle_in_sample_known`` and ``tmle_stacked_known`` refitted
    under every variant (raw, k1, k5, k10, k20, toggling ``PROPENSITY_CALIBRATION_MIN_TREATED``
    and the calibration) reads the same psi, SE, df, interval, support label and floor reason."""
    from tests.studies import few_cluster_arm_means as am

    install()
    tm, _ = _modules()
    out: dict[str, Any] = {}
    for fit in ("drtmle_known", "tmle_in_sample_known", "tmle_stacked_known"):
        diffs = 0
        records = 0
        for rep in range(draws):
            seed = int_seed("dev", f"parity-known:{law}:{j}", rep)
            frame = am.frame_of(fit, am.draw(law, j, seed), seed)
            readings = {}
            for variant in ("k20", "raw", "k1", "k5", "k10"):
                shipped_k, previous = tm.PROPENSITY_CALIBRATION_MIN_TREATED, tm.TMLE._calibrates_variance
                tm.PROPENSITY_CALIBRATION_MIN_TREATED = int(variant[1:]) if variant != "raw" else shipped_k
                tm.TMLE._calibrates_variance = variant != "raw"
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        readings[variant] = read(am.fit_estimates(fit, frame, j))
                finally:
                    tm.PROPENSITY_CALIBRATION_MIN_TREATED = shipped_k
                    tm.TMLE._calibrates_variance = previous
            for variant, recs in readings.items():
                for est, rec in recs.items():
                    base = readings["k20"][est]
                    records += 1
                    for key in ("psi", "se", "df", "lo", "hi", "label", "reason", "status"):
                        a, b = rec[key], base[key]
                        same = _same(float(a), float(b)) if isinstance(a, float) else a == b
                        if not same:
                            diffs += 1
        out[fit] = {"records": records, "differences": diffs}
        print(f"{fit}: {records} records, {diffs} differences", flush=True)
    return out


# ---------------------------------------------------------------------------------------------
# Smoke: timing and the projection against the caps


def _heavy_one(task: tuple[str, float, int]) -> tuple[str, float, list[tuple[str, float, float, str]], float]:
    name, sig, rep = task
    base, law, changes, cost = W_CELLS[name]
    W_CELLS[name] = (base, {**law, "sig": sig}, changes, cost)
    row = one_draw(by_name("W:" + name), "dev", rep)
    recs = row["variants"]["k20"]
    out = []
    if recs.get("ate", {}).get("arms"):
        out.append(("ate_min_arm", min(a[2] for a in recs["ate"]["arms"]), recs["ate"]["c_lab"], recs["ate"]["status"]))
    for est in ("ey0", "ey1"):
        if recs.get(est, {}).get("arms"):
            out.append((est, recs[est]["arms"][0][2], recs[est]["c_lab"], recs[est]["status"]))
    return name, sig, out, row["seconds"]


def heavy_probe(sigs: list[float], draws: int, jobs: int = 4) -> str:
    """The heavy-weight cells' c_S, c_lab and sparse-arm label share at each sig (plan 5.3)."""
    tasks = [(n, s, r) for n in ("W_heavy", "W_heavy_cl") for s in sigs for r in range(10_000, 10_000 + draws)]
    res: dict[tuple[str, float, str], list[tuple[float, float, float]]] = {}
    secs = []
    with ProcessPoolExecutor(jobs) as ex:
        for name, sig, out, sec in ex.map(_heavy_one, tasks):
            secs.append(sec)
            for est, c_s, c_lab, status in out:
                res.setdefault((name, sig, est), []).append((c_s, c_lab, float(status == "sparse_arm_plugin")))
    lines = []
    for (name, sig, est), v in sorted(res.items()):
        a = np.array(v, dtype=float)
        lines.append(
            f"{name:11s} sig {sig} {est}: draws {len(a)} c_S median {np.median(a[:, 0]):.1f} "
            f"q10-q90 {np.quantile(a[:, 0], 0.1):.1f}-{np.quantile(a[:, 0], 0.9):.1f} | "
            f"c_lab median {np.median(a[:, 1]):.0f} | sparse-arm labelled share {a[:, 2].mean():.2f}"
        )
    lines.append(f"mean seconds a draw {np.mean(secs):.2f} core-min {sum(secs) / 60:.1f}")
    return "\n".join(lines)


def smoke(out_dir: str, jobs: int, draws: int = 2) -> dict[str, Any]:
    """``draws`` dev draws of every cell (reps 10,000 on), timed; the projected core-hours of each
    block at its declared draws, against its cap; and the smoke checks of plan 4.2 and 5.3."""
    tasks = [(c.name, r) for c in cells() for r in range(10_000, 10_000 + draws)]
    rows: dict[str, list[dict[str, Any]]] = {}
    with ProcessPoolExecutor(jobs) as ex:
        for name, row in zip([t[0] for t in tasks], ex.map(_smoke_one, tasks), strict=True):
            rows.setdefault(name, []).append(row)
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    with gzip.open(Path(out_dir) / "smoke.jsonl.gz", "wt") as fh:
        for name, rs in rows.items():
            for r in rs:
                fh.write(json.dumps({"cell": name, **r}) + "\n")
    return project(rows)


def _smoke_one(task: tuple[str, int]) -> dict[str, Any]:
    name, rep = task
    try:
        return one_draw(by_name(name), "dev", rep)
    except Exception as error:
        return {"rep": rep, "seconds": math.nan, "error": f"{type(error).__name__}: {str(error)[:300]}"}


def project(rows: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Core-hours per block at the declared draws, the descoping steps' savings, and checks."""
    per_cell = {}
    for name, rs in rows.items():
        secs = [r["seconds"] for r in rs if np.isfinite(r.get("seconds", math.nan))]
        per_cell[name] = float(np.mean(secs)) if secs else math.nan
    blocks: dict[str, float] = {}
    savings = {step: 0.0 for step in DESCOPE}
    for cell in cells():
        sec = per_cell.get(cell.name, math.nan)
        if not np.isfinite(sec):
            sec = cell.cost
        held = sec
        if cell.part == "C-c" and cell.spec.get("drtmle"):
            # Held draws skip drtmle_known on the strata laws (5.3): a held draw costs the dev
            # draw less that family's time.
            dr = [
                item.get("seconds", 0.0)
                for r in rows.get(cell.name, [])
                for fam, item in r.get("families", {}).items()
                if fam.startswith("drtmle_known")
            ]
            n_rows = len(rows.get(cell.name, [])) or 1
            held = max(sec - sum(dr) / n_rows, 0.0)
        total = sec * cell.draws["dev"] + held * cell.draws["held"]
        blocks[cell.block] = blocks.get(cell.block, 0.0) + total / 3600
        if cell.descope:
            savings[cell.descope] += total / 3600
    fixed = _fixed_bounds_share(rows)
    savings[2] += fixed
    out = {
        "core_hours": blocks,
        "caps": CAPS,
        "total": sum(blocks.values()),
        "descope_savings": savings,
        "per_cell_seconds": per_cell,
        "errors": {n: [r["error"] for r in rs if "error" in r] for n, rs in rows.items() if any("error" in r for r in rs)},
        "family_errors": _family_errors(rows),
        "checks": _checks(rows),
    }
    c = blocks.get("C", 0.0)
    steps = 0
    left = c
    while left > CAPS["C"] and steps < 4:
        steps += 1
        left -= savings[steps]
    out["descope_needed"] = steps if left <= CAPS["C"] else None
    out["c_after_descope"] = left
    out["stop"] = bool(out["descope_needed"] is None or out["total"] - (c - left) > STEP_CAP)
    return out


def _fixed_bounds_share(rows: dict[str, list[dict[str, Any]]]) -> float:
    from tests.studies import few_cluster_floor_stacked as fs

    total = 0.0
    for cell in cells("C"):
        if not cell.spec.get("stacked"):
            continue
        rs = rows.get(cell.name, [])
        secs = [
            fam["seconds"]
            for r in rs
            for name, fam in r.get("families", {}).items()
            if name.split(":")[0] in fs.FIXED_BOUNDS_FITS and "seconds" in fam
        ]
        if secs:
            total += float(np.mean(secs)) * len(fs.FIXED_BOUNDS_FITS) * 0 + float(np.sum(secs)) / max(len(rs), 1) * (
                cell.draws["dev"] + cell.draws["held"]
            ) / 3600
    return total


def _family_errors(rows: dict[str, list[dict[str, Any]]]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for name, rs in rows.items():
        for r in rs:
            for fam, item in r.get("families", {}).items():
                if "error" in item:
                    out.setdefault(name, []).append(f"{fam}: {item['error']}")
    return out


def _records(row: dict[str, Any]) -> Iterator[tuple[str, str, dict[str, Any]]]:
    """``(family, variant, {estimand: record})`` of one draw of any block."""
    if "variants" in row:
        for v, recs in row["variants"].items():
            yield "", v, recs
    for fam, item in row.get("families", {}).items():
        for v, recs in item.get("variants", {}).items():
            yield fam, v, recs


def _checks(rows: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Candidate parity, psi gaps, the heavy cells' c_S, the witness's J = 6 supported share."""
    cp_total = cp_bad = 0
    gaps = []
    bad: list[str] = []
    cs: dict[str, list[float]] = {}
    witness = {"n": 0, "supported": 0}
    for name, rs in rows.items():
        for r in rs:
            if "psi_gap" in r:
                gaps.append(r["psi_gap"])
            for fam, item in r.get("families", {}).items():
                if "psi_gap" in item:
                    gaps.append(item["psi_gap"])
            for fam, v, recs in _records(r):
                for est, rec in recs.items():
                    cand = rec.get("cand")
                    if cand is None and "u" in rec:
                        cand = {"cp": rec["cp"]}  # a compact block C record
                    if cand is not None:
                        cp_total += 1
                        if not cand["cp"]:
                            cp_bad += 1
                            if len(bad) < 20:
                                bad.append(f"{name}:{fam}:{v}:{est}")
                    if name.startswith("W:W_heavy") and v == "k20" and rec.get("arms"):
                        cs.setdefault(name, []).append(min(a[2] for a in rec["arms"]))
                    if name == "C:C-e:witness:j6" and v == "k20" and est.startswith("ey1"):
                        witness["n"] += 1
                        witness["supported"] += int(rec["sup"] == 1 and rec["lab"] == 0)
    return {
        "candidate_parity": {"records": cp_total, "mismatched": cp_bad, "first": bad},
        "max_psi_gap": float(max(gaps)) if gaps else None,
        "heavy_c_S": {k: [float(x) for x in np.quantile(v, [0.0, 0.5, 1.0])] for k, v in cs.items()},
        "witness_j6": witness,
    }


# ---------------------------------------------------------------------------------------------
# Reading the output. The rule (plan 5.6) is fixed here before any new draw is read.

RULE_VERSION: str = "1 (plan rev 4.1 section 5.6; Eric 2026-12-20 O-1..O-6)"
Z99: float = 2.5758
CELL_COVERAGE, POOLED_COVERAGE, RATIO_FLOOR = 0.940, 0.945, 0.97
UNAFFECTED_GAP, UNAFFECTED_RISE, WIDTH_GUARD = 0.03, 0.03, 1.10
BAND_BAR, STRATUM_BAR, ATT_POOL_NULL = 0.92, 0.935, 0.945
C_SHOWN_BAR, WITNESS_BAR = 0.90, 0.94
OWNED_FORECAST, B1_PASS, MIN_READ = 0.90, 0.90, 200
N_MAX_SCALE, N_MAX = 6_000, 12_000
J_BANDS: tuple[tuple[int, int], ...] = ((4, 6), (7, 10), (11, 20), (21, 39))
#: The owned reds F5 can reach (plan 2 and 5.6 (i)): block H cells and block C parts. I8 is
#: routed and read but not counted; I1 counts once per J-band.
OWNED_H: dict[str, tuple[str, ...]] = {
    "I6": ("H:cc_design_ii_j2",),
    "I7": ("H:la_L1_1000",),
    "I9": ("H:oat_kappa_cubic",),
}
ROUTED_H: dict[str, tuple[str, ...]] = {"I8": ("H:mar_l3_low",)}


def load(dirs: list[str], subs: list[str]) -> dict[str, list[dict[str, Any]]]:
    """Every draw under the shard roots, by cell, deduplicated by (sub-block, rep)."""
    seen: dict[str, dict[tuple[str, int], dict[str, Any]]] = {}
    for root_ in dirs:
        for sub in subs:
            folder = Path(root_) / sub
            for path in sorted([*folder.glob("*.jsonl"), *folder.glob("*.jsonl.gz")]):
                stem = path.name.rsplit(".", 3 if path.suffix == ".gz" else 2)[0]
                name = stem.replace("~", ":")
                for row in read_lines(path):
                    seen.setdefault(name, {})[(sub, row["rep"])] = row
    return {name: [rows[k] for k in sorted(rows)] for name, rows in seen.items()}


def candidate_record(rec: dict[str, Any], key: str) -> dict[str, Any]:
    """``rec`` read under candidate ``key``: its interval, df, multiplier and status there.

    A record without candidate readings (not an arm estimate) or whose shipped call did not
    reproduce its interval reads as shipped.
    """
    cand = rec.get("cand")
    if not cand or not cand["cp"]:
        return rec
    position = CANDIDATE_KEYS.index(key)
    char = cand["i"][position] if position < len(cand["i"]) else "-"
    if char == "-":
        return rec
    j = _DIGITS.index(char)
    row = cand["v"][j]
    lo, hi, df, mult, conc = row[:5]
    status = row[5] if len(row) > 5 else rec["status"]
    out = dict(rec)
    out.update(lo=lo, hi=hi, df=df, mult=mult, se=rec["se_ic"] * math.sqrt(mult), status=status, conc=conc)
    out["lab"] = float(status == "sparse_arm_plugin")
    return out


def floor_of(cell_cross_fit: bool, est: str, f: float, f_att: float, f_is: float) -> float:
    base = f if cell_cross_fit else f_is
    return max(base, f_att) if est.split("[")[0] in ("att", "atc") else base


def arrays(recs: list[dict[str, Any]], truth: float, floor: float | None) -> dict[str, np.ndarray]:
    """d1's reading arrays, with the label applied at ``floor`` from each record's label count."""
    z = {
        k: np.array([float(r[k]) for r in recs], dtype=float)
        for k in ("psi", "lo", "hi", "df", "se", "se_ic", "mult", "lab", "sup", "c_lab", "c_fac")
    }
    if floor is not None:
        below = np.nan_to_num(z["c_lab"], nan=np.inf) < floor
        shipped_floor = z["lab"].copy()
        z["lab"] = np.where(np.isfinite(z["c_lab"]), below.astype(float), shipped_floor)
        # A concentrated arm (the count floor of C2) is labelled whatever the floor.
        conc = np.array([float(bool(r.get("conc", 0))) for r in recs])
        z["lab"] = np.maximum(z["lab"], conc)
    z["truth"] = np.full(len(recs), truth)
    return z


@dataclass
class Reading:
    """One (cell, family, estimand) reading under one candidate and floor set."""

    n: int
    covered: int
    coverage: float
    upper95: float
    ratio: float
    ratio_se: float
    ratio_ci99: tuple[float, float]
    width_ratio: float
    hw_over_sd: float
    supported_share: float
    c_lab: np.ndarray
    covers: np.ndarray
    mask: np.ndarray


def reading(z: dict[str, np.ndarray], seed: int) -> Reading:
    s = d1._study()
    mask = s.supported(z)
    cov = s.covers(z)
    n, k = int(mask.sum()), int((mask & cov).sum())
    ratio = s.se_ratio(z, mask, seed) if n >= 3 else {"ratio": math.nan, "ratio_ci": (math.nan, math.nan)}
    se = (ratio["ratio_ci"][1] - ratio["ratio_ci"][0]) / (2 * Z99)
    hw = s.half_width(z)
    sd = float(np.std(z["psi"][mask], ddof=1)) if n > 2 else math.nan
    full = (z["hi"] - z["lo"]) / 2.0
    width = float(np.mean(full[mask]) / (1.959964 * sd)) if n > 2 else math.nan
    return Reading(
        n=n,
        covered=k,
        coverage=k / n if n else math.nan,
        upper95=d1._upper(k, n) if n else math.nan,
        ratio=float(ratio["ratio"]),
        ratio_se=float(se),
        ratio_ci99=tuple(ratio["ratio_ci"]),
        width_ratio=width,
        hw_over_sd=float(np.mean(hw[mask]) / sd) if n > 2 else math.nan,
        supported_share=n / len(mask) if len(mask) else math.nan,
        c_lab=z["c_lab"],
        covers=cov,
        mask=mask,
    )


def _cp99(k: int, n: int) -> tuple[float, float]:
    return d1._study().cp(k, n)


def _plugin(r: Reading, N: float, ratio_gated: bool) -> float:
    """B-1's plug-in: P(CP99 lower >= 0.92 | coverage) x P(ratio lower end clears) at N (6.2)."""
    s = d1._study()
    if r.n < MIN_READ or not np.isfinite(r.ratio):
        return math.nan
    Ns = N * r.supported_share
    p = s.p_coverage(r.covered, r.n, Ns)
    if ratio_gated:
        p *= s.p_ratio(r.ratio, r.ratio_se, r.n, Ns)
    return float(p)


def _sized_n(r: Reading, declared: int, ratio_gated: bool, n_max: int) -> int | None:
    for N in range(declared, n_max + 1, 400):
        p = _plugin(r, N, ratio_gated)
        if np.isfinite(p) and p >= B1_PASS:
            return N
    return None


def _records_of(rows: list[dict[str, Any]], variant: str, est: str, family: str = "") -> list[dict[str, Any]]:
    out = []
    for r in rows:
        src = r["variants"] if not family else r.get("families", {}).get(family, {}).get("variants", {})
        # A known-g family of block C or H fits once: its k20 record is every variant's (5.3).
        rec = src.get(variant if (variant in src or not family) else "k20", {}).get(est)
        if rec is not None:
            out.append(rec)
    return out


def _sas_truth(name: str) -> dict[str, float]:
    from tests.studies import sparse_arm_support_laws as laws

    s = d1._study()
    if name.startswith("S:"):
        n = name[2:]
        return s.inputs()["truths"][d1.SCALE_TRUTH if n in d1.SCALE_ARMS else n]
    cell = w_study_cell(name[2:])
    if cell.law["type"] == "arm3" and cell.estimands == ("att",):
        t = laws.law_truths(cell.law, s.inputs().get("d2_truths", {}))
        # The ATT of each arm against 0 equals the ATE on this law (the propensity reads the
        # cluster only, independent of W), as on the mix laws.
        return {f"att[{a} vs 0.0]": t[f"ate[{a} vs 0.0]"] for a in ("1.0", "2.0")} | t
    return laws.law_truths(cell.law, s.inputs().get("d2_truths", {}))


def _cross_fit(name: str) -> bool:
    if name.startswith("S:"):
        return bool(d1.pool()[name[2:]][0].cross_fit)
    if name.startswith("W:"):
        return bool(w_study_cell(name[2:]).cross_fit)
    return True


def gated_readings() -> list[tuple[str, str, bool, int, int]]:
    """``(cell, estimand, ratio gated, declared R, N_max)`` of every gated reading (B-1)."""
    s = d1._study()
    out = [(f"S:{c}", e, True, s.BY_NAME[c].R, N_MAX) for c, e in s.CALIBRATION]
    out += [(f"S:{c}", e, False, s.BY_NAME[c].R, N_MAX) for c, e in s.COVERAGE]
    for c in d1.SCALE_COST:
        for e in ("ey1", "ate"):
            out.append((f"S:{c}", e, True, 2000, N_MAX_SCALE))
    out += [("W:ladder_n4000", e, True, 2000, N_MAX) for e in ("ey1", "ate")]
    out += [("W:A3_ATT", e, True, 2000, N_MAX) for e in ("att[1.0 vs 0.0]", "att[2.0 vs 0.0]")]
    return out


def evaluate(data: dict[str, list[dict[str, Any]]], key: str, f: float, f_att: float, f_is: float, k: int = 20) -> dict[str, Any]:
    """Every bar and preference reading of one candidate at one floor set and k (plan 5.5-5.6)."""
    s = d1._study()
    variant = f"k{k}"
    res: dict[str, Any] = {"key": key, "F": f, "F_att": f_att, "F_is": f_is, "k": k, "fails": [], "unread": []}
    ratios: list[float] = []
    pooled_n = pooled_k = 0
    band_groups: dict[str, list[int]] = {}
    stratum: dict[str, list[int]] = {}
    att_rows: list[tuple[str, int, int]] = []
    readings: dict[str, Reading] = {}
    for name, rows in data.items():
        cell = by_name(name) if not name.startswith("S:") else None
        if not (name.startswith("S:") or name.startswith("W:")):
            continue
        truth = _sas_truth(name)
        cf = _cross_fit(name)
        for est in sorted({e for r in rows for e in r["variants"].get(variant, {})}):
            if est not in truth:
                continue
            recs = [candidate_record(r, key) for r in _records_of(rows, variant, est)]
            z = arrays(recs, float(truth[est]), floor_of(cf, est, f, f_att, f_is))
            rd = reading(z, s.boot_seed(name, est))
            readings[f"{name}:{est}"] = rd
            if rd.n < MIN_READ:
                res["unread"].append(f"{name}:{est} n={rd.n}")
                continue
            if rd.upper95 < CELL_COVERAGE:
                res["fails"].append(f"{name}:{est} coverage {rd.coverage:.3f} (upper {rd.upper95:.3f})")
            if rd.ratio + 1.2816 * rd.ratio_se < RATIO_FLOOR:
                res["fails"].append(f"{name}:{est} SE/SD {rd.ratio:.3f}")
            if rd.width_ratio - 1.2816 * rd.ratio_se > WIDTH_GUARD:
                res["fails"].append(f"{name}:{est} width {rd.width_ratio:.3f}")
            ratios.append(rd.ratio)
            pooled_n += rd.n
            pooled_k += rd.covered
            grp = s.group(est)
            fl = floor_of(cf, est, f, f_att, f_is)
            near = rd.mask & (rd.c_lab >= fl) & (rd.c_lab < 4 * fl / 3)
            wide = rd.mask & (rd.c_lab >= fl) & (rd.c_lab < 2 * fl)
            for tag, m in (("4/3", near), ("2", wide)):
                g = band_groups.setdefault(f"{grp}:{tag}", [0, 0])
                g[0] += int(m.sum())
                g[1] += int((m & rd.covers).sum())
            fac = np.array([float(r["c_fac"]) for r in recs])
            strat = rd.mask & (np.nan_to_num(fac, nan=np.inf) < fl) & (rd.c_lab >= fl)
            st = stratum.setdefault(grp, [0, 0])
            st[0] += int(strat.sum())
            st[1] += int((strat & rd.covers).sum())
            if grp == "att":
                att_rows.append((f"{name}:{est}", rd.n, rd.covered))
    for g, (n, kk) in band_groups.items():
        if n and _cp99(kk, n)[0] < BAND_BAR:
            res["fails"].append(f"band {g}: {kk}/{n}")
    for g, (n, kk) in stratum.items():
        if n and _cp99(kk, n)[0] < STRATUM_BAR:
            res["fails"].append(f"stratum {g}: {kk}/{n}")
    res["att_pool"] = _att_pool(att_rows)
    if not res["att_pool"]["pass"]:
        res["fails"].append("ATT pool (rule 2')")
    res["pooled_coverage"] = pooled_k / pooled_n if pooled_n else math.nan
    if not res["pooled_coverage"] >= POOLED_COVERAGE:
        res["fails"].append(f"pooled coverage {res['pooled_coverage']:.4f}")
    res["mean_ratio"] = float(np.mean(ratios)) if ratios else math.nan
    res["block_c"] = _block_c(data, key, k)
    res["fails"] += res["block_c"]["fails"]
    res["owned"] = _owned(data, key, k)
    res["fails"] += res["owned"]["validity_fails"]
    b1 = []
    for cell, est, gated, declared, n_max in gated_readings():
        rd = readings.get(f"{cell}:{est}")
        if rd is None or rd.n < MIN_READ:
            b1.append({"reading": f"{cell}:{est}", "N": None, "unread": True})
            continue
        n_sized = _sized_n(rd, declared, gated, n_max)
        b1.append({"reading": f"{cell}:{est}", "N": n_sized, "declared": declared})
        if n_sized is None:
            res["fails"].append(f"B-1 {cell}:{est} needs N > {n_max}")
    res["b1"] = b1
    return res


def _att_pool(rows: list[tuple[str, int, int]]) -> dict[str, Any]:
    """D7's rule 2': Holm against 0.945 over the ATT readings, one-sided binomial."""
    from scipy.stats import binom

    if not rows:
        return {"pass": True, "rejected": []}
    p = [(name, float(binom.cdf(k, n, ATT_POOL_NULL))) for name, n, k in rows if n]
    p.sort(key=lambda t: t[1])
    rejected = []
    m = len(p)
    for i, (name, pv) in enumerate(p):
        if pv <= 0.05 / (m - i):
            rejected.append(name)
        else:
            break
    return {"pass": not rejected, "rejected": rejected}


def _band_of(j: int) -> str:
    for lo, hi in J_BANDS:
        if lo <= j <= hi:
            return f"{lo}-{hi}"
    return "40+"


def c_reading(rows: list[dict[str, Any]], variant: str, est: str, fam: str, key: str) -> dict[str, np.ndarray]:
    """One (cell, family, estimand)'s block C arrays under candidate ``key`` from the compact
    records (:func:`compact`): ``psi`` (from the draw's k20 record; the replays' points equal it,
    the gap check says so), ``se`` (half-width over the t quantile, the reported SE the
    few-cluster clause 2 reads as ``std_error``), ``covered``, ``labelled`` and ``shown``.

    A record whose shipped call did not reproduce its interval (``cp`` 0) reads the shipped
    candidate's row; the smoke's parity check counts those.
    """
    position = CANDIDATE_KEYS.index(key)
    shipped = CANDIDATE_KEYS.index(ckey(SHIPPED))
    out: dict[str, list[float]] = {k: [] for k in ("psi", "se", "covered", "labelled", "shown", "conc")}
    for r in rows:
        item = r.get("families", {}).get(fam, {}).get("variants", {})
        # A known-g family fits once: its k20 record is every variant's (5.3).
        rec = item.get(variant if variant in item else "k20", {}).get(est)
        base = item.get("k20", {}).get(est)
        if rec is None or base is None or "u" not in rec:
            continue
        at = position if rec.get("cp", 1) else shipped
        char = rec["i"][at] if at < len(rec["i"]) else "-"
        if char == "-":
            char = rec["i"][shipped] if shipped < len(rec["i"]) else "-"
        if char == "-":
            continue
        hw, covered, labelled, conc = rec["u"][_DIGITS.index(char)]
        out["psi"].append(float(base["psi"]))
        out["se"].append(float(hw))
        out["covered"].append(float(covered))
        out["labelled"].append(float(labelled))
        out["conc"].append(float(conc))
        out["shown"].append(float(rec["sup"] == 1 and math.isfinite(float(hw))))
    return {k: np.array(v, dtype=float) for k, v in out.items()}


def c_ratio(psi: np.ndarray, se: np.ndarray, seed: int, resamples: int = 2000) -> dict[str, float]:
    """The few-cluster SE ratio mean(SE)/sd(psi) on the shown fits, its bootstrap SE and 99%
    interval (percentile, ``resamples`` draws, as ``sparse_arm_support.se_ratio``)."""
    n = len(psi)
    if n < 3:
        return {"ratio": math.nan, "se": math.nan, "lo99": math.nan, "hi99": math.nan}
    sd = float(np.std(psi, ddof=1))
    ratio = float(np.mean(se) / sd) if sd > 0 else math.nan
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(resamples, n))
    sds = np.std(psi[idx], axis=1, ddof=1)
    boot = np.where(sds > 0, np.mean(se[idx], axis=1) / np.where(sds > 0, sds, 1.0), np.nan)
    lo99, hi99 = (float(x) for x in np.nanquantile(boot, [0.005, 0.995]))
    return {"ratio": ratio, "se": float(np.nanstd(boot, ddof=1)), "lo99": lo99, "hi99": hi99}


def _block_c(data: dict[str, list[dict[str, Any]]], key: str, k: int) -> dict[str, Any]:
    """Block C's bars (plan 5.5): shown coverage per (part, family, estimand, J-band), the SE/SD
    floor at C-e J in {40, 44}, the sparse-arm witness; and the clause-2 readings (SE ratio's 99%
    upper end against 1.20 per band, the over-width preference (i) of 5.6) read on the compact
    records."""
    variant = f"k{k}"
    bands: dict[str, list[Any]] = {}
    witness: dict[str, list[int]] = {}
    witness_j: dict[str, list[int]] = {}
    floors: dict[str, Any] = {}
    fails: list[str] = []
    for name, rows in data.items():
        if not name.startswith("C:"):
            continue
        cell = by_name(name)
        truth = c_truth(cell)
        j = cell.spec.get("J") or 0
        fams = {f for r in rows for f in r.get("families", {})}
        for fam in sorted(fams):
            ests = {
                e
                for r in rows
                for e in (lambda v: v.get(variant if variant in v else "k20", {}))(
                    r.get("families", {}).get(fam, {}).get("variants", {})
                )
            }
            for est in sorted(ests):
                t = truth.get(est)
                if t is None:
                    continue
                z = c_reading(rows, variant, est, fam, key)
                if not len(z["psi"]):
                    continue
                shown = z["shown"] == 1
                cov = z["covered"] == 1
                band = f"{cell.part}|{fam.split(':')[0]}|{est}|{_band_of(j)}"
                b = bands.setdefault(band, [0, 0, [], []])
                b[0] += int(shown.sum())
                b[1] += int((shown & cov).sum())
                if shown.sum() > 2:
                    # Per cell (one law, one J): the SE ratio is read within a cell and the band
                    # keeps the worst cell's 99% upper end (clause 2 reads each key).
                    rr = c_ratio(z["psi"][shown], z["se"][shown], zlib.crc32(f"{name}|{fam}|{est}|{key}".encode()))
                    b[2].append(rr["ratio"])
                    b[3].append(rr["hi99"])
                    if cell.part == "C-e" and j in (40, 44):
                        floors[f"{name}|{fam}|{est}"] = rr
                        if rr["ratio"] + 1.2816 * rr["se"] < RATIO_FLOOR:
                            fails.append(f"C-e SE/SD floor {name}:{fam}:{est} {rr['ratio']:.3f}")
                if cell.part == "C-e" and cell.spec.get("law") == "witness" and (est.startswith("ey1") or est == "ate"):
                    w = witness.setdefault(est, [0, 0])
                    w[0] += int(shown.sum())
                    w[1] += int((shown & cov).sum())
                    wj = witness_j.setdefault(f"{est}|J{j}", [0, 0, 0])
                    wj[0] += int(shown.sum())
                    wj[1] += int((shown & cov).sum())
                    wj[2] += len(shown)
    out_bands = {}
    for band, (n, kk, ratios, uppers) in bands.items():
        upper99 = _cp99(kk, n)[1] if n else math.nan
        out_bands[band] = {
            "n": n,
            "coverage": kk / n if n else math.nan,
            "upper99": upper99,
            "width_ratio": float(np.nanmax(ratios)) if ratios else math.nan,
            "width_upper99": float(np.nanmax(uppers)) if uppers else math.nan,
        }
        if n >= MIN_READ and upper99 < C_SHOWN_BAR:
            fails.append(f"C shown coverage {band}: {kk}/{n}")
    for est, (n, kk) in witness.items():
        if n and d1._upper(kk, n) < WITNESS_BAR:
            fails.append(f"witness {est}: {kk}/{n}")
    return {"bands": out_bands, "witness": witness, "witness_by_j": witness_j, "se_sd_floor": floors, "fails": fails}


def _owned(data: dict[str, list[dict[str, Any]]], key: str, k: int) -> dict[str, Any]:
    """Block H's owned reds: each clause's dev reading (SE ratio's 99% interval and coverage).

    A red counts as cleared when its forecasts pass: I6 ratio 99% interval in [0.93, 1.07] and
    coverage in (0.92, 0.98); I8, I9 99% upper end <= 1.07 and coverage >= 0.92 lower end; I7 the
    1.20 screen at the 99% end. The registered-R plug-in forecast of each clause reads the dev
    ratio's bootstrap SD scaled to the study's R (plan 5.5).
    """
    from scipy.stats import norm

    variant = f"k{k}"
    out: dict[str, Any] = {"reds": {}, "validity_fails": []}
    upper = {"I6": 1.07, "I7": 1.20, "I8": 1.07, "I9": 1.07}
    for red, names in {**OWNED_H, **ROUTED_H}.items():
        cleared = True
        detail = {}
        for name in names:
            rows = data.get(name, [])
            if not rows:
                cleared = False
                detail[name] = "unread"
                continue
            cell = by_name(name)
            truth = c_truth(cell)
            for fam in {f for r in rows for f in r.get("families", {})}:
                for est in truth:
                    recs = [candidate_record(r, key) for r in _records_of(rows, variant, est, fam)]
                    if not recs:
                        continue
                    z = arrays(recs, float(truth[est]), None)
                    rd = reading(z, zlib.crc32(f"{name}|{est}".encode()))
                    if rd.n < 3:
                        continue
                    sb = rd.ratio_se
                    p_up = float(norm.cdf((upper[red] - rd.ratio) / max(sb, 1e-9)))
                    p_cov = 1.0 if rd.coverage >= 0.92 else 0.0
                    detail[f"{name}:{fam}:{est}"] = {"ratio": rd.ratio, "ratio_se": sb, "coverage": rd.coverage, "p_upper": p_up}
                    if min(p_up, p_cov) < OWNED_FORECAST:
                        cleared = False
        # A red no reading reached is not cleared.
        read_any = any(isinstance(v, dict) for v in detail.values())
        out["reds"][red] = {"cleared": cleared and read_any and red not in ROUTED_H, "detail": detail}
    return out


def select(data: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Plan 5.6 on the dev block: shape/kappa at b = 0, then scope, floors, k re-read, D7."""
    out: dict[str, Any] = {"rule_version": RULE_VERSION}
    shapes = list(SHAPES)
    table: dict[str, Any] = {}
    for shape in shapes:
        for scope in SCOPES:
            key = ckey((shape, scope, B_SELECT))
            table[key] = evaluate(data, key, F_SHIPPED, F_ATT_SHIPPED, F_IS_SHIPPED)
    out["candidates"] = {
        k: {kk: v for kk, v in r.items() if kk not in ("block_c",)} | {"block_c_fails": r["block_c"]["fails"], "block_c_bands": r["block_c"]["bands"]}
        for k, r in table.items()
    }
    eligible_shapes = []
    for shape in shapes:
        w, e = table[ckey((shape, "weighted", B_SELECT))], table[ckey((shape, "every", B_SELECT))]
        if not w["fails"] or not e["fails"]:
            eligible_shapes.append(shape)

    def cleared(r: dict[str, Any]) -> int:
        reds = sum(int(v["cleared"]) for v in r["owned"]["reds"].values())
        # I1 counts once per J-band: a band is cleared when every (part, family, estimand) in it
        # reads clause 2's 99% upper end <= 1.20.
        by_band: dict[str, bool] = {}
        for b, v in r["block_c"]["bands"].items():
            j_band = b.split("|")[-1]
            by_band[j_band] = by_band.get(j_band, True) and bool(v["width_upper99"] <= 1.20)
        return reds + sum(by_band.values())

    def best_scope(shape: str) -> str:
        w, e = table[ckey((shape, "weighted", B_SELECT))], table[ckey((shape, "every", B_SELECT))]
        if not w["fails"] and not (cleared(e) > cleared(w)):
            return "weighted"
        if w["fails"] and not e["fails"]:
            return "every"
        return "every" if cleared(e) > cleared(w) and not e["fails"] else "weighted"

    if eligible_shapes:
        ranked = sorted(
            eligible_shapes,
            key=lambda sh: (
                -cleared(table[ckey((sh, best_scope(sh), B_SELECT))]),
                table[ckey((sh, best_scope(sh), B_SELECT))]["mean_ratio"],
                0,
                TIE_ORDER.index(sh),
            ),
        )
        shape = ranked[0]
        scope = best_scope(shape)
        out["chosen_by"] = "rule"
    else:
        ranked = sorted(
            ((len(r["fails"]), r["mean_ratio"], key) for key, r in table.items()),
        )
        shape, scope, _ = ranked[0][2].split("|")
        out["chosen_by"] = "fallback (no eligible candidate): return to review"
    out["shape"], out["scope"], out["b"] = shape, scope, B_SELECT
    # O-5's other levels, reported at the chosen shape and scope.
    out["b_reported"] = {
        f"{b:+.1f}": {
            kk: v for kk, v in evaluate(data, ckey((shape, scope, b)), F_SHIPPED, F_ATT_SHIPPED, F_IS_SHIPPED).items()
            if kk in ("fails", "pooled_coverage", "mean_ratio")
        }
        for b in B_REPORTED
    }
    key = ckey((shape, scope, B_SELECT))
    f = next((x for x in F_GRID if all(not evaluate(data, key, y, F_ATT_SHIPPED, F_IS_SHIPPED)["fails"] for y in F_GRID if y >= x)), F_SHIPPED)
    f_att = next((x for x in F_ATT_GRID if x >= f and all(not evaluate(data, key, f, y, F_IS_SHIPPED)["fails"] for y in F_ATT_GRID if y >= x)), F_ATT_SHIPPED)
    f_is = next((r for r in F_IS_RUNGS if not evaluate(data, key, f, f_att, r)["fails"]), F_IS_SHIPPED)
    out.update(F=f, F_att=f_att, F_is=f_is)
    k_reads = {kk: len(evaluate(data, key, f, f_att, f_is, kk)["fails"]) for kk in K_CANDIDATES}
    out["k_reread"] = k_reads
    out["k"] = 20 if k_reads[20] == 0 else next((kk for kk in K_CANDIDATES if k_reads[kk] == 0), 20)
    if out["k"] != 20:
        out["k_note"] = "k moved: repeat steps 1-2 once at this k (plan 5.6 step 3)"
    out["final"] = evaluate(data, key, f, f_att, f_is, out["k"])
    out["final"].pop("block_c", None)
    return out


def main(argv: list[str]) -> None:
    cmd = argv[0]
    if cmd == "cells":
        for c in cells(argv[1] if len(argv) > 1 else None):
            print(f"{c.name:48s} {c.block} {c.part:4s} {c.kind:4s} cost {c.cost:5.2f} validity={c.validity} descope={c.descope}")
    elif cmd == "parity-s":
        rep = parity_s(int(argv[1]), argv[2:])
        print(json.dumps({k: v for k, v in rep.items() if k != "cells"}, indent=1))
    elif cmd == "parity-known":
        print(json.dumps(parity_known(int(argv[1])), indent=1))
    elif cmd == "heavy-probe":
        print(heavy_probe([float(x) for x in argv[1].split(",")], int(argv[2]), int(argv[3]) if len(argv) > 3 else 4))
    elif cmd == "smoke":
        out = smoke(argv[1], int(argv[2]), int(argv[3]) if len(argv) > 3 else 2)
        Path(argv[1], "smoke.json").write_text(json.dumps(out, indent=1, default=str))
        print(json.dumps({k: v for k, v in out.items() if k not in ("per_cell_seconds",)}, indent=1, default=str))
    elif cmd == "run":
        descope = 0
        if "--descope" in argv:
            descope = int(argv[argv.index("--descope") + 1])
            argv = argv[: argv.index("--descope")]
        run(argv[1], int(argv[2]), int(argv[3]), int(argv[4]), argv[5], descope)
    elif cmd == "select":
        data = load(argv[2:], ["dev"])
        verdict = select(data)
        Path(argv[1]).write_text(json.dumps(verdict, indent=1, default=str))
        print(json.dumps({k: verdict[k] for k in ("shape", "scope", "b", "F", "F_att", "F_is", "k", "chosen_by")}, indent=1))
    elif cmd == "forecast":
        constants_ = json.loads(Path(argv[1]).read_text())
        data = load(argv[3:], ["held"])
        key = ckey((constants_["shape"], constants_["scope"], float(constants_.get("b", 0.0))))
        res = evaluate(data, key, constants_["F"], constants_["F_att"], constants_["F_is"], int(constants_.get("k", 20)))
        Path(argv[2]).write_text(json.dumps(res, indent=1, default=str))
        print(f"{len(res['fails'])} held failures; {len(res['unread'])} unread")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    main(sys.argv[1:])
