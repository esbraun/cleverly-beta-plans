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
    PYTHONPATH=src:. python d2_select.py selftest
    PYTHONPATH=src:. python d2_select.py forecast <constants.json> <out.json> <shard root> ...
    PYTHONPATH=src:. python d2_select.py pilot <1|2> <shard> <shards> <jobs> <out_dir>
    PYTHONPATH=src:. python d2_select.py pilot-read <constants.json> <out.json> <held root> ... -- <fresh root> ...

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
import re
import sys
import time
import warnings
import zlib
from collections.abc import Callable, Iterator
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from functools import cache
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
#: Plan 5.6's last tie-break: K1, then T, then K0, then the smaller kappa; "none" is the K0 form
#: at kappa = 0, so it precedes K0 at 1.21 (review 1, m5).
TIE_ORDER: tuple[str, ...] = ("K1_1.21", "K1_2.42", "T_2.42", "none", "K0_1.21", "K0_2.42")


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
CAPS: dict[str, float] = {"S": 26.0, "W": 11.0, "C": 76.0, "H": 8.0}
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
    # Review 1, M6: the library ships the first-order factor until 5e; every candidate is the
    # derived factor (C2, the count floor, C3, the df cap), so the switch is set, never assumed.
    names = ("ARM_LEVERAGE_EXACT", "CLUSTER_ARM_SHAPE", "CLUSTER_ARM_ALLOWANCE", "ARM_DF_CAP_SCOPE", "ARM_LEVERAGE_ALLOWANCE")
    saved = {name: getattr(al, name) for name in names}
    for name, value in zip(names, (True, shape, kappa, c[1], c[2]), strict=True):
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
                # Whether C3's shares read every arm's residual part (review 1, m9).
                sr=int(lev.shares_read) if lev is not None else None,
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
                # The estimate's row count: s_R = sum gamma^2 R_a / (tv n^2) (plan 5.1; S6).
                n=int(e.n),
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
#: The clustered heavy cell's sig, on cluster-constant weights, from :data:`HEAVY_PROBE_CL`.
HEAVY_SIG_CL: float = 0.4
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

#: `d2_select.py heavy-probe <sigs> 24 4 W_heavy_cl` on 2026-12-20, library a1584786876 plus the
#: ``wclust`` law option, J = 40 clusters of M = 100, k = 12. Earlier layouts, 12-16 draws:
#: J = 100 of M = 20 read c_lab 9-28 at every sig (too few arm rows a cluster); J = 20 of M = 100
#: read c_S 4.5-11 at sig 0.3 (20 clusters, half of them in the sparse arm's low share).
HEAVY_PROBE_CL: str = """
W_heavy_cl  sig 0.4 ate_min_arm: draws 24 c_S median 11.7 q10-q90 7.0-15.0 | c_lab median 123 | sparse-arm labelled share 0.00
W_heavy_cl  sig 0.4 ey0: draws 24 c_S median 12.1 q10-q90 7.0-15.3 | c_lab median 123 | sparse-arm labelled share 0.00
W_heavy_cl  sig 0.4 ey1: draws 24 c_S median 21.2 q10-q90 16.6-23.3 | c_lab median 418 | sparse-arm labelled share 0.00
W_heavy_cl  sig 0.45 ate_min_arm: draws 24 c_S median 10.9 q10-q90 5.8-14.5 | c_lab median 115 | sparse-arm labelled share 0.00
W_heavy_cl  sig 0.45 ey1: draws 24 c_S median 19.3 q10-q90 14.2-21.4 | c_lab median 381 | sparse-arm labelled share 0.00
W_heavy_cl  sig 0.5 ate_min_arm: draws 24 c_S median 10.2 q10-q90 5.1-14.0 | c_lab median 108 | sparse-arm labelled share 0.00
W_heavy_cl  sig 0.5 ey1: draws 24 c_S median 17.6 q10-q90 12.2-20.1 | c_lab median 346 | sparse-arm labelled share 0.00
W_heavy_cl  sig 0.6 ate_min_arm: draws 24 c_S median 8.7 q10-q90 3.6-12.4 | c_lab median 92 | sparse-arm labelled share 0.00
W_heavy_cl  sig 0.6 ey1: draws 24 c_S median 14.5 q10-q90 9.0-17.5 | c_lab median 285 | sparse-arm labelled share 0.00
mean seconds a draw 0.49
"""
#: sig 0.4 is the largest probed sig whose smaller arm reads a median c_S in 8-15 with its 10th
#: percentile above 6 (review 1, S9): c_S 11.7 (q10 7.0) at c_lab 123, and the treated arm c_S 21
#: at c_lab 418. No fit is labelled, so the cell reads the corrected regime with c_lab >> c_S.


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
    # label count vs(w/g) equals c_S by construction, so 67-79% of the smaller arm's fits read
    # sparse_arm_plugin. W_heavy therefore reads the labelled regime (review 1): its interval is
    # the uncorrected one with the label, and it measures the label's coverage, not a multiplier.
    "W_heavy": (
        "C4",
        {"lo": 0.2, "sig": HEAVY_SIG, "fac": 1.0},
        {"estimands": ("ey0", "ey1", "ate")},
        2.3,
    ),
    # Review 1, W_heavy: the clustered cell draws its weights once per cluster (the law's
    # ``wclust``) on J = 40 clusters of M = 100 (n = 4,000; k = 12 high clusters, C4's 30%), so
    # the fit's cluster count c_S reads the clusters' weights (~12 for the smaller arm) while the
    # row count c_lab reads the arm's rows in them (~120; ~420 for the treated arm): the plan's
    # "c_S 8-15 at c_lab in the hundreds". With J = 100 of M = 20 an arm has 4-18 rows a cluster
    # and c_lab reads only 10-30. sig 0.4 from `heavy-probe` on this cell (HEAVY_PROBE_CL).
    "W_heavy_cl": (
        "C4",
        {"lo": 0.2, "sig": HEAVY_SIG_CL, "fac": 1.0, "wclust": True, "J": 40, "M": 100, "k": 12},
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
                HCell(f"C:C-d:{cell.name}", "C", "C-d", "fv", {"cell": cell.name, "J": cell.clusters}, 0.15, validity=False)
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
    its support flag ``sup``, its parity flag ``cp`` and, per candidate (``k``, an index string as ``i``), the distinct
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
        out[name] = {"sup": rec["sup"], "cp": int(cand["cp"]), "i": "".join(index).rstrip("-"), "u": rows}
        if not rec.get("full"):
            out[name]["psi"] = rec["psi"]  # the variant gap check reads it
        if "psi" in rec and rec.get("full"):
            # Lossless slimming (review 1): lo, hi, label, ref_df and the per-variant ``c`` are read
            # by nothing; ``select`` reads psi, sup, cp, i and u, the smoke's checks lab and sup,
            # and the rest identify the fit. max_w and shift are kept for 5.6's weight-ceiling quantiles (impl review 2, P1).
            keep = ("psi", "df", "se_ic", "c_fac", "c_lab", "status", "lab", "sr", "max_w", "shift")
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
    """One draw, fitted at the shipped candidate's constants with the derived factor on
    (``ARM_LEVERAGE_EXACT`` set explicitly, never the library default: review 1, M6), so the
    reported interval is the shipped candidate's and ``cp`` reads that parity."""
    install()
    with constants(SHIPPED):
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


def _unit(task: tuple[str, str, int, int, str, int, float]) -> tuple[str, str, int, int, float, float, bool]:
    """One unit; returns its name, block, range, wall seconds, core-seconds spent and whether it
    is complete (a unit that broke on its budget is not, and ``run`` lists it as cap-stopped)."""
    block, name, a, b, out_dir, descope, budget = task
    cell = by_name(name)
    path = unit_path(out_dir, block, name, a, b)
    path.parent.mkdir(parents=True, exist_ok=True)
    gz = path.with_suffix(path.suffix + ".gz")
    if gz.exists():
        return name, block, a, b, 0.0, 0.0, True  # a checkpointed unit is complete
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
    complete = {row["rep"] for row in rows} >= set(range(a, b))
    if complete:
        # A complete unit is checkpointed as gzip (the pushed form; about a sixth of the size),
        # written to a temporary name first so a kill never leaves a torn .gz that reads complete.
        tmp = gz.with_suffix(".tmp")
        with gzip.open(tmp, "wt") as fh:
            fh.writelines(json.dumps(row) + "\n" for row in sorted(rows, key=lambda r: r["rep"]))
        tmp.replace(gz)
        path.unlink()
    return name, block, a, b, time.time() - start, spent, complete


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
            # Each unit's budget is the remaining cap over the batch, so a batch never spends more
            # than what remains (review 1, m6).
            share = (cap - used) / max(len(batch), 1)
            for name, sub, a, b, secs, cost, complete in ex.map(_unit, [(*t, share) for t in batch]):
                used += cost
                print(f"{block} {sub} {name} [{a},{b}) {secs:.0f}s; spent {used / 3600:.2f} core-h", flush=True)
                if not complete:
                    stopped.append(f"{sub}:{name}[{a},{b}) partial")
        stopped += [f"{t[0]}:{t[1]}[{t[2]},{t[3]})" for t in pending]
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
            with constants(SHIPPED):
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
                    with warnings.catch_warnings(), constants(SHIPPED):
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


def heavy_probe(sigs: list[float], draws: int, jobs: int = 4, names: tuple[str, ...] = ("W_heavy", "W_heavy_cl")) -> str:
    """The heavy-weight cells' c_S, c_lab and sparse-arm label share at each sig (plan 5.3)."""
    tasks = [(n, s, r) for n in names for s in sigs for r in range(10_000, 10_000 + draws)]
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
    shares = {"records": 0, "unread": 0}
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
                    if rec.get("sr") is not None:
                        # C3's shares fall back to the largest-factor arm when a residual part
                        # is unread (review 1, m9).
                        shares["records"] += 1
                        shares["unread"] += int(not rec["sr"])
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
        "shares_read": shares,
    }


# ---------------------------------------------------------------------------------------------
# Reading the output. The rule (plan 5.6) is fixed here before any new draw is read.

RULE_VERSION: str = (
    "3 (plan rev 4.1 section 5.6; implementation review 1 B1, B2, M1-M3, S5-S8, m5-m10; Eric 2026-12-20 O-1..O-6; "
    "post-hoc departures D-1..D-6 of diagnosis-5c.md, Eric 2026-12-21 16:06Z 'Corrected rule on the same draws')"
)
#: Rule v3's six post-hoc departures from rule v2 (``diagnosis-5c.md`` section 4, review 1 B-2).
#: Each was made after the step 5c read and is a judgement call, not rule output.
DEPARTURES: dict[str, str] = {
    "D-1 (C-1)": "width guard redefined: SE/SD (t quantile divided out) - 1.28 SE > 1.10; the registered "
    "width-ratio guard fails identically on every candidate, so it cannot rank them; it is still reported",
    "D-2 (C-2)": "clustered stratum read on sparse_arm_support.STRATUM_CELLS (ATE for contrasts; EY1, EY0 for "
    "arm means), the registered study's band, not the bar-reading subset",
    "D-3 (C-3)": "B-1 and the owned clauses use plan 6.2's plug-in (the dev point as truth), not the predictive "
    "form; plan review 1 B-1 and implementation review 2 had written the predictive form",
    "D-4 (C-4)": "an H reading unread only because the shipped label covers its fits is listed, not counted as "
    "unread validity",
    "D-5 (F_att)": "F_att declared at 24 (today's): the corrected monotone rule would select 20, which the "
    "[20, 24) sub-band (99% lower end 0.909-0.911) does not support",
    "D-6 (F_is)": "F_is declared at 160 (today's): rung 40 passes dev but fails held (A3 in-sample SE/SD 0.874)",
}
#: D-5, D-6: the floors rule v3 ships, whatever its floor step prints (it prints that too).
F_ATT_DECLARED, F_IS_DECLARED = 24.0, 160.0
Z99: float = 2.5758
CELL_COVERAGE, POOLED_COVERAGE, RATIO_FLOOR = 0.940, 0.945, 0.97
UNAFFECTED_GAP, UNAFFECTED_RISE, WIDTH_GUARD = 0.03, 0.03, 1.10
BAND_BAR, STRATUM_BAR, ATT_POOL_NULL = 0.92, 0.935, 0.945
C_SHOWN_BAR, WITNESS_BAR = 0.90, 0.94
OWNED_FORECAST, B1_PASS, MIN_READ = 0.90, 0.90, 200
N_MAX_SCALE, N_MAX = 6_000, 12_000
J_BANDS: tuple[tuple[int, int], ...] = ((4, 6), (7, 10), (11, 20), (21, 39))
#: 5.6 (d): the sized sparse-arm-support run (its core block, every cell but the SuperLearner
#: block, plus F18 step 7's cells) may cost at most this multiple of its declared size, both read
#: on the study's ``COST`` basis (impl review 2, R2). The plan's 28 core-hours is twice a declared
#: 14 on the measured basis; ``COST`` puts the declared run at about 8.5, so the bar is the ratio.
SAS_RUN_RATIO: float = 2.0
#: 5.6's over-width share: fits whose SE exceeds the cell's SD by 15% (D-F18-2's ``OVER_WIDE``).
OVER_WIDE: float = 1.15
#: D7's witness gate (F18 plan 4.2; ``d1_select.GATE``).
D7_GATE: float = 0.935
#: Rule 3' (sparse_arm_support RULE3_*): the control share's law average and the control width.
RULE3_SHARE, RULE3_MEDIAN, RULE3_P90 = 0.99, 1.02, 1.06
RULE3_CELLS: tuple[str, ...] = ("iid_equal100", "iid_equal100_noid", "ct_equal100")
Z975: float = 1.959963984540054


@dataclass(frozen=True)
class Clause:
    """One clause of an owning verdict: ``statistic`` ("ratio" or "coverage") read against
    ``bound`` from below (``side`` "lower": the clause's 99% lower end must reach it) or above
    ("upper": its 99% upper end must stay under it). Plan 5.5 (review 1, B1)."""

    statistic: str
    side: str
    bound: float


#: The calibration verdict (``property_verdicts.apply_shared_verdicts`` and
#: ``_clustered_positive_rule``): the SE ratio's 99% interval within ``calibration_se_ratio``
#: (0.93, 1.07) and the coverage interval within ``calibration_coverage`` (0.92, 0.98).
CALIBRATION_CLAUSES: tuple[Clause, ...] = (
    Clause("ratio", "lower", 0.93),
    Clause("ratio", "upper", 1.07),
    Clause("coverage", "lower", 0.92),
    Clause("coverage", "upper", 0.98),
)
#: The learner-assessment verdict (I7): the SE screen ``se_ratio_sanity`` (0.80, 1.20) at the
#: 99% ends and the coverage floor ``Margins.coverage_floor`` (0.90) at the 99% lower end.
SCREEN_CLAUSES: tuple[Clause, ...] = (
    Clause("ratio", "lower", 0.80),
    Clause("ratio", "upper", 1.20),
    Clause("coverage", "lower", 0.90),
)
#: The few-cluster clause 2 (``few_cluster_floor.CLAUSE_TWO_CEILING``): the positive's shown-only
#: SE ratio 99% upper end at most 1.20.
CLAUSE_TWO: tuple[Clause, ...] = (Clause("ratio", "upper", 1.20),)


def clause_forecast(clause: Clause, *, ratio: float, ratio_sd: float, n: int, covered: int, n_reg: float) -> float:
    """Plan 6.2's plug-in pass probability of one clause at the owning study's registered draws
    (rule v3, D-3: the dev point is taken as truth, as 5.5's "same formula as the gated
    readings (6.2)" asks).

    ``n_reg`` is the registered R times the dev share of fits the clause reads. A ratio clause
    is ``Phi(gap / sf - Z)`` with ``sf = sd sqrt(n / n_reg)`` and ``gap`` the distance of the dev
    ratio from the bound on the clause's side. A coverage clause is the binomial probability, at
    the dev coverage, that the 99% Clopper-Pearson end at ``n_reg`` clears the bound; its upper
    side reads the uncovered count against ``1 - bound``.
    """
    from scipy.stats import binom, norm

    s = d1._study()
    if n < 3 or n_reg < 1:
        return math.nan
    if clause.statistic == "ratio":
        if not (np.isfinite(ratio) and np.isfinite(ratio_sd)):
            return math.nan
        sf = ratio_sd * math.sqrt(n / n_reg)
        gap = ratio - clause.bound if clause.side == "lower" else clause.bound - ratio
        if sf == 0:
            return float(gap >= 0)
        return float(norm.cdf(gap / sf - s.Z_CONF))
    N = max(int(round(n_reg)), 1)
    cov = covered / n
    if clause.side == "lower":
        return float(binom.sf(s.xstar(N, clause.bound) - 1, N, cov))
    return float(binom.sf(s.xstar(N, 1.0 - clause.bound) - 1, N, 1.0 - cov))


def _timing_free(value: Any) -> Any:
    """``value`` without its timing fields (any key ``seconds`` or ending ``_seconds``), with
    every NaN replaced by one marker, so two copies of a draw compare equal on content."""
    if isinstance(value, dict):
        return {k: _timing_free(v) for k, v in value.items() if not (k == "seconds" or k.endswith("_seconds"))}
    if isinstance(value, np.ndarray):
        value = value.tolist()
    if isinstance(value, (list, tuple)):
        return [_timing_free(v) for v in value]
    if isinstance(value, float) and math.isnan(value):
        return "nan"
    return value


def _slim(value: Any) -> Any:
    """``value`` in less memory: keys and strings interned, every list of scalars a tuple, and
    a compact record's ``u`` rows (``[hw, covered, labelled, concentrated]``) one float array.
    The full dev read of both shards is about 3.1 GB of JSON, which as plain objects does not
    fit in 15 GB; slimmed it takes about 2.7 bytes a byte. ``select`` reads ``u`` rows only by
    unpacking them into floats, and mutates no loaded record."""
    if isinstance(value, dict):
        return {sys.intern(k): (np.asarray(v, dtype=float) if k == "u" and isinstance(v, list) else _slim(v)) for k, v in value.items()}
    if isinstance(value, list):
        items = [_slim(v) for v in value]
        return tuple(items) if all(not isinstance(v, (dict, list, tuple)) for v in items) else items
    if isinstance(value, str):
        return sys.intern(value)
    return value


class DuplicateDrawMismatch(ValueError):
    """Two records of one draw differ beyond their timing: the read refuses."""


def load(dirs: list[str], subs: list[str], *, report: dict[str, Any] | None = None) -> dict[str, list[dict[str, Any]]]:
    """Every draw under the shard roots, by cell, deduplicated by (sub-block, rep).

    A unit's ``.jsonl`` is skipped when its ``.jsonl.gz`` checkpoint exists (a stale partial
    file left beside the complete unit). A draw recorded twice (a second driver on the same
    unit) keeps its first record; every later copy must equal it on every field but the
    timing (``seconds`` and ``*_seconds``), with NaN equal to NaN, or the read raises
    :class:`DuplicateDrawMismatch`. ``report``, when given, receives the counts of skipped
    files and dropped copies.
    """
    seen: dict[str, dict[tuple[str, int], dict[str, Any]]] = {}
    stale: list[str] = []
    dropped = 0
    units_with_copies: set[str] = set()
    for root_ in dirs:
        for sub in subs:
            folder = Path(root_) / sub
            for path in sorted([*folder.glob("*.jsonl"), *folder.glob("*.jsonl.gz")]):
                if path.suffix == ".jsonl" and path.with_suffix(".jsonl.gz").exists():
                    stale.append(f"{sub}/{path.name}")
                    continue
                stem = path.name.rsplit(".", 3 if path.suffix == ".gz" else 2)[0]
                name = stem.replace("~", ":")
                rows = seen.setdefault(name, {})
                for row in map(_slim, read_lines(path)):
                    key = (sub, row["rep"])
                    first = rows.get(key)
                    if first is None:
                        rows[key] = row
                        continue
                    if _timing_free(first) != _timing_free(row):
                        raise DuplicateDrawMismatch(f"{sub}:{name} rep {row['rep']}: two records differ beyond their timing ({path})")
                    dropped += 1
                    units_with_copies.add(f"{sub}/{path.name}")
    if report is not None:
        report.update(stale_jsonl=sorted(stale), duplicate_copies=dropped, units_with_copies=sorted(units_with_copies))
    return {name: [rows[k] for k in sorted(rows)] for name, rows in seen.items()}


_STOP_ENTRY = re.compile(r"^(dev|held):(.+)\[(\d+),(\d+)\)( partial)?$")


def cap_stops(dirs: list[str]) -> list[str]:
    """The units every ``cap-stop-*.json`` under the shard roots names that are not finished
    (review 1, M2). A relaunch after a stop rewrites the file with every pending unit, finished
    ones included, so a unit whose ``.jsonl.gz`` checkpoint exists is dropped (impl review 2,
    R1). An entry that does not parse is kept."""
    out: list[str] = []
    for root_ in dirs:
        for path in sorted(Path(root_).glob("cap-stop-*.json")):
            for entry in json.loads(path.read_text()):
                m = _STOP_ENTRY.match(entry)
                if m is not None:
                    unit = unit_path(str(path.parent), m[1], m[2], int(m[3]), int(m[4]))
                    if unit.with_suffix(unit.suffix + ".gz").exists():
                        continue
                out.append(f"{path.name}: {entry}")
    return out


def candidate_record(rec: dict[str, Any], key: str) -> dict[str, Any] | None:
    """``rec`` read under candidate ``key``: its interval, df, multiplier and status there.

    A record without candidate readings (not an arm estimate: its interval does not move) reads
    as recorded. A record whose shipped call did not reproduce its interval (``cp`` false) reads
    the shipped row; :func:`evaluate` lists those per candidate. A record with no reading under
    ``key`` reads ``None``: unread, never the shipped row (review 1, S5).
    """
    cand = rec.get("cand")
    if not cand or not cand["cp"]:
        return rec
    position = CANDIDATE_KEYS.index(key)
    char = cand["i"][position] if position < len(cand["i"]) else "-"
    if char == "-":
        return None
    j = _DIGITS.index(char)
    row = cand["v"][j]
    lo, hi, df, mult, conc = row[:5]
    status = row[5] if len(row) > 5 else rec["status"]
    out = dict(rec)
    out.update(lo=lo, hi=hi, df=df, mult=mult, se=rec["se_ic"] * math.sqrt(mult), status=status, conc=conc)
    out["lab"] = float(status == "sparse_arm_plugin")
    return out


def _candidate_records(raw: list[dict[str, Any]], key: str, tally: dict[str, int]) -> list[dict[str, Any]]:
    """:func:`candidate_record` over ``raw``, counting the unread and ``cp``-false records."""
    out = []
    for rec in raw:
        cand = rec.get("cand")
        if cand and not cand["cp"]:
            tally["cp_false"] = tally.get("cp_false", 0) + 1
        got = candidate_record(rec, key)
        if got is None:
            tally["absent"] = tally.get("absent", 0) + 1
            continue
        out.append(got)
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
    width_se: float
    hw_over_sd: float
    supported_share: float
    over_wide_share: float
    c_lab: np.ndarray
    covers: np.ndarray
    mask: np.ndarray


def reading(z: dict[str, np.ndarray], seed: int, mask: np.ndarray | None = None) -> Reading:
    """A reading over the supported fits, or over ``mask`` (the owned clauses read every fit
    with an interval, as their owning verdicts do: review 1, S7)."""
    s = d1._study()
    mask = s.supported(z) if mask is None else mask
    cov = s.covers(z)
    n, k = int(mask.sum()), int((mask & cov).sum())
    ratio = s.se_ratio(z, mask, seed) if n >= 3 else {"ratio": math.nan, "ratio_ci": (math.nan, math.nan)}
    se = (ratio["ratio_ci"][1] - ratio["ratio_ci"][0]) / (2 * Z99)
    hw = s.half_width(z)
    sd = float(np.std(z["psi"][mask], ddof=1)) if n > 2 else math.nan
    full = (z["hi"] - z["lo"]) / 2.0
    width = float(np.mean(full[mask]) / (Z975 * sd)) if n > 2 else math.nan
    point = float(ratio["ratio"])
    return Reading(
        n=n,
        covered=k,
        coverage=k / n if n else math.nan,
        upper95=d1._upper(k, n) if n else math.nan,
        ratio=point,
        ratio_se=float(se),
        ratio_ci99=tuple(ratio["ratio_ci"]),
        width_ratio=width,
        # The width ratio's SE: the SE ratio's, scaled by width/ratio (both share sd(psi);
        # review 1, m7).
        width_se=float(se * width / point) if n > 2 and point > 0 else math.nan,
        hw_over_sd=float(np.mean(hw[mask]) / sd) if n > 2 else math.nan,
        supported_share=n / len(mask) if len(mask) else math.nan,
        over_wide_share=float(np.mean(hw[mask] > OVER_WIDE * sd)) if n > 2 else math.nan,
        c_lab=z["c_lab"],
        covers=cov,
        mask=mask,
    )


def _cp99(k: int, n: int) -> tuple[float, float]:
    return d1._study().cp(k, n)


def _plugin(r: Reading, N: float, ratio_gated: bool) -> float:
    """B-1's plug-in (plan 6.2; rule v3, D-3): P(CP99 lower >= 0.92 | coverage) x
    Phi((r - 0.92) / (sd sqrt(n / N)) - 2.576) at N, the dev point taken as truth. Rule v2 called
    the predictive ``p_coverage`` and ``p_ratio`` here, against this docstring."""
    from scipy.stats import binom, norm

    s = d1._study()
    if r.n < MIN_READ or not np.isfinite(r.ratio):
        return math.nan
    Ns = max(int(round(N * r.supported_share)), 1)
    p = float(binom.sf(s.xstar(Ns) - 1, Ns, r.coverage))
    if ratio_gated:
        sf = r.ratio_se * math.sqrt(r.n / Ns)
        p *= float(norm.cdf((r.ratio - s.RATIO_BAR) / sf - s.Z_CONF)) if sf > 0 else float(r.ratio >= s.RATIO_BAR)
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


def _stem(est: str) -> str:
    return est.split("[")[0]


def _bar_group(est: str) -> str | None:
    """The near-floor band and stratum group of a bar reading (``probes/sel2.py``): ``arm`` for
    an arm mean, ``con`` for the ATE; the ATT reads the ATT pool instead (review 1, M3)."""
    stem = _stem(est)
    if stem.startswith("ey"):
        return "arm"
    return "con" if stem == "ate" else None


def _stratum_cell(name: str) -> bool:
    """A clustered, non-control, cross-fitted D-F18-2 bar cell (the stratum's population)."""
    cell = d1.pool()[name][0]
    return bool(cell.clustered and cell.cross_fit and not name.startswith(("iid_", "ct_")))


def sas_run_hours(sized: dict[str, int | None]) -> dict[str, Any]:
    """5.6 (d): core-hours of the registered sparse-arm-support run at the sized N.

    Each study cell but the SuperLearner block (``sl``, run on its own) at the larger of its
    declared R and the sized N of its gated readings, times the study's ``COST`` per replicate;
    F18 step 7's ``ladder_n4000`` at ``COST["scale"]`` (an n = 4,000 unclustered fit) and
    ``A3_ATT`` at three times ``COST["cf"]`` (two ATT contrasts on a three-arm fit), each at its
    sized N or 2,000. An unsized reading counts at its ``N_max``.
    """
    s = d1._study()
    per_cell: dict[str, int] = {}
    for cell, est, _gated, declared, n_max in gated_readings():
        n = sized.get(f"{cell}:{est}")
        per_cell[cell] = max(per_cell.get(cell, declared), n_max if n is None else n)
    seconds = 0.0
    declared_seconds = 0.0
    for c in s.CELLS:
        if c.kind == "sl":
            continue
        declared_seconds += c.R * s.COST[c.kind]
        seconds += max(c.R, per_cell.get(f"S:{c.name}", c.R)) * s.COST[c.kind]
    for name, cost in (("W:ladder_n4000", s.COST["scale"]), ("W:A3_ATT", 3 * s.COST["cf"])):
        declared_seconds += 2000 * cost
        seconds += per_cell.get(name, 2000) * cost
    ratio = seconds / declared_seconds
    return {"core_h": seconds / 3600, "declared_core_h": declared_seconds / 3600, "ratio": ratio, "pass": ratio <= SAS_RUN_RATIO}


def evaluate(
    data: dict[str, list[dict[str, Any]]],
    key: str,
    f: float,
    f_att: float,
    f_is: float,
    k: int = 20,
    blocks: tuple[str, ...] = ("S", "W", "C", "H"),
    cache: dict[Any, Any] | None = None,
) -> dict[str, Any]:
    """Every bar and preference reading of one candidate at one floor set and k (plan 5.5-5.6).

    ``fails`` are eligibility failures; ``unread`` lists readings under 200 supported fits on
    S' and W (listed, never a pass); ``unread_validity`` lists block C validity bands and block
    H readings under 200 (review 1, M2), which return the selection to review. ``cache`` holds
    the block C and H readings by (key, k), which the floors do not move.
    """
    s = d1._study()
    variant = f"k{k}"
    res: dict[str, Any] = {
        "key": key, "F": f, "F_att": f_att, "F_is": f_is, "k": k,
        "fails": [], "unread": [], "unread_validity": [], "tally": {}, "readings": {},
        # D-F18-2's own bars (the k_min rule, step 3; review 1, m10): per-reading coverage and
        # SE/SD on its bar readings and on W, the pooled coverage, the unaffected rise, and on
        # block C the shown-coverage bands.
        "dff2_fails": [],
    }
    ratios: list[float] = []
    pooled_n = pooled_k = 0
    band_groups: dict[str, list[int]] = {}
    stratum: dict[str, list[int]] = {}
    att_rows: list[tuple[str, int, int]] = []
    att_bands: dict[str, list[int]] = {}
    res["width_guard_registered"] = []
    readings: dict[str, Reading] = {}
    bars = d1.bar_readings()
    unaffected: list[tuple[float, float]] = []
    in_sample: dict[str, list[int]] = {}
    tally = res["tally"]
    for name, rows in data.items():
        if not (name.startswith("S:") or name.startswith("W:")) or name[0] not in blocks:
            continue
        truth = _sas_truth(name)
        cf = _cross_fit(name)
        for est in sorted({e for r in rows for e in r["variants"].get(variant, {})}):
            if est not in truth:
                continue
            recs = _candidate_records(_records_of(rows, variant, est), key, tally)
            fl = floor_of(cf, est, f, f_att, f_is)
            z = arrays(recs, float(truth[est]), fl)
            rd = reading(z, s.boot_seed(name, est))
            readings[f"{name}:{est}"] = rd
            res["readings"][f"{name}:{est}"] = {
                "n": rd.n, "coverage": rd.coverage, "ratio": rd.ratio, "ratio_se": rd.ratio_se,
                "width_ratio": rd.width_ratio, "over_wide_share": rd.over_wide_share,
            }
            if rd.n < MIN_READ:
                res["unread"].append(f"{name}:{est} n={rd.n}")
                continue
            bar = name.startswith("S:") and (name[2:], est) in bars
            cell_fails = []
            if rd.upper95 < CELL_COVERAGE:
                cell_fails.append(f"{name}:{est} coverage {rd.coverage:.3f} (upper {rd.upper95:.3f})")
            if rd.ratio + 1.2816 * rd.ratio_se < RATIO_FLOOR:
                cell_fails.append(f"{name}:{est} SE/SD {rd.ratio:.3f}")
            res["fails"] += cell_fails
            if bar or name.startswith("W:"):
                res["dff2_fails"] += cell_fails
            # D-1: the guard reads SE/SD; the registered width-ratio guard is reported only.
            if rd.ratio - 1.2816 * rd.ratio_se > WIDTH_GUARD:
                res["fails"].append(f"{name}:{est} SE/SD width {rd.ratio:.3f}")
            if rd.width_ratio - 1.2816 * rd.width_se > WIDTH_GUARD:
                res["width_guard_registered"].append(f"{name}:{est} width {rd.width_ratio:.3f}")
            ratios.append(rd.ratio)
            pooled_n += rd.n
            pooled_k += rd.covered
            if not cf:
                g = in_sample.setdefault("is", [0, 0])
                g[0] += rd.n
                g[1] += rd.covered
            if s.group(est) == "att":
                att_rows.append((f"{name}:{est}", rd.n, rd.covered))
                if cf:
                    # D7 rule 2''s band clause: the ATT near-floor bands at F_att.
                    for tag, top in (("4/3", 4 * fl / 3), ("2", 2 * fl)):
                        m = rd.mask & (rd.c_lab >= fl) & (rd.c_lab < top)
                        g = att_bands.setdefault(f"att:{tag}", [0, 0])
                        g[0] += int(m.sum())
                        g[1] += int((m & rd.covers).sum())
            grp = _bar_group(est)
            if bar and cf and grp is not None:
                near = rd.mask & (rd.c_lab >= fl) & (rd.c_lab < 4 * fl / 3)
                wide = rd.mask & (rd.c_lab >= fl) & (rd.c_lab < 2 * fl)
                for tag, m in (("4/3", near), ("2", wide)):
                    g = band_groups.setdefault(f"{grp}:{tag}", [0, 0])
                    g[0] += int(m.sum())
                    g[1] += int((m & rd.covers).sum())
            if name.startswith("S:") and cf and name[2:] in s.STRATUM_CELLS and est in ("ate", "ey1", "ey0"):
                # D-2: the registered study's stratum (sparse_arm_support.BANDS["stratum"]).
                fac = np.array([float(r["c_fac"]) for r in recs])
                strat = rd.mask & (np.nan_to_num(fac, nan=np.inf) < fl) & (rd.c_lab >= fl)
                st = stratum.setdefault("con" if est == "ate" else "arm", [0, 0])
                st[0] += int(strat.sum())
                st[1] += int((strat & rd.covers).sum())
            if bar:
                # The unaffected readings (D-F18-2): raw SE/SD within 0.03 of known g.
                rr = _variant_ratio(rows, "raw", est, key, truth[est], fl, name)
                kn = _variant_ratio(rows, "known", est, key, truth[est], fl, name)
                if np.isfinite(rr) and np.isfinite(kn) and abs(rr - kn) <= UNAFFECTED_GAP:
                    unaffected.append((rd.ratio, rr))
    for g, (n, kk) in band_groups.items():
        if n < MIN_READ:
            res["unread"].append(f"band {g} n={n}")
        elif _cp99(kk, n)[0] < BAND_BAR:
            res["fails"].append(f"band {g}: {kk}/{n}")
    for g, (n, kk) in stratum.items():
        if n < MIN_READ:
            res["unread"].append(f"stratum {g} n={n}")
        elif _cp99(kk, n)[0] < STRATUM_BAR:
            res["fails"].append(f"stratum {g}: {kk}/{n}")
    res["in_sample"] = in_sample.get("is", [0, 0])
    if "S" in blocks:
        res["att_pool"] = _att_pool(att_rows, att_bands)
        if not res["att_pool"]["pass"]:
            res["fails"].append("ATT pool (rule 2')")
        res["pooled_coverage"] = pooled_k / pooled_n if pooled_n else math.nan
        if not res["pooled_coverage"] >= POOLED_COVERAGE:
            res["fails"].append(f"pooled coverage {res['pooled_coverage']:.4f}")
            res["dff2_fails"].append(res["fails"][-1])
        res["unaffected"] = len(unaffected)
        rise = (
            float(np.median([u[0] for u in unaffected]) - np.median([u[1] for u in unaffected]))
            if unaffected
            else math.nan
        )
        res["unaffected_rise"] = rise
        if rise > UNAFFECTED_RISE:
            res["fails"].append(f"unaffected rise {rise:.4f}")
            res["dff2_fails"].append(res["fails"][-1])
        res["rule3"] = _rule3(data, key, variant, f, f_att, f_is, tally)
        res["fails"] += res["rule3"]["fails"]
    res["mean_ratio"] = float(np.mean(ratios)) if ratios else math.nan
    if "C" in blocks:
        ck = ("C", key, k)
        if cache is None or ck not in cache:
            value = _block_c(data, key, k)
            if cache is not None:
                cache[ck] = value
        res["block_c"] = cache[ck] if cache is not None else value
        res["fails"] += res["block_c"]["fails"]
        res["dff2_fails"] += [x for x in res["block_c"]["fails"] if x.startswith("C shown coverage")]
        res["unread_validity"] += res["block_c"]["unread"]
    if "H" in blocks:
        hk = ("H", key, k)
        if cache is None or hk not in cache:
            value = _owned(data, key, k)
            if cache is not None:
                cache[hk] = value
        res["owned"] = cache[hk] if cache is not None else value
        res["fails"] += res["owned"]["validity_fails"]
        res["unread_validity"] += res["owned"]["unread"]
        res["unread_labelled"] = res["owned"]["unread_labelled"]
    if "S" in blocks:
        b1 = []
        sized: dict[str, int | None] = {}
        added = 0
        for cell, est, gated, declared, n_max in gated_readings():
            rd = readings.get(f"{cell}:{est}")
            if rd is None or rd.n < MIN_READ:
                b1.append({"reading": f"{cell}:{est}", "N": None, "unread": True})
                continue
            n_sized = _sized_n(rd, declared, gated, n_max)
            sized[f"{cell}:{est}"] = n_sized
            b1.append({"reading": f"{cell}:{est}", "N": n_sized, "declared": declared})
            added += (n_max if n_sized is None else n_sized) - declared
            if n_sized is None:
                res["fails"].append(f"B-1 {cell}:{est} needs N > {n_max}")
        res["b1"] = b1
        # Preference (iii): the registered draws the sizing adds over the declared R.
        res["added_draws"] = added
        res["sas_run"] = sas_run_hours(sized)
        if not res["sas_run"]["pass"]:
            run_ = res["sas_run"]
            res["fails"].append(f"(d) sized sparse-arm-support run {run_['core_h']:.1f} core-h is {run_['ratio']:.2f}x its declared {run_['declared_core_h']:.1f} > {SAS_RUN_RATIO:g}x")
    return res


def _variant_ratio(rows: list[dict[str, Any]], variant: str, est: str, key: str, truth: float, floor: float, name: str) -> float:
    """The supported SE/SD of ``variant``'s records under ``key`` (the raw and known readings of
    the unaffected-rise bar)."""
    recs = [r for r in (candidate_record(x, key) for x in _records_of(rows, variant, est)) if r is not None]
    if len(recs) < 3:
        return math.nan
    z = arrays(recs, float(truth), floor)
    mask = d1._study().supported(z)
    if mask.sum() < 3:
        return math.nan
    return float(d1._study().se_ratio(z, mask, d1._study().boot_seed(name, est))["ratio"])


def _rule3(
    data: dict[str, list[dict[str, Any]]], key: str, variant: str, f: float, f_att: float, f_is: float, tally: dict[str, int]
) -> dict[str, Any]:
    """Rule 3' (plan 5.5; ``sparse_arm_support._rule3``): (a) the law average of the control
    share with c_lab at the floor; (b) ``iid_equal100_noid``'s width multiplier, the candidate's
    width over the uncorrected normal interval's (``psi +- z se_ic``)."""
    s = d1._study()
    out: dict[str, Any] = {"fails": [], "share": {}, "width": {}}
    names = [f"S:{c}" for c in RULE3_CELLS]
    if not all(n in data for n in names):
        out["unread"] = [n for n in names if n not in data]
        return out
    for est in s.ATT4:
        share = {}
        for c in RULE3_CELLS:
            recs = _candidate_records(_records_of(data[f"S:{c}"], variant, est), key, tally)
            fl = floor_of(_cross_fit(f"S:{c}"), est, f, f_att, f_is)
            c_lab = np.array([float(r["c_lab"]) for r in recs], dtype=float)
            share[c] = float(np.mean(np.nan_to_num(c_lab, nan=np.inf) >= fl)) if len(c_lab) else math.nan
        law = ((share["iid_equal100"] + share["iid_equal100_noid"]) / 2 + share["ct_equal100"]) / 2
        out["share"][est] = law
        if not law >= RULE3_SHARE:
            out["fails"].append(f"rule 3'(a) {est} control share {law:.4f}")
        recs = _candidate_records(_records_of(data["S:iid_equal100_noid"], variant, est), key, tally)
        with np.errstate(invalid="ignore", divide="ignore"):
            m = np.array([(float(r["hi"]) - float(r["lo"])) / (2 * Z975 * float(r["se_ic"])) for r in recs])
        m = m[np.isfinite(m)]
        med, p90 = (float(np.quantile(m, 0.5)), float(np.quantile(m, 0.9))) if m.size else (math.nan, math.nan)
        out["width"][est] = {"median": med, "p90": p90}
        if not (med <= RULE3_MEDIAN and p90 <= RULE3_P90):
            out["fails"].append(f"rule 3'(b) {est} width median {med:.3f} p90 {p90:.3f}")
    return out


def _att_pool(rows: list[tuple[str, int, int]], bands: dict[str, list[int]] | None = None) -> dict[str, Any]:
    """D7's rule 2': Holm against 0.945 over the ATT readings, one-sided binomial, or an ATT
    near-floor band's 99% lower end under 0.92 (rule v3 adds the band clause; diagnosis 5c)."""
    from scipy.stats import binom

    band_fails = [
        f"{g}: {k}/{n}" for g, (n, k) in sorted((bands or {}).items()) if n >= MIN_READ and _cp99(k, n)[0] < BAND_BAR
    ]
    if not rows:
        return {"pass": not band_fails, "rejected": [], "bands": bands or {}, "band_fails": band_fails}
    p = [(name, float(binom.cdf(k, n, ATT_POOL_NULL))) for name, n, k in rows if n]
    p.sort(key=lambda t: t[1])
    rejected = []
    m = len(p)
    for i, (name, pv) in enumerate(p):
        if pv <= 0.05 / (m - i):
            rejected.append(name)
        else:
            break
    return {"pass": not rejected and not band_fails, "rejected": rejected, "bands": bands or {}, "band_fails": band_fails}


def _band_of(j: int) -> str | None:
    for lo, hi in J_BANDS:
        if lo <= j <= hi:
            return f"{lo}-{hi}"
    return None


def c_reading(rows: list[dict[str, Any]], variant: str, est: str, fam: str, key: str, tally: dict[str, int] | None = None) -> dict[str, np.ndarray]:
    """One (cell, family, estimand)'s block C arrays under candidate ``key`` from the compact
    records (:func:`compact`): ``psi`` (from the draw's k20 record; the replays' points equal it,
    the gap check says so), ``se`` (half-width over the t quantile, the reported SE the
    few-cluster clause 2 reads as ``std_error``), ``covered``, ``labelled`` and ``shown``.

    A record whose shipped call did not reproduce its interval (``cp`` 0) reads the shipped
    candidate's row and is counted in ``tally["cp_false"]``; a record with no row under ``key``
    is unread and counted in ``tally["absent"]`` (review 1, S5).
    """
    tally = {} if tally is None else tally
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
        if not rec.get("cp", 1):
            tally["cp_false"] = tally.get("cp_false", 0) + 1
        at = position if rec.get("cp", 1) else shipped
        char = rec["i"][at] if at < len(rec["i"]) else "-"
        if char == "-":
            tally["absent"] = tally.get("absent", 0) + 1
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


@cache
def ledger() -> dict[str, frozenset[tuple[Any, ...]]]:
    """The F5 ledger's few-cluster keys (``red_cells.CLAIMS["X151-F5"]``) by owning study, as
    the (family, estimand, law, J) tuples block C reads (review 1, M1).

    ``am``: few-cluster-arm-means ``(family, estimand, law, J)``; ``fl``: few-cluster-floor-stacked
    and -floor-tmle references ``(family, law, J)``; ``pe``: few-cluster-point-estimands
    ``(family, estimand class)``; ``fv``: few-cluster-fold-variance ``(law, V, J)``; ``jackknife``:
    the floor-stacked candidate keys, which block C does not fit (5.3), unpaired.
    """
    from tests.studies.evidence import red_cells as rc

    out: dict[str, set[tuple[Any, ...]]] = {k: set() for k in ("am", "fl", "pe", "fv", "jackknife", "other")}
    for item in rc.CLAIMS["X151-F5"]:
        head, _, tail = item.key.partition("/")
        if item.slug == "few-cluster-arm-means" and head == "few_cluster_reference":
            fe, law, j, _cand = tail.split("__")
            fam, est = fe.split("-", 1)
            out["am"].add((fam, est, law, int(j[1:])))
        elif item.slug in ("few-cluster-floor-stacked", "few-cluster-floor-tmle") and head == "few_cluster_reference":
            fam, law, j, _cand = tail.split("__")
            out["fl"].add((fam, law, int(j[1:])))
        elif item.slug == "few-cluster-floor-stacked" and head.startswith("few_cluster_candidate"):
            out["jackknife"].add((tail,))
        elif item.slug == "few-cluster-point-estimands" and head == "key":
            fam, est = tail.split("/")
            out["pe"].add((fam, est))
        elif item.slug == "few-cluster-fold-variance":
            # ``law__vV_jJ__candidate`` (property) or ``law__vV_jJ/estimand`` (truth).
            law, rest = tail.split("__", 1)
            v, j = rest.split("__")[0].split("/")[0].split("_j")
            out["fv"].add((law, int(v[1:]), int(j)))
        elif item.slug.startswith("few-cluster"):
            out["other"].add((item.slug, item.key))
    return {k: frozenset(v) for k, v in out.items()}


def _pe_class(est: str, option: str) -> str:
    """The point-estimands ledger's estimand class of a block C estimate."""
    stem = _stem(est)
    if option == "three_arm":
        return {"ey": "arms3_mean", "ate": "arms3_contrast", "or": "arms3_or", "rr": "arms3_rr"}.get(stem, stem)
    base = "arm_mean" if stem in ("ey0", "ey1") else stem
    return f"stratum_{base}" if "[S_" in est else base


def _pe_family(fit: str) -> str:
    """``tmle_stacked_estimated`` -> ``tmle_stacked``; ``drtmle_known`` stays."""
    if fit == "drtmle_known":
        return fit
    for suffix in ("_estimated", "_known"):
        if fit.endswith(suffix):
            return fit[: -len(suffix)]
    return fit


def owning_keys(cell: HCell, fam: str, est: str) -> list[tuple[str, int]]:
    """``(red, registered R)`` of each F5-owned few-cluster red this reading holds a key of:
    I1 (arm-means, floor-stacked and floor-tmle references, fold variance) and I3 (point
    estimands). Block C's other readings (C-e, C-f, unkeyed families such as ``*_fixed_bounds``,
    known-g controls) hold none."""
    from tests.studies import few_cluster_arm_means as am
    from tests.studies import few_cluster_floor_stacked as fs
    from tests.studies import few_cluster_floor_tmle as ft
    from tests.studies import few_cluster_fold_variance as fvs
    from tests.studies import few_cluster_point_estimands as pe

    led = ledger()
    out: list[tuple[str, int]] = []
    if cell.part == "C-d":
        c = fvs.CELL_BY_NAME[cell.spec["cell"]]
        if fam == "t_reference" and (c.law, c.folds, c.clusters) in led["fv"]:
            out.append(("I1", int(fvs.PROPERTY_REPLICATES[c.name])))
        return out
    if cell.part not in ("C-a", "C-b", "C-c"):
        return out
    fit, _, kind = fam.partition(":")
    law, j = cell.spec["law"], int(cell.spec["J"])
    if kind == "arm" and (fit, est, law, j) in led["am"]:
        out.append(("I1", int(max(am.PROPERTY_REPLICATES.values()))))
    if kind == "stacked" and (fit, law, j) in led["fl"]:
        out.append(("I1", int(max(fs.PROPERTY_REPLICATES.values()))))
    if kind not in ("arm", "stacked"):
        if _stem(est) in ("ey0", "ey1", "ate") and (fit, law, j) in led["fl"]:
            out.append(("I1", int(max(ft.PROPERTY_REPLICATES.values()))))
        if (_pe_family(fit), _pe_class(est, kind)) in led["pe"]:
            out.append(("I3", int(pe.PROPERTY_REPLICATES)))
    return out


def _block_c(data: dict[str, list[dict[str, Any]]], key: str, k: int) -> dict[str, Any]:
    """Block C (plan 5.5 and 5.6 (i)).

    Validity bars on the validity cells (C-a, C-b, C-e): shown coverage per (part, family,
    estimand, J-band), unread under 200 shown fits (review 1, M2); the SE/SD floor at C-e J in
    {40, 44}; the sparse-arm witness. Owned clauses (review 1, M1): each reading that holds an
    F5 ledger key gets clause 2's forecast at its owning study's registered R; I1 is cleared per
    J-band when every keyed reading in the band forecasts at least 0.90, I3 when every
    point-estimands keyed reading does, I5 when the fold-evaluated cluster-covariate fit (C-f)
    forecasts every calibration clause at ``COVARIATE_REPLICATES``. The IID controls' clause 1
    (the paired IID-to-cluster ratio) needs the IID SE, which block C does not fit: it is not
    forecast, and step 7's regeneration reads it.
    """
    from tests.studies import clustered_unequal_cvtmle as cvs
    from tests.studies import clustered_unequal_properties as cup

    variant = f"k{k}"
    bands: dict[str, list[int]] = {}
    witness: dict[str, list[int]] = {}
    witness_j: dict[str, list[int]] = {}
    floors: dict[str, Any] = {}
    fails: list[str] = []
    unread: list[str] = []
    tally: dict[str, int] = {}
    keyed: dict[str, list[dict[str, Any]]] = {}
    read_keys: set[tuple[Any, ...]] = set()
    i5: dict[str, Any] = {}
    for name, rows in data.items():
        if not name.startswith("C:"):
            continue
        cell = by_name(name)
        truth = c_truth(cell)
        j = int(cell.spec.get("J") or 0)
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
                z = c_reading(rows, variant, est, fam, key, tally)
                if not len(z["psi"]):
                    continue
                shown = z["shown"] == 1
                cov = z["covered"] == 1
                n_shown, k_cov = int(shown.sum()), int((shown & cov).sum())
                seed = zlib.crc32(f"{name}|{fam}|{est}|{key}".encode())
                rr = c_ratio(z["psi"][shown], z["se"][shown], seed) if n_shown > 2 else None
                if cell.validity and j <= 39:
                    band = f"{cell.part}|{fam.split(':')[0]}|{est}|{_band_of(j)}"
                    b = bands.setdefault(band, [0, 0])
                    b[0] += n_shown
                    b[1] += k_cov
                if cell.part == "C-e" and j in (40, 44) and rr is not None:
                    floors[f"{name}|{fam}|{est}"] = rr
                    if rr["ratio"] + 1.2816 * rr["se"] < RATIO_FLOOR:
                        fails.append(f"C-e SE/SD floor {name}:{fam}:{est} {rr['ratio']:.3f}")
                if cell.part == "C-e" and cell.spec.get("law") == "witness" and (est.startswith("ey1") or est == "ate"):
                    w = witness.setdefault(est, [0, 0])
                    w[0] += n_shown
                    w[1] += k_cov
                    wj = witness_j.setdefault(f"{est}|J{j}", [0, 0, 0])
                    wj[0] += n_shown
                    wj[1] += k_cov
                    wj[2] += len(shown)
                share = n_shown / len(shown) if len(shown) else 0.0
                for red, R in owning_keys(cell, fam, est):
                    p = (
                        clause_forecast(CLAUSE_TWO[0], ratio=rr["ratio"], ratio_sd=rr["se"], n=n_shown, covered=k_cov, n_reg=R * share)
                        if rr is not None
                        else math.nan
                    )
                    band = _band_of(j) if red == "I1" else "all"
                    keyed.setdefault(f"{red}|{band}", []).append(
                        {"reading": f"{name}|{fam}|{est}", "R": R, "n": n_shown, "ratio": None if rr is None else rr["ratio"], "hi99": None if rr is None else rr["hi99"], "p": p}
                    )
                    read_keys.add((red, fam.split(":")[0], cell.spec.get("law"), j))
                if cell.part == "C-f" and fam == "covariate_fold_evaluated" and est == cup.COVARIATE_TARGET:
                    ps = {
                        f"{c.statistic}_{c.side}_{c.bound}": (
                            clause_forecast(c, ratio=rr["ratio"], ratio_sd=rr["se"], n=n_shown, covered=k_cov, n_reg=cvs.COVARIATE_REPLICATES * share)
                            if rr is not None
                            else math.nan
                        )
                        for c in CALIBRATION_CLAUSES
                    }
                    i5 = {"reading": f"{name}|{fam}|{est}", "n": n_shown, "coverage": k_cov / n_shown if n_shown else math.nan, "ratio": None if rr is None else rr["ratio"], "clauses": ps}
    out_bands = {}
    for band, (n, kk) in bands.items():
        upper99 = _cp99(kk, n)[1] if n else math.nan
        out_bands[band] = {"n": n, "coverage": kk / n if n else math.nan, "upper99": upper99}
        if n < MIN_READ:
            unread.append(f"C validity band {band} n={n}")
        elif upper99 < C_SHOWN_BAR:
            fails.append(f"C shown coverage {band}: {kk}/{n}")
    for est, (n, kk) in witness.items():
        if n < MIN_READ:
            unread.append(f"C witness {est} n={n}")
        elif d1._upper(kk, n) < WITNESS_BAR:
            fails.append(f"witness {est}: {kk}/{n}")
    cleared: dict[str, bool] = {}
    for lo, hi in J_BANDS:
        items = keyed.get(f"I1|{lo}-{hi}", [])
        cleared[f"I1|{lo}-{hi}"] = bool(items) and all(np.isfinite(x["p"]) and x["p"] >= OWNED_FORECAST for x in items)
    items = keyed.get("I3|all", [])
    cleared["I3"] = bool(items) and all(np.isfinite(x["p"]) and x["p"] >= OWNED_FORECAST for x in items)
    cleared["I5"] = bool(i5) and all(np.isfinite(p) and p >= OWNED_FORECAST for p in i5["clauses"].values())
    return {
        "bands": out_bands,
        "witness": witness,
        "witness_by_j": witness_j,
        "se_sd_floor": floors,
        "fails": fails,
        "unread": unread,
        "tally": tally,
        "keyed": keyed,
        "i5": i5,
        "cleared": cleared,
        "unpaired_keys": _unpaired(read_keys),
        # Step 6 (card O-2): the chosen candidate's clause-2 forecast at J <= 6.
        "j_le_6_forecast_min": min((x["p"] for x in keyed.get("I1|4-6", []) if np.isfinite(x["p"])), default=math.nan),
    }


def _unpaired(read_keys: set[tuple[Any, ...]]) -> dict[str, Any]:
    """The ledger's few-cluster keys block C holds no reading for (S6): the arm-means and floor
    keys at a J block C does not run (5 and 7, among others), and the jackknife candidates."""
    led = ledger()
    read_i1 = {(fam, law, j) for red, fam, law, j in read_keys if red == "I1"}
    am_unread = sorted(f"{f}-{e}__{law}__j{j}" for f, e, law, j in led["am"] if (f, law, j) not in read_i1)
    fl_unread = sorted(f"{f}__{law}__j{j}" for f, law, j in led["fl"] if (f, law, j) not in read_i1)
    return {
        "arm_means": am_unread,
        "floor": fl_unread,
        "jackknife": len(led["jackknife"]),
        "other": sorted(k for _s, k in led["other"]),
    }


def owned_table() -> dict[str, tuple[str, tuple[str, ...], int, tuple[Clause, ...]]]:
    """Block H's reds (plan 2 and 5.5): ``red -> (cell, owned estimands, registered R, clauses)``.
    Each red's clauses are its owning verdict's (review 1, B1 and S7)."""
    from tests.studies import canonical_ctmle_oat_per_arm_parametric as oat
    from tests.studies import canonical_mar_arm_indexed_cvtmle as mar
    from tests.studies import case_control_known_prevalence_properties as ccp
    from tests.studies import learner_assessment_reassignment_record as lar

    return {
        "I6": ("H:cc_design_ii_j2", ("ate", "ey1", "rr"), int(ccp.CALIBRATION_REPLICATES), CALIBRATION_CLAUSES),
        "I7": ("H:la_L1_1000", ("ate",), int(lar.PRIMARY_REPLICATES), SCREEN_CLAUSES),
        "I8": ("H:mar_l3_low", ("ate[low vs high]", "rr[low vs high]"), int(mar.PRIMARY_REPLICATES), CALIBRATION_CLAUSES),
        "I9": ("H:oat_kappa_cubic", ("ate",), int(oat.PRIMARY_REPLICATES), CALIBRATION_CLAUSES),
    }


#: I8 is routed (plan 2): read and reported, never counted in preference (i).
ROUTED: frozenset[str] = frozenset({"I8"})


def _owned(data: dict[str, list[dict[str, Any]]], key: str, k: int) -> dict[str, Any]:
    """Block H (plan 5.5): the validity bars on every reading, and each red's clauses.

    **Validity** (review 1, B2): every (cell, family, estimand) reading's supported coverage
    and SE/SD, with the S'/W bars (one-sided 95% upper end under 0.940; point + 1.28 SE under
    0.97); under 200 supported fits a reading is unread, which returns the selection to review.

    **Owned clauses** (review 1, B1 and S7): each red's owning-verdict clauses on its owned
    estimands, read over every fit with an interval (the owning verdicts read every replicate,
    not the sparse-arm supported subset), forecast at the owning study's registered R by
    :func:`clause_forecast`. A red is cleared only when every clause of every owned estimand
    forecasts at least 0.90. The SE ratio is mean(half-width over the t or normal quantile) over
    sd(psi) with a 2,000-resample percentile bootstrap (``sparse_arm_support.se_ratio``); the
    owning verdicts read the mean reported ``std_error`` over the empirical SD with their own
    bootstrap, which is the same statistic, since the half-width over its quantile is the
    reported SE; their bootstrap replicate counts differ, which moves only the SD the forecast
    reads. A risk ratio is read on the interval's own scale, as ``sparse_arm_support`` reads it.
    """
    variant = f"k{k}"
    out: dict[str, Any] = {"reds": {}, "validity_fails": [], "unread": [], "unread_labelled": [], "readings": {}, "tally": {}}
    tally = out["tally"]
    table = owned_table()
    for name, rows in data.items():
        if not name.startswith("H:"):
            continue
        cell = by_name(name)
        truth = c_truth(cell)
        for fam in sorted({f for r in rows for f in r.get("families", {})}):
            for est in sorted(truth):
                recs = _candidate_records(_records_of(rows, variant, est, fam), key, tally)
                if not recs:
                    continue
                z = arrays(recs, float(truth[est]), None)
                rd = reading(z, zlib.crc32(f"{name}|{fam}|{est}".encode()))
                label = f"{name}:{fam}:{est}"
                n_lab = int(np.sum((z["lab"] == 1) & np.isfinite(z["lo"]) & np.isfinite(z["hi"])))
                out["readings"][label] = {"n": rd.n, "coverage": rd.coverage, "ratio": rd.ratio, "ratio_se": rd.ratio_se, "labelled": n_lab}
                if rd.n < MIN_READ:
                    # D-4: unread only because the shipped label covers the fits: listed apart.
                    if rd.n + n_lab >= MIN_READ:
                        out["unread_labelled"].append(f"H {label} n={rd.n} labelled={n_lab}")
                    else:
                        out["unread"].append(f"H {label} n={rd.n}")
                    continue
                if rd.upper95 < CELL_COVERAGE:
                    out["validity_fails"].append(f"H {label} coverage {rd.coverage:.3f} (upper {rd.upper95:.3f})")
                if rd.ratio + 1.2816 * rd.ratio_se < RATIO_FLOOR:
                    out["validity_fails"].append(f"H {label} SE/SD {rd.ratio:.3f}")
    for red, (name, ests, R, clauses) in table.items():
        rows = data.get(name, [])
        detail: dict[str, Any] = {}
        cleared = bool(rows)
        for est in ests:
            truth = c_truth(by_name(name)).get(est)
            fams = sorted({f for r in rows for f in r.get("families", {})})
            got = False
            for fam in fams:
                recs = _candidate_records(_records_of(rows, variant, est, fam), key, tally)
                if not recs or truth is None:
                    continue
                z = arrays(recs, float(truth), None)
                every = np.isfinite(z["lo"]) & np.isfinite(z["hi"])
                rd = reading(z, zlib.crc32(f"{name}|{est}|every".encode()), mask=every)
                n_reg = R * rd.supported_share
                ps = {
                    f"{c.statistic}_{c.side}_{c.bound}": clause_forecast(c, ratio=rd.ratio, ratio_sd=rd.ratio_se, n=rd.n, covered=rd.covered, n_reg=n_reg)
                    for c in clauses
                }
                detail[f"{fam}:{est}"] = {"n": rd.n, "R": R, "ratio": rd.ratio, "ratio_se": rd.ratio_se, "coverage": rd.coverage, "clauses": ps}
                got = True
                if not all(np.isfinite(p) and p >= OWNED_FORECAST for p in ps.values()):
                    cleared = False
            if not got:
                detail[est] = "unread"
                cleared = False
        out["reds"][red] = {"cleared": cleared and red not in ROUTED, "routed": red in ROUTED, "detail": detail}
    return out


def owned_cleared(r: dict[str, Any]) -> dict[str, bool]:
    """Preference (i)'s units (plan 5.6): I3, I5, I6, I7, I9 once each, I1 once per J-band."""
    out = {red: bool(v["cleared"]) for red, v in r["owned"]["reds"].items() if not v["routed"]}
    out.update(r["block_c"]["cleared"])
    return out


def diagnostics(data: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """5.6's per-cell outputs that no candidate moves, read on the k20 records (review 1, S6):
    the quantiles (5, 50, 95, 100%) of the largest calibrated weight over the auto ceiling
    (``max_w``), and from the C2 pieces, per arm, C2's first-order error
    ``|(1 + 2A - B)(1 - 2A + B) - 1|``, the residual share ``s_R = sum gamma^2 R_a / (tv n^2)`` and
    the derived df ``c_S / s_R^2`` (c_S the smallest over the arms). Block C's compact records
    keep no pieces, so these read S', W and H; ``shares_read`` false records are counted (m9).
    """
    q = (0.05, 0.5, 0.95, 1.0)
    out: dict[str, Any] = {}
    for name, rows in data.items():
        if name.startswith("C:"):
            continue
        per: dict[str, dict[str, list[float]]] = {}
        for r in rows:
            for fam, v, recs in _records(r):
                if v != "k20":
                    continue
                for est, rec in recs.items():
                    d = per.setdefault(f"{fam}:{est}" if fam else est, {"max_w": [], "c2_err": [], "s_R": [], "df": [], "sr_false": []})
                    mw = rec.get("max_w")
                    if mw is not None and np.isfinite(float(mw)):
                        d["max_w"].append(float(mw))
                    if rec.get("sr") is not None:
                        d["sr_false"].append(float(not rec["sr"]))
                    arms = rec.get("arms") or []
                    if not arms:
                        continue
                    for a in arms:
                        A, B = float(a[0]), float(a[1])
                        d["c2_err"].append(abs((1 + 2 * A - B) * (1 - 2 * A + B) - 1))
                    # R_a is the summed squared residual part (w h e)^2 and tv the variance of
                    # the mean, so the share divides by tv n^2. Records written before ``n`` was
                    # kept read nan.
                    tv = float(rec.get("tv") or math.nan) * float(rec.get("n") or math.nan) ** 2
                    resid = sum(float(a[4]) ** 2 * float(a[3]) for a in arms)
                    s_r = resid / tv if np.isfinite(tv) and tv > 0 else math.nan
                    d["s_R"].append(s_r)
                    c_s = min(float(a[2]) for a in arms)
                    d["df"].append(c_s / s_r**2 if np.isfinite(s_r) and s_r > 0 else math.nan)
        cell: dict[str, Any] = {}
        for est, d in per.items():
            item: dict[str, Any] = {}
            for field_, values in d.items():
                v = np.array(values, dtype=float)
                v = v[np.isfinite(v)]
                if field_ == "sr_false":
                    item["shares_unread"] = int(v.sum())
                elif v.size:
                    item[field_] = [float(x) for x in np.quantile(v, q)]
            if item:
                cell[est] = item
        if cell:
            out[name] = cell
    return out


def d7(data: dict[str, list[dict[str, Any]]], key: str, f: float, f_att: float, f_is: float, k: int) -> dict[str, Any]:
    """Step 4: D7's witness rule (F18 plan 4.2; ``d1_select.d7``) at the final constants.

    On each D-F18-2 witness cell, the k-variant's supported coverage under ``key`` against the
    raw variant's, paired over the fits both support: it fires where coverage is under 0.935 and
    raw covers more by over two paired SEs.
    """
    s = d1._study()
    witnesses = d1.witnesses()
    fired, table = [], {}
    for name, rows in data.items():
        if not name.startswith("S:") or name[2:] not in witnesses:
            continue
        truth = _sas_truth(name)
        cf = _cross_fit(name)
        for est in sorted({e for r in rows for e in r["variants"].get(f"k{k}", {})}):
            if est not in truth:
                continue
            fl = floor_of(cf, est, f, f_att, f_is)
            pairs = []
            for r in rows:
                a = r["variants"].get(f"k{k}", {}).get(est)
                b = r["variants"].get("raw", {}).get(est)
                if a is None or b is None:
                    continue
                a, b = candidate_record(a, key), candidate_record(b, key)
                if a is None or b is None:
                    continue
                pairs.append((a, b))
            if not pairs:
                continue
            za = arrays([p[0] for p in pairs], float(truth[est]), fl)
            zb = arrays([p[1] for p in pairs], float(truth[est]), fl)
            ma, mb = s.supported(za), s.supported(zb)
            ca, cb = s.covers(za), s.covers(zb)
            n, kk = int(ma.sum()), int((ma & ca).sum())
            both = ma & mb
            paired = d1._paired(ca[both], cb[both])
            cov = kk / n if n else math.nan
            table[f"{name}:{est}"] = {"coverage": cov, **paired}
            if cov < D7_GATE and paired["gap"] > 2 * paired["se"]:
                fired.append(f"{name}:{est}")
    return {"k": k, "fired": fired, "witnesses": table}


def _steps_1_2(data: dict[str, list[dict[str, Any]]], k: int, cache: dict[Any, Any]) -> dict[str, Any]:
    """Plan 5.6 steps 1 and 2 at ``k``: shape and kappa at b = 0 with the scope after, then
    F, F_att and F_is."""
    out: dict[str, Any] = {}
    shapes = list(SHAPES)
    table: dict[str, Any] = {}
    for shape in shapes:
        for scope in SCOPES:
            key = ckey((shape, scope, B_SELECT))
            table[key] = evaluate(data, key, F_SHIPPED, F_ATT_SHIPPED, F_IS_SHIPPED, k, cache=cache)
    out["candidates"] = {
        key: {kk: v for kk, v in r.items() if kk not in ("block_c", "owned", "readings")}
        | {"cleared": owned_cleared(r), "block_c_bands": r["block_c"]["bands"], "owned": r["owned"]["reds"], "keyed": r["block_c"]["keyed"]}
        for key, r in table.items()
    }
    out["readings"] = {key: r["readings"] for key, r in table.items()}

    def cleared(r: dict[str, Any]) -> int:
        return sum(owned_cleared(r).values())

    def ok(r: dict[str, Any]) -> bool:
        return not r["fails"]

    eligible_shapes = [sh for sh in shapes if ok(table[ckey((sh, "weighted", B_SELECT))]) or ok(table[ckey((sh, "every", B_SELECT))])]

    def best_scope(shape: str) -> str:
        w, e = table[ckey((shape, "weighted", B_SELECT))], table[ckey((shape, "every", B_SELECT))]
        if ok(w) and not (ok(e) and cleared(e) > cleared(w)):
            return "weighted"
        return "every" if ok(e) else "weighted"

    if eligible_shapes:
        ranked = sorted(
            eligible_shapes,
            key=lambda sh: (
                -cleared(table[ckey((sh, best_scope(sh), B_SELECT))]),
                table[ckey((sh, best_scope(sh), B_SELECT))]["mean_ratio"],
                table[ckey((sh, best_scope(sh), B_SELECT))]["added_draws"],
                TIE_ORDER.index(sh),
            ),
        )
        shape = ranked[0]
        scope = best_scope(shape)
        out["chosen_by"] = "rule"
        out["ranking"] = [
            {"shape": sh, "scope": best_scope(sh), "cleared": cleared(table[ckey((sh, best_scope(sh), B_SELECT))]),
             "mean_ratio": table[ckey((sh, best_scope(sh), B_SELECT))]["mean_ratio"],
             "added_draws": table[ckey((sh, best_scope(sh), B_SELECT))]["added_draws"]}
            for sh in ranked
        ]
    else:
        fallback = sorted((len(r["fails"]), r["mean_ratio"], key) for key, r in table.items())
        shape, scope, _ = fallback[0][2].split("|")
        out["chosen_by"] = "return to review: no eligible candidate (fewest failures, then the narrowest)"
    out["shape"], out["scope"], out["b"] = shape, scope, B_SELECT
    key = ckey((shape, scope, B_SELECT))
    out["unread_validity"] = table[key]["unread_validity"]
    # Step 2 reads S' and W only: the floors do not move block C or H.
    sw = ("S", "W")
    notes: list[str] = []

    def passes(ff: float, fa: float, fi: float) -> bool:
        # Rule v3: the monotone checks read the bars restricted to fits at or above each value;
        # rule 3' is a whole-study upper guard and is read at the shipped floors only.
        fails = evaluate(data, key, ff, fa, fi, k, blocks=sw, cache=cache)["fails"]
        return not [x for x in fails if not x.startswith("rule 3'")]

    f = next((x for x in F_GRID if all(passes(y, F_ATT_SHIPPED, F_IS_SHIPPED) for y in F_GRID if y >= x)), None)
    if f is None:
        notes.append("F: no grid value passes")
        f = F_SHIPPED
    f_att = next((x for x in F_ATT_GRID if x >= f and all(passes(f, y, F_IS_SHIPPED) for y in F_ATT_GRID if y >= x)), None)
    if f_att is None:
        notes.append("F_att: no grid value passes")
        f_att = F_ATT_SHIPPED
    f_is = None
    rungs = {}
    for r in F_IS_RUNGS:
        res = evaluate(data, key, f, f_att, r, k, blocks=sw, cache=cache)
        n_is = res["in_sample"][0]
        rungs[f"{r:g}"] = {"in_sample_n": n_is, "fails": len(res["fails"])}
        if n_is < MIN_READ:
            continue  # plan 4.4: a rung whose in-sample reading is under 200 supported fits is unread
        if not res["fails"]:
            f_is = r
            break
    out["f_is_rungs"] = rungs
    if f_is is None:
        notes.append("F_is: no read rung passes")
        f_is = F_IS_SHIPPED
    # D-5, D-6: the floor step's own output is recorded, and the declared floors ship.
    out["floors_by_rule"] = {"F": f, "F_att": f_att, "F_is": f_is, "notes": list(notes)}
    notes = [x for x in notes if not x.startswith(("F_att", "F_is"))]
    out.update(F=f, F_att=F_ATT_DECLARED, F_is=F_IS_DECLARED)
    out["departures"] = DEPARTURES
    shipped = evaluate(data, key, f, F_ATT_DECLARED, F_IS_DECLARED, k, blocks=sw, cache=cache)
    out["fails_at_shipped_floors"] = shipped["fails"]
    if shipped["fails"]:
        notes.append(f"{len(shipped['fails'])} failures at the shipped floors")
    out["floor_notes"] = notes
    if notes:
        out["chosen_by"] = f"return to review: {'; '.join(notes)} (review 1, S8)"
    elif out["chosen_by"] == "rule":
        out["chosen_by"] = "rule v3 (departures D-1..D-6 declared)"
    return out


def select(data: dict[str, list[dict[str, Any]]], stops: list[str] | None = None) -> dict[str, Any]:
    """Plan 5.6 on the dev block: steps 1-2, the k re-read (repeating 1-2 once if k moves), the
    D7 witness rule, and the unread and cap-stop checks (review 1, M2)."""
    cache: dict[Any, Any] = {}
    out: dict[str, Any] = {"rule_version": RULE_VERSION, "departures": DEPARTURES, "cap_stops": stops or []}
    # D-4 holds only where the draws exist: no block H unit may be cap-stopped.
    h_stops = [x for x in out["cap_stops"] if ":H:" in x]
    if h_stops:
        raise SystemExit(f"rule v3: block H cap stops {h_stops}; D-4 does not apply")
    first = _steps_1_2(data, 20, cache)
    out["steps_1_2"] = {kk: v for kk, v in first.items() if kk != "readings"}
    out["readings_k20"] = first["readings"]
    key = ckey((first["shape"], first["scope"], first["b"]))
    # Step 3: D-F18-2's rule over k at the final constants on S', W and C: a k passes when none
    # of D-F18-2's bars fails (``dff2_fails``: its per-reading coverage and SE/SD, the pooled
    # coverage, the unaffected rise; on C the shown-coverage bands). 20 is kept if it passes,
    # else the smallest k that passes (review 1, m10).
    k_reads = {
        kk: evaluate(data, key, first["F"], first["F_att"], first["F_is"], kk, blocks=("S", "W", "C"), cache=cache)["dff2_fails"]
        for kk in K_CANDIDATES
    }
    out["k_reread"] = {kk: len(v) for kk, v in k_reads.items()}
    passing = [kk for kk in K_CANDIDATES if not k_reads[kk]]
    k = 20 if 20 in passing else (min(passing) if passing else 20)
    final = first
    if k != 20:
        again = _steps_1_2(data, k, cache)
        out["steps_1_2_at_k"] = {kk: v for kk, v in again.items() if kk != "readings"}
        key = ckey((again["shape"], again["scope"], again["b"]))
        k_again = [kk for kk in K_CANDIDATES if not evaluate(data, key, again["F"], again["F_att"], again["F_is"], kk, blocks=("S", "W", "C"), cache=cache)["dff2_fails"]]
        if k not in k_again:
            out["k_note"] = "k moved twice: return to review (plan 5.6 step 3)"
        final = again
    out["k"] = k
    for name in ("shape", "scope", "b", "F", "F_att", "F_is", "chosen_by"):
        out[name] = final[name]
    if "k_note" in out:
        out["chosen_by"] = "return to review: " + out["k_note"]
    if not passing:
        out["chosen_by"] = "return to review: no k passes the k_min re-read"
    # O-5's other levels of b at the chosen shape and scope, on S', W and H (block C records
    # b = 0 only: review 1, S5). The b sweep is recorded on k20 alone, so it reads k20 whatever
    # k step 3 chose (impl review 2, R3).
    out["b_reported"] = {
        f"{b:+.1f}": {
            kk: v
            for kk, v in evaluate(data, ckey((out["shape"], out["scope"], b)), out["F"], out["F_att"], out["F_is"], 20, blocks=("S", "W", "H"), cache=cache).items()
            if kk in ("fails", "pooled_coverage", "mean_ratio", "unread")
        }
        for b in B_REPORTED
    }
    res = evaluate(data, key, out["F"], out["F_att"], out["F_is"], k, cache=cache)
    out["final"] = {kk: v for kk, v in res.items() if kk not in ("block_c", "owned", "readings")}
    out["final"]["cleared"] = owned_cleared(res)
    out["final"]["owned"] = res["owned"]
    out["final"]["block_c"] = {kk: v for kk, v in res["block_c"].items()}
    if res["fails"]:
        out["chosen_by"] = f"return to review: {len(res['fails'])} failures at the final constants"
    # Step 6 (card O-2): the few-cluster clause 2 at J <= 6.
    j6 = res["block_c"]["j_le_6_forecast_min"]
    out["o2_trigger"] = {"j_le_6_forecast_min": j6, "fires": not (np.isfinite(j6) and j6 >= OWNED_FORECAST)}
    out["d7"] = d7(data, key, out["F"], out["F_att"], out["F_is"], k)
    if out["d7"]["fired"]:
        out["chosen_by"] = f"return to review: D7 fired on {out['d7']['fired']}"
    out["diagnostics"] = diagnostics(data)
    unread = res["unread_validity"]
    if unread or out["cap_stops"]:
        # Review 1, M2: an unread validity cell or a cap stop makes every candidate ineligible on
        # its band, so nothing is chosen by the rule.
        out["chosen_by"] = f"return to review: {len(unread)} unread validity readings, {len(out['cap_stops'])} cap-stopped units"
    out["unread_validity"] = unread
    out["unread_labelled"] = res.get("unread_labelled", [])
    return out


def selftest() -> dict[str, Any]:
    """Synthetic witnesses of the clause forecasts (review 1, B1; rule v3's plug-in, D-3): a
    calibration ratio at 1.06 with bootstrap SD 0.03 is not cleared at I6's registered R; a
    coverage of 0.985 fails I6's upper coverage side; a reading at ratio 1.00 and coverage 0.95
    clears every I6 clause; and the upper ratio clause is the lower one mirrored."""
    R = owned_table()["I6"][2]
    n = 600

    def p(clause: Clause, ratio: float, covered: int) -> float:
        return clause_forecast(clause, ratio=ratio, ratio_sd=0.03, n=n, covered=covered, n_reg=R)

    lo, up = CALIBRATION_CLAUSES[0], CALIBRATION_CLAUSES[1]
    cov_up = CALIBRATION_CLAUSES[3]
    out = {
        "ratio_1.06_upper": p(up, 1.06, 570),
        "coverage_0.985_upper": p(cov_up, 1.00, round(0.985 * n)),
        "clean_min": min(p(c, 1.00, 570) for c in CALIBRATION_CLAUSES),
        "upper_at_1.03": p(up, 1.03, 570),
    }
    assert out["ratio_1.06_upper"] < OWNED_FORECAST, out
    assert out["coverage_0.985_upper"] < OWNED_FORECAST, out
    assert out["clean_min"] >= OWNED_FORECAST, out
    # 1.03 sits 0.04 under the upper bound 1.07, as 0.97 sits 0.04 over the lower bound 0.93.
    assert abs(p(lo, 0.97, 570) - out["upper_at_1.03"]) < 1e-12, out
    return out


# ---------------------------------------------------------------------------------------------
# Fresh pilots (plan 5.7; ``pilots-brief.md``). Run at the 5e library commit after the selection,
# on a seed stream no selection read; nothing here reselects.

#: The fresh stream ``[18, 7, root, rep]`` (plan 5.7), beside ``dev`` (5) and ``held`` (6).
FRESH_SEED: int = 7
BLOCK_SEEDS.setdefault("fresh", FRESH_SEED)
d1.BLOCKS.setdefault("fresh", FRESH_SEED)

#: Wave 1, ``cell: draws``: the five scale cells at 1,200 (their filed forecast reads these
#: draws alone); at 2,400, ``ladder_n4000`` and ``A3_ATT`` (held plug-in under 0.90 at the
#: declared R, plan 5.7), ``IS_S0.03_3`` (the step 5c read), and ``L0.04_id`` and
#: ``ATT30_0.6_noid``, whose held predictive pass cannot reach 0.95 by N_max (step 7 sizes on the
#: predictive form, ``diagnosis-5c.md`` section 6; ``results-v3.md``). Their forecasts read held
#: and fresh draws together.
PILOT_WAVE1: dict[str, int] = {
    "S:scale_L0.0065_id": 1200,
    "S:scale_L0.0065_noid": 1200,
    "S:scale_IS": 1200,
    "S:scale_rigidQ": 1200,
    "S:scale_noise30": 1200,
    "W:ladder_n4000": 2400,
    "W:A3_ATT": 2400,
    "S:IS_S0.03_3": 2400,
    "S:L0.04_id": 2400,
    "S:ATT30_0.6_noid": 2400,
}
#: Wave 2 adds draws 1,200-2,399 to each flagged scale cell (``pilot-read``'s ``wave2``, committed
#: as ``pilots-wave2.json``), at most
#: three cells (plan 5.8).
PILOT_WAVE2_FROM, PILOT_WAVE2_TO, PILOT_WAVE2_MAX = 1200, 2400, 3
#: Each wave's cap in core-hours over every shard (``pilots-brief.md``): about 1.25 times the
#: planning cost, 14.4 for wave 1 and at most 4.6 for wave 2 (three of the costliest scale cells).
PILOT_CAPS: dict[str, float] = {"1": 18.0, "2": 6.0}
SCALE_CELLS: tuple[str, ...] = tuple(f"S:{c}" for c in d1.SCALE_COST)


def pilot_units(out_dir: str, wave: str) -> list[tuple[tuple[Any, ...], float, int]]:
    """The fresh units of a wave, 25 draws each: wave 1 every cell of :data:`PILOT_WAVE1` from
    draw 0; wave 2 the flagged scale cells of ``pilots-wave2.json`` in this folder (the row thread
    commits it from ``pilot-read``'s ``wave2``), draws 1,200-2,399, so
    the two waves never share a unit and each shard keeps its wave-1 split."""
    if wave == "1":
        spans = {name: (0, n) for name, n in PILOT_WAVE1.items()}
    else:
        flagged = json.loads((HERE / "pilots-wave2.json").read_text())
        if len(flagged) > PILOT_WAVE2_MAX or not set(flagged) <= set(SCALE_CELLS):
            raise SystemExit(f"pilots-wave2.json must list at most {PILOT_WAVE2_MAX} scale cells: {flagged}")
        spans = {name: (PILOT_WAVE2_FROM, PILOT_WAVE2_TO) for name in flagged}
    out = []
    for name, (lo, hi) in spans.items():
        cell = by_name(name)
        for a in range(lo, hi, UNIT):
            b = min(hi, a + UNIT)
            out.append((("fresh", name, a, b, out_dir, 0), cell.cost * (b - a), 0))
    return out


def pilot(wave: str, i: int, k: int, jobs: int, out_dir: str) -> None:
    """Shard ``i`` of ``k`` of a pilot wave, as ``run`` runs a block, stopping at the wave's cap
    share (:data:`PILOT_CAPS`)."""
    tasks = [task for task, _, _ in shard(pilot_units(out_dir, wave), i, k)]
    cap = PILOT_CAPS[wave] * 3600.0 / k
    used = spent(out_dir, tasks)
    print(f"pilot wave {wave} shard {i}/{k}: {len(tasks)} units, cap share {cap / 3600:.1f} core-h, spent {used / 3600:.2f}", flush=True)
    stopped: list[str] = []
    with ProcessPoolExecutor(jobs) as ex:
        pending = list(tasks)
        while pending and used < cap:
            batch, pending = pending[: jobs * 2], pending[jobs * 2 :]
            share = (cap - used) / max(len(batch), 1)
            for name, sub, a, b, secs, cost, complete in ex.map(_unit, [(*t, share) for t in batch]):
                used += cost
                print(f"pilot {sub} {name} [{a},{b}) {secs:.0f}s; spent {used / 3600:.2f} core-h", flush=True)
                if not complete:
                    stopped.append(f"{sub}:{name}[{a},{b}) partial")
        stopped += [f"{t[0]}:{t[1]}[{t[2]},{t[3]})" for t in pending]
    if stopped:
        print(f"CAP STOP pilot wave {wave} shard {i}: {len(stopped)} units unread", flush=True)
        Path(out_dir, f"cap-stop-pilot-{wave}-{i}.json").write_text(json.dumps(stopped, indent=1))


def _predictive(r: Reading, N: float, ratio_gated: bool) -> float:
    """The predictive form (``sparse_arm_support.p_coverage`` x ``p_ratio``) at ``N``."""
    s = d1._study()
    if r.n < MIN_READ or not np.isfinite(r.ratio):
        return math.nan
    Ns = max(int(round(N * r.supported_share)), 1)
    p = s.p_coverage(r.covered, r.n, Ns)
    if ratio_gated:
        p *= s.p_ratio(r.ratio, r.ratio_se, r.n, Ns)
    return float(p)


def _pilot_readings(data: dict[str, list[dict[str, Any]]], key: str, f: float, f_att: float, f_is: float, k: int) -> dict[str, Reading]:
    """The pilot cells' readings, built as :func:`evaluate` builds its S' and W readings."""
    s = d1._study()
    variant = f"k{k}"
    tally: dict[str, int] = {}
    out: dict[str, Reading] = {}
    for name, rows in data.items():
        if name not in PILOT_WAVE1:
            continue
        truth = _sas_truth(name)
        cf = _cross_fit(name)
        for est in sorted({e for r in rows for e in r["variants"].get(variant, {})}):
            if est not in truth:
                continue
            recs = _candidate_records(_records_of(rows, variant, est), key, tally)
            z = arrays(recs, float(truth[est]), floor_of(cf, est, f, f_att, f_is))
            out[f"{name}:{est}"] = reading(z, s.boot_seed(name, est))
    return out


def pilot_read(constants_: dict[str, Any], held: list[str], fresh: list[str]) -> dict[str, Any]:
    """Every pilot reading at the shipped constants (plan 5.7): a scale cell on fresh draws
    alone, every other reading on held and fresh together. Each reports its plug-in (B-1, plan
    6.2) and predictive pass at the declared R, the N the plug-in sizes to 0.90 and the N the
    predictive form sizes to 0.95 (step 7's sizing, ``diagnosis-5c.md`` section 6), both up to
    the reading's N_max. A scale reading whose plug-in at its declared R is under 0.90 is
    flagged; ``wave2`` lists at most three flagged cells, the lowest first."""
    key = ckey((constants_["shape"], constants_["scope"], float(constants_.get("b", 0.0))))
    args = (key, constants_["F"], constants_["F_att"], constants_["F_is"], int(constants_.get("k", 20)))
    # Only the pilot cells' units are loaded: a full held load holds block C too (several GB).
    import tempfile

    scratch = Path(tempfile.mkdtemp(prefix="pilot-read-"))
    roots = []
    for i, (root_, subs) in enumerate([*((r, ("held",)) for r in held), *((r, ("fresh",)) for r in fresh)]):
        for sub in subs:
            (scratch / str(i) / sub).mkdir(parents=True, exist_ok=True)
            for path in (Path(root_) / sub).glob("*.jsonl*"):
                stem = path.name.rsplit(".", 3 if path.suffix == ".gz" else 2)[0]
                if stem.replace("~", ":") in PILOT_WAVE1:
                    (scratch / str(i) / sub / path.name).symlink_to(path.resolve())
        roots.append(str(scratch / str(i)))
    fresh_only = load(roots[len(held):], ["fresh"])
    pooled = load(roots, ["held", "fresh"])
    out: dict[str, Any] = {"key": key, "readings": [], "flagged": [], "wave2": []}
    reads = {label: _pilot_readings(data, *args) for label, data in (("fresh", fresh_only), ("pooled", pooled))}
    flagged = []
    for cell, est, gated, declared, n_max in gated_readings():
        if cell not in PILOT_WAVE1:
            continue
        source = "fresh" if cell in SCALE_CELLS else "pooled"
        rd = reads[source].get(f"{cell}:{est}")
        row: dict[str, Any] = {"reading": f"{cell}:{est}", "source": source, "declared": declared, "N_max": n_max}
        if rd is None or rd.n < MIN_READ:
            row["unread"] = True
            out["readings"].append(row)
            continue
        plug = _plugin(rd, declared, gated)
        sized = _sized_n(rd, declared, gated, n_max)
        pred_n = next((N for N in range(declared, n_max + 1, 400) if _predictive(rd, N, gated) >= 0.95), None)
        row.update(
            n=rd.n, coverage=rd.coverage, ratio=rd.ratio, ratio_se=rd.ratio_se, supported_share=rd.supported_share,
            plugin_at_declared=plug, predictive_at_declared=_predictive(rd, declared, gated),
            plugin_sized_N=sized, predictive_sized_N_95=pred_n,
        )
        if cell in SCALE_CELLS and plug < B1_PASS:
            flagged.append((plug, cell))
            out["flagged"].append(row["reading"])
        out["readings"].append(row)
    cells_ = []
    for _, cell in sorted(flagged):
        if cell not in cells_:
            cells_.append(cell)
    out["wave2"] = cells_[:PILOT_WAVE2_MAX]
    out["wave2_overflow"] = cells_[PILOT_WAVE2_MAX:]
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
        names = tuple(argv[4].split(",")) if len(argv) > 4 else ("W_heavy", "W_heavy_cl")
        print(heavy_probe([float(x) for x in argv[1].split(",")], int(argv[2]), int(argv[3]) if len(argv) > 3 else 4, names))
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
    elif cmd == "selftest":
        print(json.dumps(selftest(), indent=1))
    elif cmd == "select":
        # Selection reads dev only, so only a dev unit's cap stop makes it ineligible; held
        # stops are listed for the held read (step 5c read).
        stops = cap_stops(argv[2:])
        report: dict[str, Any] = {}
        data = load(argv[2:], ["dev"], report=report)
        verdict = select(data, [s for s in stops if ": dev:" in s])
        verdict["load"] = report
        verdict["held_cap_stops"] = [s for s in stops if ": held:" in s]
        Path(argv[1]).write_text(json.dumps(verdict, indent=1, default=str))
        Path(argv[1]).with_name("d7.json").write_text(json.dumps(verdict["d7"], indent=1, default=str))
        print(json.dumps({k: verdict[k] for k in ("shape", "scope", "b", "F", "F_att", "F_is", "k", "chosen_by")}, indent=1))
    elif cmd == "forecast":
        constants_ = json.loads(Path(argv[1]).read_text())
        report = {}
        data = load(argv[3:], ["held"], report=report)
        key = ckey((constants_["shape"], constants_["scope"], float(constants_.get("b", 0.0))))
        res = evaluate(data, key, constants_["F"], constants_["F_att"], constants_["F_is"], int(constants_.get("k", 20)))
        res["load"] = report
        # The held units a cap stop left unread: the held read covers what is present.
        res["held_cap_stops"] = [s for s in cap_stops(argv[3:]) if ": held:" in s]
        Path(argv[2]).write_text(json.dumps(res, indent=1, default=str))
        print(f"{len(res['fails'])} held failures; {len(res['unread'])} unread")
    elif cmd == "pilot":
        pilot(argv[1], int(argv[2]), int(argv[3]), int(argv[4]), argv[5])
    elif cmd == "pilot-read":
        constants_ = json.loads(Path(argv[1]).read_text())
        sep = argv.index("--")
        res = pilot_read(constants_, argv[3:sep], argv[sep + 1 :])
        Path(argv[2]).write_text(json.dumps(res, indent=1, default=str))
        print(json.dumps({k: res[k] for k in ("flagged", "wave2", "wave2_overflow")}, indent=1))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    main(sys.argv[1:])
