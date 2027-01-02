"""X138 p03d: fit the algorithm-shaped cost forms of plan A2 to the p02d grid, freeze them,
and (once, with ``--final``) gate them on the sealed designs.

Usage (from the plans repository root):

    python rows/X138/probes/p03d_fit.py --records DIR [--queue QUEUE.json] [--out DIR]
        [--tmle SRC] [--laptop LAPTOP.jsonl] [--smoke]
    python rows/X138/probes/p03d_fit.py --records DIR --out DIR --final
    python rows/X138/probes/p03d_fit.py --records DIR --state-only [--discarded-as-pass]

Rev 7.0 (plan-a1-rev7.md sections 2 and 4): the state table of ``p02c_state.py`` is fitted on
``grid.jsonl`` and the ledger; it must reproduce the harness's ``state_final`` line (retained
windows and table hash). V1 and the slope check, with their mutation controls, run on grid
records before the freeze; a V1 failure refuses the freeze. Rev 7.1 (review 11): the slope
check is reported only and gates nothing. Every retained measurement (grid,
triples at every k, and under ``--final`` the sealed file) has CPU and wall divided by its
window's ``S(w, m)``; filler fits and dropped cells enter no cell. ``--final`` gates on adjusted
sealed medians and on raw ones against the same predictions; a pair is priced only when both
pass. ``--state-only`` prints the state table and checks of any records directory, including a
stopped one, and writes nothing.

Fit mode reads ``grid.jsonl``, ``progress.jsonl`` and ``sealed.sha256`` (the hash file only) from
``--records`` and ``queue.json`` from ``--queue``; it never opens ``blind-d.jsonl``. It writes
``p03d-frozen.json`` and ``p03d-fit.txt`` to ``--out`` and prints the ``COSTS`` literal.
``--final`` reads the frozen file, checks its hash, the grid hash and ``sealed.sha256`` against
``blind-d.jsonl``, and only then reads ``blind-d.jsonl``. It writes ``p03d-results.txt`` and
``p03d-results.json``. Nothing is refitted under ``--final``.

Rules (plan-a1-rev6.md, sections 2-5, as amended by rev 7.0):
- Only measurements from retained windows enter anything: status ``pass``, no ``state_exclude``,
  estimable and inside the band at the final state fit. A cell is a queue cell at one thread
  count; its value is the median of its adjusted measurements (CPU seconds, and wall for
  threads). A run with a ``stop`` event or without ``finish`` is not fitted, except
  under ``--smoke``, whose frozen file ``--final`` refuses.
- Every coefficient is ``exp(theta)``, theta in [-40, 5]; exponents have their stated bounds.
  Least squares on log seconds, one observation per cell, equal weights.
- 20 starts from ``x138-p03d-starts`` (member, task, candidate): the moment start (exponents at
  their midpoints; theta_j the median over cells with x_j > 0 of log(s / (K x_j))) and 19 draws
  of theta within +-6.91 of it and exponents uniform in their bounds. Winner: lowest cost with
  status > 0 and column-scaled Jacobian condition below 1e8. Starts within 1e-6 relative cost of
  the winner must agree within 2% on every prediction, else the candidate is dropped.
- RF4 and LB have no fallback. Report scores and boundary optima.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import itertools
import json
import math
import statistics
import sys
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares, nnls

PROBES = Path(__file__).resolve().parent
ROOT = PROBES.parents[2]
sys.path.insert(0, str(PROBES))

import p02c_state as SM
import p02d_calibrate as harness

PLAN = "A2 rev 2"
PIN = harness.PIN
STARTS = "x138-p03d-starts"
N_STARTS = 20
DECADES = 6.91
THETA = (-40.0, 5.0)
COND_MAX = 1e8
COST_TIE = 1e-6
AGREE_PRED = 1.02
REL = 0.10
TOL = 1.5
COUNT_BAR = 2.25
LAPTOP_AGREE = 1.25
LADDER = (2, 3, 4, 6, 10)
TOP_TRAIN = 30_000
CALIBRATED_ROWS = 90_000
CEIL_EPOCHS = 66_000  # 2000 x (8 x 5 x 0.8 + 1)
C_EPOCHS = 5_000  # E / n
U_EPOCHS = 200
DIGITS = 7


def band(ratio: float) -> bool:
    return 1 / TOL <= ratio <= TOL


# ------------------------------------------------------------------------------------------
# Reference forms. The literal printed for COSTS is built from these; a literal is checked by
# evaluating it (here, and in tmle's _cost when that module defines every name) and comparing
# its seconds with the fitted predictions.
# ------------------------------------------------------------------------------------------

Shape = tuple[int, int, int, int]  # binary, coded, mid, dense
Factor = tuple[tuple[float, float], ...]


def _width(shape) -> float:
    return float(sum(shape))


@dataclass(frozen=True)
class Boosting:
    """Form H: ``f0 + f1 n + sum_j w_j (a_j + b_j n)`` over binary, coded, mid, dense."""

    f0: float
    f1: float
    a: tuple[float, float, float, float]
    b: tuple[float, float, float, float]

    def seconds(self, rows: float, shape: Shape, prevalence: float = 0.5) -> float:
        return (
            self.f0
            + self.f1 * rows
            + sum(
                w * (a + b * rows)
                for w, a, b in zip(shape, self.a, self.b, strict=True)
            )
        )

    def components(self, rows: float, shape: Shape) -> tuple[float, ...]:
        return (
            self.f0 + self.f1 * rows,
            *(
                w * (a + b * rows)
                for w, a, b in zip(shape, self.a, self.b, strict=True)
            ),
        )


@dataclass(frozen=True)
class Forest:
    f0: float
    f1: float
    beta: float
    a: tuple
    r: str
    e: tuple
    u: float = 0.0

    def seconds(self, rows, shape, prevalence=0.5):
        b, c, m, d = shape
        q = max(0.0784, 4 * prevalence * (1 - prevalence))
        w = (b, c, m, d * (1 - self.u * math.sqrt(d / 106) * math.log(q)))
        L = math.log2(max(rows, 20) / 10)
        return (
            self.f0
            + self.f1 * rows
            + rows
            * sum(shape) ** (self.beta - 1)
            * sum(x * a * L**e for x, a, e in zip(w, self.a, self.e, strict=True))
        )


@dataclass(frozen=True)
class LassoLogistic:
    """``f0 + f1 n + c n p + ch n p / v``, ``v = 0.8 n min(pi, 1 - pi) / p``; priced for v >= v0.

    LC1 has ``ch = 0``; LC5 (``c n p (1 + h / v)``) has ``f0 = f1 = 0`` and ``ch = c h``.
    ``ceiling`` is ``(c_max, u_max)``, the bound ``(66000 c_max + u_max) n p`` below v0, or None
    when the grid check on it failed.
    """

    f0: float
    f1: float
    c: float
    ch: float
    v0: float
    ceiling: tuple[float, float] | None = None

    @staticmethod
    def v(rows: float, shape: Shape, prevalence: float) -> float:
        return 0.8 * rows * min(prevalence, 1 - prevalence) / _width(shape)

    def seconds(self, rows: float, shape: Shape, prevalence: float = 0.5) -> float:
        p = _width(shape)
        out = self.f0 + self.f1 * rows + self.c * rows * p
        if self.ch:
            out += self.ch * rows * p / self.v(rows, shape, prevalence)
        return out

    def bound(self, rows: float, shape: Shape) -> float | None:
        if self.ceiling is None:
            return None
        return (CEIL_EPOCHS * self.ceiling[0] + self.ceiling[1]) * rows * _width(shape)


@dataclass(frozen=True)
class LassoLinear:
    """``f0 + n (a + b p + g p^2) + d p^2 + e p(p + binary) / (kappa - 1)``, kappa = 0.8 n / p >= kappa_min."""

    f0: float
    a: float
    b: float
    g: float
    d: float
    e: float
    kappa_min: float
    premium: bool = True

    def seconds(self, rows: float, shape: Shape, prevalence: float = 0.5) -> float:
        p = _width(shape)
        out = self.f0 + rows * (self.a + self.b * p + self.g * p * p) + self.d * p * p
        if self.e:
            out += self.e * p * (p + shape[0] * self.premium) / (0.8 * rows / p - 1)
        return out


@dataclass(frozen=True)
class Delta:
    """Boosting's thread term: ``g0 + sum_j w_j (u_j + t_j n)``, added to the one-thread price."""

    g0: float
    u: tuple[float, float, float, float]
    t: tuple[float, float, float, float]

    def seconds(self, rows: float, shape: Shape) -> float:
        return self.g0 + sum(
            w * (u + t * rows) for w, u, t in zip(shape, self.u, self.t, strict=True)
        )


@dataclass(frozen=True)
class Relative:
    """Laptop k > 4: ``sum_j (1 + rho_j) C_j`` over the one-thread H components."""

    rho0: float
    rho: tuple[float, float, float, float]


def _interp(points: Factor, rows: float) -> float:
    if len(points) == 1 or rows <= points[0][0]:
        return points[0][1]
    if rows >= points[-1][0]:
        return points[-1][1]
    for (r0, f0), (r1, f1) in itertools.pairwise(points):
        if rows <= r1:
            t = (math.log(rows) - math.log(r0)) / (math.log(r1) - math.log(r0))
            return math.exp((1 - t) * math.log(f0) + t * math.log(f1))
    return points[-1][1]


@dataclass(frozen=True)
class MemberCost:
    """One member's price: the one-thread form times ``(4 pi (1 - pi))^h``, and its thread terms.

    At ``k`` threads: boosting adds ``cpu_delta[k]`` / ``wall_delta[k]`` (or applies the laptop
    ``*_relative[k]``); the forest keeps CPU and has wall ``max(s_1 / k, w0 + w1 p)``; the lasso
    classifier scales by the ``(rows, factor)`` points; the lasso regressor adds ``*_offset[k]``.
    """

    cpu: object
    h: float = 0.0
    cpu_delta: dict = field(default_factory=dict)
    wall_delta: dict = field(default_factory=dict)
    cpu_relative: dict = field(default_factory=dict)
    wall_relative: dict = field(default_factory=dict)
    wall_floor: dict = field(default_factory=dict)
    cpu_factor: dict = field(default_factory=dict)
    wall_factor: dict = field(default_factory=dict)
    cpu_offset: dict = field(default_factory=dict)
    wall_offset: dict = field(default_factory=dict)

    def one(self, rows: float, shape: Shape, prevalence: float = 0.5) -> float:
        s = self.cpu.seconds(rows, shape, prevalence)
        if self.h:
            s *= max(0.0784, 4 * prevalence * (1 - prevalence)) ** self.h
        return s

    def seconds(
        self, rows: float, shape: Shape, threads: int = 1, prevalence: float = 0.5
    ) -> tuple[float, float]:
        k = int(threads)
        s1 = self.one(rows, shape, prevalence)
        if k == 1:
            return s1, s1
        if k in self.cpu_delta:
            return (
                s1 + self.cpu_delta[k].seconds(rows, shape),
                s1 + self.wall_delta[k].seconds(rows, shape),
            )
        if k in self.cpu_relative:
            comps = self.cpu.components(rows, shape)
            scale = s1 / sum(comps)

            def rel(r: Relative) -> float:
                return scale * sum(
                    (1 + q) * c for q, c in zip((r.rho0, *r.rho), comps, strict=True)
                )

            return rel(self.cpu_relative[k]), rel(self.wall_relative[k])
        if k in self.wall_floor:
            w0, w1 = self.wall_floor[k]
            return s1, max(s1 / k, w0 + w1 * _width(shape))
        if k in self.cpu_factor:
            return (
                s1 * _interp(self.cpu_factor[k], rows),
                s1 * _interp(self.wall_factor[k], rows),
            )
        if k in self.cpu_offset:
            return s1 + self.cpu_offset[k], s1 + self.wall_offset[k]
        raise KeyError(f"no model at {k} threads")


REFERENCE = {
    c.__name__: c
    for c in (Boosting, Forest, LassoLogistic, LassoLinear, Delta, Relative, MemberCost)
}


def g(v: float) -> str:
    return repr(float(f"{float(v):.{DIGITS}g}"))


def tup(vs) -> str:
    return "(" + ", ".join(g(v) for v in vs) + ")"


# ------------------------------------------------------------------------------------------
# Records -> cells
# ------------------------------------------------------------------------------------------


def read_jsonl(path: Path) -> list[dict]:
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_state(progress: list[dict]) -> dict:
    events = [e.get("ev") for e in progress]
    closes = {
        e["window"]: e["status"] for e in progress if e.get("ev") == "window_close"
    }
    return {
        "finished": "finish" in events,
        "stopped": "stop" in events,
        "stop_reasons": [e.get("reason") for e in progress if e.get("ev") == "stop"],
        "windows": closes,
        "passing": sorted(w for w, s in closes.items() if s == "pass"),
        "trimmed": sorted(
            c for e in progress if e.get("ev") == "trim" for c in e["cells"]
        ),
    }


def parse_design(key: str) -> dict:
    parts = key.split("|")
    if parts[0] == "engine":
        return {"family": "engine", "name": parts[1], "nominal_pi": None, "shape": None}
    pi = parts[4][2:]
    return {
        "family": parts[1],
        "rows": int(parts[2][1:]),
        "shape": tuple(int(x) for x in parts[3][1:].split("-")),
        "nominal_pi": None if pi == "-" else float(pi),
    }


def cells_of(
    records: list[dict],
    retained: set[int],
    table: dict | None = None,
    dropped: frozenset[str] = frozenset(),
) -> list[dict]:
    """Cells of the retained windows' records. With ``table`` ({window: {member: S}}) CPU and
    wall are divided by ``S``; ``cpu_raw`` and ``wall_raw`` are the unadjusted medians. Filler
    fits and dropped cells enter no cell. A retained record whose window has no table entry is
    refused."""
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in records:
        if r["window"] in retained and not r.get("filler") and r["cell"] not in dropped:
            groups[(r["cell"], r["threads"])].append(r)
    out = []
    for (cell, k), rs in sorted(groups.items()):
        r0 = rs[0]
        cls = r0["task"] == "classification"
        if table is not None:
            missing = [r["window"] for r in rs if str(r["window"]) not in table]
            if missing:
                raise SystemExit(
                    f"retained window(s) {sorted(set(missing))} have no state entry"
                )
            s = [table[str(r["window"])][r["member"]] for r in rs]
        else:
            s = [1.0] * len(rs)
        out.append(
            {
                "cell": cell,
                "k": k,
                "kind": r0["kind"],
                "task": r0["task"],
                "member": r0["member"],
                "design": r0["design"],
                **parse_design(r0["design"]),
                "rows": int(r0["rows"]),
                "counts": tuple(int(c) for c in r0["counts"]),
                "prev": statistics.median(r["observed_prev"] for r in rs)
                if cls
                else 0.5,
                "cpu": statistics.median(r["cpu_s"] / f for r, f in zip(rs, s)),
                "wall": statistics.median(r["wall_s"] / f for r, f in zip(rs, s)),
                "cpu_raw": statistics.median(r["cpu_s"] for r in rs),
                "wall_raw": statistics.median(r["wall_s"] for r in rs),
                "adjusted": [r["cpu_s"] / f for r, f in zip(rs, s)],
                "m": len(rs),
                "records": rs,
            }
        )
    return out


# ------------------------------------------------------------------------------------------
# Rev 7.0: the state table and its checks (p02c_state.py; grid and ledger only)
# ------------------------------------------------------------------------------------------


def state_config(progress: list[dict], queue: dict) -> dict:
    """The run's state configuration from its launch line; a pre-7.0 ledger (attempts 1-3,
    ``--state-only`` only) takes the rev 7.0 defaults for its mode."""
    launch = next((e for e in progress if e.get("ev") == "launch"), {})
    if "config" in launch:
        return launch["config"]
    base = SM.STATE_DRY if queue["mode"] == "dry" else SM.STATE_REAL
    return {**base, **queue["config"]}


def state_table(
    records: list[dict],
    progress: list[dict],
    cfg: dict,
    discarded_as_pass: bool = False,
) -> dict:
    """Rev 7.0 section 3.4-3.5: the final state fit on all pass windows; candidates are pass
    windows without ``state_exclude``; retained are the estimable candidates inside the band,
    with ``S`` re-anchored on their median."""
    status = SM.window_status(progress)
    ok = ("pass", "discarded") if discarded_as_pass else ("pass",)
    passing = {w for w, s in status.items() if s in ok}
    pre = sorted(
        {w for e in progress if e.get("ev") == "state_exclude" for w in e["windows"]}
    )
    cand = sorted(passing - set(pre))
    st = SM.fit_state(records, passing, cfg)
    retained = [w for w in cand if w in st["table"] and SM.in_band(st["table"][w], cfg)]
    st = SM.reanchor(st, retained)
    excluded = {
        **{str(w): "state_exclude" for w in pre},
        **{
            str(w): ("band" if w in st["table"] else "not estimable")
            for w in cand
            if w not in retained
        },
    }
    return {
        "state": st,
        "passing": sorted(passing),
        "candidates": cand,
        "retained": retained,
        "disconnected": [w for w in cand if w in st["disconnected"]],
        "excluded": excluded,
        "table": {str(w): st["table"][w] for w in retained},
        "table_sha256": SM.table_sha256({w: st["table"][w] for w in retained}),
    }


def spell_share(records: list[dict], retained: list[int], table: dict) -> dict:
    """Per retained window, the share of single-thread grid fits more than 1.15x above their
    cell's adjusted value (reported, gates nothing)."""
    rs = [
        r
        for r in records
        if r["window"] in retained and r["threads"] == 1 and not r.get("filler")
    ]
    adj = defaultdict(list)
    for r in rs:
        adj[r["cell"]].append(r["cpu_s"] / table[str(r["window"])][r["member"]])
    med = {c: statistics.median(v) for c, v in adj.items()}
    hit, n = defaultdict(int), defaultdict(int)
    for r in rs:
        if len(adj[r["cell"]]) < 2:
            continue
        n[r["window"]] += 1
        hit[r["window"]] += (
            r["cpu_s"] / table[str(r["window"])][r["member"]] > 1.15 * med[r["cell"]]
        )
    return {str(w): round(hit[w] / n[w], 4) for w in sorted(n)}


def level_a(sentinels: list[dict]) -> dict:
    """``a(m)``: the median over window boundary sets of reading over the burn-in reference."""
    ref = next(
        (r["reference"] for r in sentinels if r.get("type") == "reference"), None
    )
    if ref is None:
        return {}
    sets = [
        r for r in sentinels if r.get("type") == "set" and r.get("phase") == "window"
    ]
    return {
        m: statistics.median(r["readings"][m] / ref[m] for r in sets) if sets else None
        for m in SM.MEMBERS
    }


def state_report(ts: dict, validity: dict | None) -> list[str]:
    st = ts["state"]
    out = [
        (
            f"state: pass windows {len(ts['passing'])}, candidates {len(ts['candidates'])}, "
            f"retained {len(ts['retained'])}, excluded {ts['excluded'] or 'none'}, "
            f"disconnected {ts['disconnected'] or 'none'}; repeat records {st['records']}; "
            f"table sha256 {ts['table_sha256']}"
        )
    ]
    for w in sorted(st["table"]):
        row = st["table"][w]
        tag = "retained" if w in ts["retained"] else ts["excluded"].get(str(w), "")
        out.append(
            f"  window {w}: "
            + ", ".join(
                f"{m[:6]} {row[m]:.3f} ({st['source'][w][m][0]}, n {st['n'][w][m]})"
                for m in SM.MEMBERS
            )
            + f"; median {statistics.median(row.values()):.3f} {tag}"
        )
    if validity:
        for d in validity["v1"]["directions"]:
            out.append(
                f"  V1 direction {d['direction']}: {d['strata']} strata, rms "
                f"{d['rms']}, max |median| {d['max_abs']}"
            )
        out.append(
            f"  V1 {'PASS' if validity['v1']['pass'] else 'FAIL'}; inverted-table "
            f"mutation {'fails' if validity['mutation_v1_inverted']['failed'] else 'PASSES'}"
            f" (rms {[d['rms'] for d in validity['mutation_v1_inverted']['detail']['directions']]})"
        )
        for g in validity["slope"]["groups"]:
            out.append(
                f"  slope {g['member']} class {g['class']}: n {g['n']}, b {g['slope']:.3f}, "
                f"reach {g['reach']:.3f}, stat {g['stat']:.4f}"
                + (" tested" if g["tested"] else " reported")
                + (" FAIL" if g["fail"] else "")
            )
        out.append(
            f"  slope diagnostic (reported, gates nothing) {'PASS' if validity['slope']['pass'] else 'FAIL'} "
            f"({validity['slope']['tested_groups']} groups tested); unadjusted-class "
            "mutations: "
            + (
                ", ".join(
                    f"class {c} {'fails' if v['failed'] else 'passes'}"
                    for c, v in validity["mutation_slope_unadjusted"].items()
                )
                or "none"
            )
        )
        if validity["slope_power_note"]:
            out.append(f"  {validity['slope_power_note']}")
    return out


class Data:
    def __init__(
        self,
        cells: list[dict],
        value: str = "cpu",
        base: np.ndarray | None = None,
        combine: str = "sum",
    ):
        self.cells = cells
        self.n = np.array([c["rows"] for c in cells], float)
        self.w = np.array([c["counts"] for c in cells], float).reshape(-1, 4)
        self.p = self.w.sum(axis=1)
        pi = np.array([c["prev"] for c in cells], float)
        self.lm = np.log(np.clip(4 * pi * (1 - pi), 0.0784, None))
        self.v = 0.8 * self.n * np.minimum(pi, 1 - pi) / self.p
        self.kappa = 0.8 * self.n / self.p
        self.s = np.array([c[value] for c in cells], float)
        self.y = np.log(self.s)
        self.base = base
        self.combine = combine

    def subset(self, keep: np.ndarray) -> Data:
        out = object.__new__(Data)
        out.cells = [c for c, k in zip(self.cells, keep, strict=True) if k]
        for name in ("n", "w", "p", "lm", "v", "kappa", "s", "y"):
            setattr(out, name, getattr(self, name)[keep])
        out.base = None if self.base is None else self.base[keep]
        out.combine = self.combine
        return out


# ------------------------------------------------------------------------------------------
# Candidates: s = M * sum_j exp(theta_j) X_j(exponents), M = (4 pi (1 - pi))^h under P1;
# with a base b: log(b + s) (thread deltas, offsets) or log(max(b, s)) (forest wall floor).
# ------------------------------------------------------------------------------------------


@dataclass
class Cand:
    name: str
    terms: list[str]
    exps: list[tuple[str, float, float]]
    regs: Callable[[Data, dict], np.ndarray]
    theory_fixed: bool = False
    p1: bool = False

    def with_p1(self) -> Cand:
        return replace(
            self, name=self.name + "+P1", exps=[*self.exps, ("h", 0.0, 1.0)], p1=True
        )


def _cols(*cols) -> np.ndarray:
    shape = next(np.shape(c) for c in cols if np.ndim(c) > 0)
    return np.column_stack(
        [
            np.broadcast_to(np.asarray(c, float), shape) if np.ndim(c) == 0 else c
            for c in cols
        ]
    )


def H(tied: bool) -> Cand:
    def regs(d: Data, e: dict) -> np.ndarray:
        n, (wb, wc, wm, wd) = d.n, d.w.T
        if tied:
            return _cols(1.0, n, wb, wb * n, wc + wm, (wc + wm) * n, wd, wd * n)
        return _cols(1.0, n, wb, wb * n, wc, wc * n, wm, wm * n, wd, wd * n)

    if tied:
        terms = ["f0", "f1", "a_b", "b_b", "a_c", "b_c", "a_d", "b_d"]
    else:
        terms = ["f0", "f1", "a_b", "b_b", "a_c", "b_c", "a_m", "b_m", "a_d", "b_d"]
    return Cand("H3" if tied else "H4", terms, [], regs)


def forest(task):
    cls = task == "classification"

    def regs(d, e):
        b, c, m, z = d.w.T
        L = np.log2(np.maximum(d.n, 20) / 10)
        v = d.n * d.p ** (e["beta"] - 1)
        D = 1 - e.get("u", 0) * np.sqrt(z / 106) * d.lm
        return _cols(
            1,
            d.n,
            v * b * L ** e["eb"],
            v * c * L ** e["ec"],
            v * m * L,
            v * z * L ** e["ed"] * D,
        )

    exps = [("beta", 0.3, 1) if cls else ("beta", 0.7, 1.1)] + [
        (k, 0, 1.5) for k in ("eb", "ec", "ed")
    ]
    if cls:
        exps.extend([("u", 0, 1), ("h", 0, 1)])
    return Cand("RF4", ["f0", "f1", "ab", "ac", "am", "ad"], exps, regs, p1=cls)


def LC(which: int) -> Cand:
    if which == 1:
        return Cand(
            "LC1", ["f0", "f1", "c"], [], lambda d, e: _cols(1.0, d.n, d.n * d.p)
        )
    return Cand("LC5", ["c", "ch"], [], lambda d, e: _cols(d.n * d.p, d.n * d.p / d.v))


def LB():
    def regs(d, e):
        n, p = d.n, d.p
        return _cols(1, n, n * p, n * p * p, p * p, p * (p + d.w[:, 0]) / (d.kappa - 1))

    return Cand("LB", ["f0", "a", "b", "g", "d", "e"], [], regs)


DELTA = Cand(
    "D",
    ["g0", "u_b", "t_b", "u_c", "t_c", "u_m", "t_m", "u_d", "t_d"],
    [],
    lambda d, e: _cols(
        1.0,
        d.w[:, 0],
        d.w[:, 0] * d.n,
        d.w[:, 1],
        d.w[:, 1] * d.n,
        d.w[:, 2],
        d.w[:, 2] * d.n,
        d.w[:, 3],
        d.w[:, 3] * d.n,
    ),
)
# The triples identify u_m, t_m only with mid columns at two or more row counts, and w1 only with
# two or more widths. Otherwise mid is priced as coded (as H3 does) and the floor is flat in p.
DELTA_TIED = Cand(
    "Dtied",
    ["g0", "u_b", "t_b", "u_c", "t_c", "u_d", "t_d"],
    [],
    lambda d, e: _cols(
        1.0,
        d.w[:, 0],
        d.w[:, 0] * d.n,
        d.w[:, 1] + d.w[:, 2],
        (d.w[:, 1] + d.w[:, 2]) * d.n,
        d.w[:, 3],
        d.w[:, 3] * d.n,
    ),
)
FLOOR = Cand("floor", ["w0", "w1"], [], lambda d, e: _cols(1.0, d.p))
FLOOR_FLAT = Cand("floorflat", ["w0"], [], lambda d, e: np.ones((len(d.n), 1)))
OFFSET = Cand("offset", ["o"], [], lambda d, e: np.ones((len(d.n), 1)))
THREAD_CANDS = {c.name: c for c in (DELTA, DELTA_TIED, FLOOR, FLOOR_FLAT, OFFSET)}


@dataclass
class Fit:
    cand: Cand
    theta: np.ndarray
    e: np.ndarray
    pinned: np.ndarray
    cost: float
    status: int
    cond: float
    converged: bool
    at_bound: list[str]
    exp_at_bound: bool

    @property
    def k_free(self) -> int:
        return int((~self.pinned).sum()) + len(self.e)

    def coef(self) -> dict[str, float]:
        return {
            t: (0.0 if pin else math.exp(th))
            for t, th, pin in zip(self.cand.terms, self.theta, self.pinned, strict=True)
        }

    def exps(self) -> dict[str, float]:
        return {
            name: float(v)
            for (name, _, _), v in zip(self.cand.exps, self.e, strict=True)
        }

    def log_pred(self, d: Data) -> np.ndarray:
        return log_pred(self.cand, self.theta, self.e, self.pinned, d)

    def describe(self) -> dict:
        return {
            "candidate": self.cand.name,
            "coef": self.coef(),
            "exps": self.exps(),
            "theta": self.theta.tolist(),
            "pinned": [
                t for t, p in zip(self.cand.terms, self.pinned, strict=True) if p
            ],
            "cost": self.cost,
            "cond": self.cond,
            "at_bound": self.at_bound,
        }


def log_pred(
    c: Cand, theta: np.ndarray, e: np.ndarray, pinned: np.ndarray, d: Data
) -> np.ndarray:
    X = c.regs(d, {name: v for (name, _, _), v in zip(c.exps, e, strict=True)})
    with np.errstate(divide="ignore"):
        lx = np.where(X > 0, np.log(np.where(X > 0, X, 1.0)), -np.inf)
    th = np.where(pinned, -np.inf, theta)
    z = th[None, :] + lx
    top = np.max(z, axis=1)
    top = np.where(np.isfinite(top), top, 0.0)
    with np.errstate(divide="ignore"):
        lse = top + np.log(np.exp(z - top[:, None]).sum(axis=1))
    if c.p1:
        lse = lse + e[-1] * d.lm
    if d.base is None:
        return lse
    s = np.exp(lse)
    return np.log(d.base + s) if d.combine == "sum" else np.log(np.maximum(d.base, s))


def _bounds(c: Cand, pinned: np.ndarray):
    k = int((~pinned).sum())
    lo = np.array([THETA[0]] * k + [b[1] for b in c.exps], float)
    hi = np.array([THETA[1]] * k + [b[2] for b in c.exps], float)
    return lo, hi


def _inside(x, lo, hi):
    span = hi - lo
    return np.clip(x, lo + 1e-9 * span, hi - 1e-9 * span)


def fit_one(
    c: Cand, d: Data, theta0: np.ndarray, e0: np.ndarray, pinned: np.ndarray
) -> Fit:
    free = ~pinned
    nt = int(free.sum())
    lo, hi = _bounds(c, pinned)

    def unpack(x):
        th = np.full(len(c.terms), THETA[0])
        th[free] = x[:nt]
        return th, x[nt:]

    def resid(x):
        th, e = unpack(x)
        return log_pred(c, th, e, pinned, d) - d.y

    x0 = _inside(np.r_[theta0[free], e0], lo, hi)
    res = least_squares(
        resid, x0, bounds=(lo, hi), method="trf", x_scale="jac", max_nfev=5_000
    )
    x = res.x.copy()
    # A coefficient whose column of the (finite-difference) Jacobian is exactly zero adds nothing
    # the fit cells can resolve: it is driven toward zero, or it is a floor that binds nowhere.
    # It is set to the lower bound (coefficient 0 to working precision) and leaves the condition
    # number; an exponent with a zero column stays in it and makes the fit singular.
    dead = np.zeros(len(x), bool)
    dead[:nt] = np.linalg.norm(res.jac[:, :nt], axis=0) == 0
    x[dead] = lo[dead]
    th, e = unpack(x)
    act = (res.active_mask == 0) & ~dead
    jac = res.jac[:, act]
    norms = np.linalg.norm(jac, axis=0)
    if jac.size == 0:
        cond = 0.0
    elif np.any(norms == 0):
        cond = math.inf
    else:
        cond = float(np.linalg.cond(jac / norms))
    names = [t for t, f in zip(c.terms, free, strict=True) if f] + [
        b[0] for b in c.exps
    ]
    span = hi - lo
    near = (x - lo <= 1e-6 * span) | (hi - x <= 1e-6 * span)
    at_bound = [n for n, b in zip(names, near, strict=True) if b]
    exp_at_bound = bool(np.any(near[nt:]))
    return Fit(
        c,
        th,
        np.asarray(e, float),
        pinned.copy(),
        float(res.cost),
        int(res.status),
        cond,
        bool(res.status > 0 and math.isfinite(cond) and cond < COND_MAX),
        at_bound,
        exp_at_bound,
    )


def multi_start(
    c: Cand, d: Data, key: tuple[str, str], label: str, log: list[str]
) -> tuple[Fit | None, dict]:
    mid = np.array([(b[1] + b[2]) / 2 for b in c.exps], float)
    X = c.regs(d, {b[0]: v for b, v in zip(c.exps, mid, strict=True)})
    pinned = ~np.any(X > 0, axis=0)
    K = int((~pinned).sum())
    target = d.s.copy()
    if c.p1:
        target = target / np.exp(mid[-1] * d.lm)
    if d.base is not None and d.combine == "sum":
        diff = d.s - d.base
        target = np.where(diff > 0, diff, d.s * 1e-3)
    theta_m = np.full(len(c.terms), THETA[0])
    for j in np.flatnonzero(~pinned):
        pos = X[:, j] > 0
        theta_m[j] = float(np.median(np.log(target[pos] / (K * X[pos, j]))))
    theta_m = np.clip(theta_m, *THETA)
    rng = harness.stream(STARTS, key[0], key[1], label)
    starts = [(theta_m, mid)]
    for _ in range(N_STARTS - 1):
        th = np.clip(
            theta_m + rng.uniform(-DECADES, DECADES, size=len(theta_m)), *THETA
        )
        e = np.array([rng.uniform(b[1], b[2]) for b in c.exps], float)
        starts.append((th, e))
    fits = [fit_one(c, d, th, e, pinned) for th, e in starts]
    good = [f for f in fits if f.converged]
    summary = {
        "starts": len(fits),
        "converged": len(good),
        "pinned": [t for t, p in zip(c.terms, pinned, strict=True) if p],
    }
    if not good:
        summary["dropped"] = "no converged start"
        log.append(f"  {label}: no converged start of {len(fits)}; dropped")
        return None, summary
    best = min(good, key=lambda f: f.cost)
    ref = best.log_pred(d)
    worst = 0.0
    for f in fits:
        if f.status > 0 and f.cost - best.cost <= COST_TIE * max(best.cost, 1e-300):
            worst = max(worst, float(np.max(np.abs(f.log_pred(d) - ref))))
    summary["agreement_max_ratio"] = math.exp(worst)
    if math.exp(worst) > AGREE_PRED:
        summary["dropped"] = f"near-tied starts disagree by {math.exp(worst):.4f}x"
        log.append(f"  {label}: {summary['dropped']}; dropped")
        return None, summary
    return best, summary


def rmse(errs) -> float:
    return float(np.sqrt(np.mean(np.square(errs))))


def scores(f: Fit, d: Data) -> dict:
    errs, unconv = [], 0
    for i in range(len(d.cells)):
        keep = np.arange(len(d.cells)) != i
        g_ = fit_one(f.cand, d.subset(keep), f.theta, f.e, f.pinned)
        unconv += not g_.converged
        errs.append(float(g_.log_pred(d.subset(~keep))[0] - d.y[i]))
    loco = rmse(errs)
    train, test = d.n <= TOP_TRAIN, d.n > TOP_TRAIN
    ltro = None
    if test.any() and train.sum() > f.k_free:
        g_ = fit_one(f.cand, d.subset(train), f.theta, f.e, f.pinned)
        dt = d.subset(test)
        ltro = rmse(g_.log_pred(dt) - dt.y)
    return {
        "loco": loco,
        "ltro": ltro,
        "score": loco if ltro is None else max(loco, ltro),
        "loco_unconverged": unconv,
        "in_sample": rmse(f.log_pred(d) - d.y),
    }


def evaluate(
    cands: list[Cand], d: Data, key, tag: str, log: list[str]
) -> dict[str, dict]:
    out = {}
    for c in cands:
        label = f"{c.name}|{tag}"
        f, summary = multi_start(c, d, key, label, log)
        if f is None:
            out[c.name] = {"fit": None, "summary": summary}
            continue
        sc = scores(f, d)
        out[c.name] = {"fit": f, "summary": summary, **sc}
        ltro = "-" if sc["ltro"] is None else f"{sc['ltro']:.3f}"
        log.append(
            f"  {label}: {summary['converged']}/{summary['starts']} converged; in-sample "
            f"{sc['in_sample']:.3f}; LOCO {sc['loco']:.3f}; LTRO {ltro}"
            f"; score {sc['score']:.3f}; free {f.k_free}; cond {f.cond:.2e}; at bound "
            f"{f.at_bound or 'none'}; pinned {summary['pinned'] or 'none'}"
        )
    return out


def rule_s(table: dict[str, dict], log: list[str], what: str) -> str | None:
    live = {k: v for k, v in table.items() if v["fit"] is not None}
    if not live:
        log.append(f"  rule S {what}: no candidate survives")
        return None
    pool = {k: v for k, v in live.items() if not v["fit"].exp_at_bound} or live
    best = min(v["score"] for v in pool.values())
    window = [k for k, v in pool.items() if v["score"] <= best * (1 + REL)]
    chosen = min(
        window,
        key=lambda k: (
            pool[k]["fit"].k_free,
            not pool[k]["fit"].cand.theory_fixed,
            pool[k]["score"],
        ),
    )
    log.append(
        f"  rule S {what}: "
        + ", ".join(
            f"{k} {v['score']:.3f}{' (exponent at bound)' if v['fit'].exp_at_bound else ''}"
            for k, v in live.items()
        )
        + f" -> {chosen}"
    )
    return chosen


def table_json(table: dict[str, dict]) -> dict:
    out = {}
    for k, v in table.items():
        row = {"summary": v["summary"]}
        if v["fit"] is not None:
            row.update(
                {
                    x: v[x]
                    for x in ("loco", "ltro", "score", "loco_unconverged", "in_sample")
                }
            )
            row.update(
                {
                    "free": v["fit"].k_free,
                    "theory_fixed": v["fit"].cand.theory_fixed,
                    "exp_at_bound": v["fit"].exp_at_bound,
                    **v["fit"].describe(),
                }
            )
        out[k] = row
    return out


# ------------------------------------------------------------------------------------------
# One-thread fits per pair
# ------------------------------------------------------------------------------------------


def lit_boosting(f: Fit) -> str:
    c = f.coef()
    if f.cand.name.startswith("H3"):
        c["a_m"], c["b_m"] = c["a_c"], c["b_c"]
    return (
        f"Boosting(f0={g(c['f0'])}, f1={g(c['f1'])}, "
        f"a={tup(c[x] for x in ('a_b', 'a_c', 'a_m', 'a_d'))}, "
        f"b={tup(c[x] for x in ('b_b', 'b_c', 'b_m', 'b_d'))})"
    )


def lit_forest(f, task):
    c, e = f.coef(), f.exps()
    a = tup(c[k] for k in ("ab", "ac", "am", "ad"))
    powers = tup([e["eb"], e["ec"], 1.0, e["ed"]])
    return f"Forest({g(c['f0'])},{g(c['f1'])},{g(e['beta'])},{a},'log',{powers},u={g(e.get('u', 0))})"


def lit_lc(f: Fit, v0: float, ceiling) -> str:
    c = f.coef()
    if f.cand.name.startswith("LC1"):
        f0, f1, cc, ch = c["f0"], c["f1"], c["c"], 0.0
    else:
        f0, f1, cc, ch = 0.0, 0.0, c["c"], c["ch"]
    ceil = "None" if ceiling is None else tup(ceiling)
    return (
        f"LassoLogistic(f0={g(f0)}, f1={g(f1)}, c={g(cc)}, ch={g(ch)}, v0={g(v0)}, "
        f"ceiling={ceil})"
    )


def lit_lr(f: Fit, kappa_min: float) -> str:
    c = f.coef()
    return (
        f"LassoLinear(f0={g(c['f0'])}, a={g(c['a'])}, b={g(c['b'])}, g={g(c['g'])}, "
        f"d={g(c['d'])}, e={g(c.get('e', 0.0))}, kappa_min={g(kappa_min)})"
    )


def classification_flow(
    cands: list[Cand], cells: list[dict], key, log
) -> tuple[Fit | None, dict]:
    half = [c for c in cells if c["nominal_pi"] == 0.5]
    log.append(f" form on {len(half)} nominal-0.5 cells")
    t_form = evaluate(cands, Data(half), key, "pi0.5", log)
    form = rule_s(t_form, log, "form")
    rec = {"form_table": table_json(t_form), "form": form, "cells_form": len(half)}
    if form is None:
        return None, rec
    base = next(c for c in cands if c.name == form)
    log.append(f" prevalence on {len(cells)} cells")
    t_prev = evaluate([base, base.with_p1()], Data(cells), key, "all", log)
    choice = rule_s(t_prev, log, "P0/P1")
    rec.update(
        {
            "prevalence_table": table_json(t_prev),
            "chosen": choice,
            "cells_final": len(cells),
        }
    )
    return (None if choice is None else t_prev[choice]["fit"]), rec


def fit_boosting(cells, key, log):
    cands = [H(True), H(False)]
    if key[1] == "classification":
        f, rec = classification_flow(cands, cells, key, log)
    else:
        t = evaluate(cands, Data(cells), key, "all", log)
        choice = rule_s(t, log, "form")
        rec = {"form_table": table_json(t), "chosen": choice, "cells_final": len(cells)}
        f = None if choice is None else t[choice]["fit"]
    if f is None:
        return None, rec
    h = f.exps().get("h", 0.0)
    rec["at_bound"] = f.at_bound
    return {"form": lit_boosting(f), "h": h, "fit": f}, rec


def fit_forest(cells, key, log):
    task = key[1]
    t = evaluate([forest(task)], Data(cells), key, "all", log)
    f = t["RF4"]["fit"]
    rec = {"form_table": table_json(t), "chosen": "RF4" if f else None}
    if f is None:
        return None, rec
    rec["at_bound"] = f.at_bound
    return {"form": lit_forest(f, task), "h": f.exps().get("h", 0.0), "fit": f}, rec


def epochs(r: dict) -> float | None:
    if r.get("n_iter") is None:
        return None
    return float(np.sum(np.asarray(r["n_iter"], float)))


def ceiling(records: list[dict], log: list[str]) -> dict:
    """c_max, u_max and the grid check (2, lasso classification).

    E counts 0.8 n x the recorded epochs over (fold, C); the refit's iterations are not
    recorded (use_legacy_attributes=False keeps only the per-fold paths), so E is a lower bound
    and c_max = max s / (p E) is high, which only raises the ceiling.
    """
    c_vals, u_vals, missing = [], [], 0
    for r in records:
        t = epochs(r)
        if t is None:
            missing += 1
            continue
        n, p, s = r["rows"], sum(r["counts"]), r["cpu_s"]
        E = 0.8 * n * t
        if E / n >= C_EPOCHS:
            c_vals.append(s / (p * E))
        if t <= U_EPOCHS:
            u_vals.append(s / (n * p))
    out = {
        "fits": len(records),
        "without_n_iter": missing,
        "c_fits": len(c_vals),
        "u_fits": len(u_vals),
        "c_max": max(c_vals) if c_vals else None,
        "u_max": max(u_vals) if u_vals else None,
    }
    ok = missing == 0 and c_vals and u_vals
    worst = None
    if ok:
        coef = CEIL_EPOCHS * out["c_max"] + out["u_max"]
        ratios = [r["cpu_s"] / (coef * r["rows"] * sum(r["counts"])) for r in records]
        worst = max(ratios)
        ok = worst <= 1.0
    out["max_fit_over_ceiling"] = worst
    out["grid_check"] = bool(ok)
    log.append(
        f" ceiling: c_max {out['c_max']} ({len(c_vals)} fits), u_max {out['u_max']} "
        f"({len(u_vals)} fits), {missing} fits without n_iter; max fit/ceiling "
        f"{worst}; grid check {'PASS' if ok else 'FAIL: no bound stated'}"
    )
    return out


def fit_lasso_cls(cells, key, log):
    d_all = Data(cells)
    rec: dict = {"v0_rule": []}
    v0, lc1_v0, d_s = None, None, None
    for cand_v0 in LADDER:
        keep = d_all.v >= cand_v0
        if keep.sum() < 4:
            rec["v0_rule"].append(
                {"v0": cand_v0, "cells": int(keep.sum()), "pass": False}
            )
            continue
        d = d_all.subset(keep)
        f, summary = multi_start(LC(1), d, key, f"LC1|v0={cand_v0}", log)
        if f is None:
            rec["v0_rule"].append(
                {
                    "v0": cand_v0,
                    "cells": int(keep.sum()),
                    "pass": False,
                    "summary": summary,
                }
            )
            continue
        ratio = np.exp(f.log_pred(d) - d.y)
        worst = float(np.max(np.maximum(ratio, 1 / ratio)))
        ok = bool(np.all((ratio >= 1 / TOL) & (ratio <= TOL)))
        rec["v0_rule"].append(
            {"v0": cand_v0, "cells": int(keep.sum()), "worst": worst, "pass": ok}
        )
        log.append(
            f" v0 {cand_v0}: {int(keep.sum())} cells, worst LC1 ratio {worst:.3f} -> "
            f"{'qualifies' if ok else 'no'}"
        )
        if ok:
            v0, lc1_v0, d_s = cand_v0, f, d
            break
    rec["v0"] = v0
    lcb_records = [r for c in cells for r in c["records"]]
    lcb_records += [r for c in TRIPLE_K1.get(key, []) for r in c["records"]]
    ceil = ceiling(lcb_records, log)
    rec["ceiling"] = ceil
    if v0 is None:
        log.append(" no ladder value qualifies: the pair is unpriced")
        return None, rec
    t = evaluate([LC(1), LC(5)], d_s, key, f"v>={v0}", log)
    choice = rule_s(t, log, "LC1/LC5")
    rec.update(
        {"table": table_json(t), "chosen": choice, "cells_final": len(d_s.cells)}
    )
    if choice is None:
        return None, rec
    f = t[choice]["fit"]
    cv = (ceil["c_max"], ceil["u_max"]) if ceil["grid_check"] else None
    rec["at_bound"] = f.at_bound
    return {
        "form": lit_lc(f, v0, cv),
        "h": 0.0,
        "fit": f,
        "lc1": lit_lc(lc1_v0, v0, cv),
        "fit_d": d_s,
    }, rec


def fit_lasso_reg(cells, key, log):
    d_all = Data(cells)
    rec: dict = {}
    d1 = d_all.subset(d_all.kappa >= 1.25)
    t1 = evaluate([LB()], d1, key, "all", log)
    rec["table"] = table_json(t1)
    f = t1["LB"]["fit"]
    chosen = None
    if f is not None:
        band_cells = (d1.kappa >= 1.25) & (d1.kappa < 2)
        ratio = np.exp(f.log_pred(d1) - d1.y)[band_cells]
        ext = {
            "cells": int(band_cells.sum()),
            "ratios": ratio.tolist(),
            "pass": bool(
                band_cells.any() and np.all((ratio >= 1 / TOL) & (ratio <= TOL))
            ),
        }
        log.append(
            f" kappa extension: {ext['cells']} cells in [1.25, 2), worst "
            f"{max((max(r, 1 / r) for r in ratio), default=float('nan')):.3f} -> "
            f"{'adopted' if ext['pass'] else 'not adopted'}"
        )
        if ext["pass"]:
            chosen = f
    if chosen is None:
        return None, rec
    rec.update(kappa_min=1.25, chosen="LB", extension=ext, at_bound=chosen.at_bound)
    return {"form": lit_lr(chosen, 1.25), "h": 0.0, "fit": chosen}, rec


TRIPLE_K1: dict = {}


# ------------------------------------------------------------------------------------------
# Threads (section 4)
# ------------------------------------------------------------------------------------------


def triples(cells: list[dict], key) -> list[dict]:
    by: dict[str, dict] = defaultdict(dict)
    for c in cells:
        if c["kind"] == "triple" and (c["member"], c["task"]) == key:
            by[c["cell"]][c["k"]] = c
    return [v for _, v in sorted(by.items()) if {1, 2, 4} <= v.keys()]


def thread_fit(
    cand: Cand, trip: list[dict], k: int, value: str, combine: str, key, log
):
    cells = [t[k] for t in trip]
    base = np.array([t[1]["cpu"] for t in trip], float)
    if combine == "max":
        base = base / k
    d = Data(cells, value, base=base, combine=combine)
    f, summary = multi_start(cand, d, key, f"{cand.name}{k}|{value}", log)
    if f is None:
        return None, {"summary": summary}
    res = {"summary": summary, "rmse": rmse(f.log_pred(d) - d.y), **f.describe()}
    log.append(
        f"  {cand.name} k={k} {value}: {len(cells)} triples, RMSE {res['rmse']:.3f}, "
        f"cond {f.cond:.2e}, at bound {f.at_bound or 'none'}"
    )
    return f, res


def fit_threads(key, one: dict, trip: list[dict], log, laptop) -> tuple[dict, dict]:
    member, task = key
    parts: dict[str, dict] = {}
    rec: dict = {"triples": len(trip)}
    if not trip:
        log.append(" no complete thread triples; threads not priced")
        return parts, rec
    if member == "hist_gradient_boosting":
        for name in ("cpu_delta", "wall_delta"):
            parts[name] = {}
        mid_rows = {t[1]["rows"] for t in trip if t[1]["counts"][2] > 0}
        cand = DELTA if len(mid_rows) >= 2 else DELTA_TIED
        rec["delta_form"] = cand.name
        if cand is DELTA_TIED:
            log.append(
                f"  mid columns at {len(mid_rows)} triple row count(s): u_m, t_m are not "
                "identified; D_k prices mid as coded"
            )
        for k in (2, 4):
            for value in ("cpu", "wall"):
                f, r = thread_fit(cand, trip, k, value, "sum", key, log)
                rec[f"D{k}_{value}"] = r
                if f is None:
                    continue
                c = f.coef()
                if cand is DELTA_TIED:
                    c["u_m"], c["t_m"] = c["u_c"], c["t_c"]
                parts[f"{value}_delta"][k] = (
                    f"Delta(g0={g(c['g0'])}, u={tup(c[x] for x in ('u_b', 'u_c', 'u_m', 'u_d'))}"
                    f", t={tup(c[x] for x in ('t_b', 't_c', 't_m', 't_d'))})"
                )
        for k in (2, 4):
            if k not in parts["cpu_delta"] or k not in parts["wall_delta"]:
                parts["cpu_delta"].pop(k, None)
                parts["wall_delta"].pop(k, None)
        if laptop is not None:
            rel, lrec = fit_laptop(key, one, trip, laptop, log)
            rec["laptop"] = lrec
            parts.update(rel)
    elif member == "random_forest":
        parts["wall_floor"] = {}
        widths = {sum(t[1]["counts"]) for t in trip}
        cand = FLOOR if len(widths) >= 2 else FLOOR_FLAT
        rec["floor_form"] = cand.name
        if cand is FLOOR_FLAT:
            log.append(
                f"  triples at {len(widths)} width(s): w1 is not identified; floor is w0"
            )
        for k in (2, 4):
            f, r = thread_fit(cand, trip, k, "wall", "max", key, log)
            rec[f"floor{k}"] = r
            cpu_ratio = [t[k]["cpu"] / t[1]["cpu"] for t in trip]
            rec[f"cpu_ratio{k}"] = {
                "median": statistics.median(cpu_ratio),
                "min": min(cpu_ratio),
                "max": max(cpu_ratio),
            }
            if f is not None:
                c = f.coef()
                parts["wall_floor"][k] = f"({g(c['w0'])}, {g(c.get('w1', 0.0))})"
            else:
                # A zero floor keeps k modelled, so the library prices wall_k = s_1 / k.
                parts["wall_floor"][k] = "(0.0, 0.0)"
                log.append(
                    f"  floor k={k}: not identified (it binds on no triple, or the fit "
                    "is singular); wall_k = s_1 / k without a floor"
                )
    elif task == "classification":
        pts = sorted(
            (t[1]["rows"], t[4]["cpu"] / t[1]["cpu"], t[4]["wall"] / t[1]["cpu"])
            for t in trip
            if t[1]["family"] == "mixed" and sum(t[1]["counts"]) == 106
        )
        rec["factor_points"] = pts
        if len(pts) >= 1:
            parts["cpu_factor"] = {
                4: "(" + ", ".join(f"({r}, {g(a)})" for r, a, _ in pts) + ",)"
            }
            parts["wall_factor"] = {
                4: "(" + ", ".join(f"({r}, {g(b)})" for r, _, b in pts) + ",)"
            }
            log.append(
                "  k=4 factors (rows, cpu, wall): "
                + ", ".join(f"({r}, {a:.3f}, {b:.3f})" for r, a, b in pts)
            )
        else:
            log.append("  no mixed width-106 triples; threads not priced")
    else:
        parts["cpu_offset"], parts["wall_offset"] = {}, {}
        for k in (2, 4):
            for value in ("cpu", "wall"):
                f, r = thread_fit(OFFSET, trip, k, value, "sum", key, log)
                rec[f"o{k}_{value}"] = r
                if f is not None:
                    parts[f"{value}_offset"][k] = g(f.coef()["o"])
        for k in (2, 4):
            if k not in parts["cpu_offset"] or k not in parts["wall_offset"]:
                parts["cpu_offset"].pop(k, None)
                parts["wall_offset"].pop(k, None)
    return parts, rec


def fit_laptop(key, one, trip, path, log) -> tuple[dict, dict]:
    """Laptop k = 8, 16 for boosting (section 4): precondition, then rho >= 0 by NNLS."""
    import p03b_fit

    member, task = key
    raw = [r for r in read_jsonl(Path(path))]
    lap = p03b_fit.cells_of(raw)
    cloud = {}
    for t in trip:
        for k, c in t.items():
            if c["nominal_pi"] != 0.5:
                continue
            cloud[(c["cell"], k)] = {
                "member": member,
                "task": task,
                "family": c["family"],
                "rows": c["rows"],
                "width": sum(c["counts"]),
                "threads": k,
                "cpu": c["cpu"],
                "wall": c["wall"],
            }
    ok = p03b_fit.agreement(cloud, lap, member, task, log)
    rec: dict = {"agrees": ok}
    if not ok:
        log.append("  laptop disagrees with the cloud triples; k = 8 and 16 refused")
        return {}, rec
    form = eval(one["form"], dict(REFERENCE))
    base = {}
    for c in lap.values():
        if (c["member"], c["task"], c["threads"]) == (member, task, 1):
            base[(c["family"], c["rows"], c["width"])] = c
    out = {"cpu_relative": {}, "wall_relative": {}}
    for k in (8, 16):
        for value in ("cpu", "wall"):
            A, y = [], []
            for c in lap.values():
                cell = (c["family"], c["rows"], c["width"])
                if (c["member"], c["task"], c["threads"]) != (
                    member,
                    task,
                    k,
                ) or cell not in base:
                    continue
                b3 = base[cell]["counts"]
                shape = (b3[0], b3[1], 0, b3[2])
                comps = np.array(form.components(c["rows"], shape))
                comps = np.array([comps[0], comps[1], comps[2] + comps[3], comps[4]])
                A.append(comps / comps.sum())
                y.append((c[value] - base[cell][value]) / base[cell][value])
            if len(A) < 4:
                continue
            rho, resid = nnls(np.array(A), np.array(y))
            rec[f"{value}_{k}"] = {
                "rho": rho.tolist(),
                "cells": len(A),
                "resid": float(resid),
            }
            out[f"{value}_relative"][k] = (
                f"Relative(rho0={g(rho[0])}, rho=({g(rho[1])}, "
                f"{g(rho[2])}, {g(rho[2])}, {g(rho[3])}))"
            )
            log.append(
                f"  laptop k={k} {value}: rho {np.round(rho, 4).tolist()} on {len(A)} "
                "cells (rho_mid = rho_coded)"
            )
    for k in (8, 16):
        if k not in out["cpu_relative"] or k not in out["wall_relative"]:
            out["cpu_relative"].pop(k, None)
            out["wall_relative"].pop(k, None)
    return out, rec


# ------------------------------------------------------------------------------------------
# Literal, round trip
# ------------------------------------------------------------------------------------------


def member_literal(one: dict, parts: dict) -> str:
    items = [f"cpu={one['form']}"]
    if one.get("h"):
        items.append(f"h={g(one['h'])}")
    for name, d in parts.items():
        if d:
            items.append(
                f"{name}={{"
                + ", ".join(f"{k}: {v}" for k, v in sorted(d.items()))
                + "}"
            )
    return "MemberCost(" + ", ".join(items) + ")"


def tmle_namespace(src: str | None, log: list[str]) -> dict | None:
    if not src:
        return None
    sys.path.insert(0, src)
    try:
        mod = importlib.import_module("cleverly.learners._cost")
    except Exception as exc:  # noqa: BLE001 -- reported; the reference round trip still runs
        log.append(f"tmle _cost not importable from {src}: {exc}")
        return None
    finally:
        sys.path.pop(0)
    expected = Path(src) / "cleverly/learners/_cost.py"
    if Path(mod.__file__).resolve() != expected.resolve():
        raise SystemExit(f"expected {expected}, imported {mod.__file__}")
    missing = [n for n in REFERENCE if not hasattr(mod, n)]
    if missing:
        log.append(
            f"tmle _cost ({mod.__file__}) lacks {missing}; round trip against the "
            "reference forms in this script only"
        )
        return None
    return {n: getattr(mod, n) for n in REFERENCE}


def round_trip(
    literal: str, one: dict, cells: list[dict], trip: list[dict], ns: dict, where: str
) -> dict:
    model = eval(literal, dict(ns))
    f: Fit = one["fit"]
    d = Data(cells)
    want = np.exp(f.log_pred(d))
    got = np.array(
        [model.seconds(c["rows"], c["counts"], 1, c["prev"])[0] for c in cells]
    )
    worst = float(np.max(np.abs(got / want - 1))) if len(cells) else 0.0
    out = {"where": where, "one_thread_max_rel": worst, "cells": len(cells)}
    thr = 0.0
    for t in trip:
        c1 = t[1]
        s1 = model.seconds(c1["rows"], c1["counts"], 1, c1["prev"])[0]
        for k in (2, 4):
            try:
                cpu_k, wall_k = model.seconds(c1["rows"], c1["counts"], k, c1["prev"])
            except KeyError:
                continue
            for got_k, want_k in (
                (cpu_k, THREAD_PRED[k][0](s1, c1)),
                (wall_k, THREAD_PRED[k][1](s1, c1)),
            ):
                if want_k is not None:
                    thr = max(thr, abs(got_k / want_k - 1))
    out["threads_max_rel"] = thr
    out["pass"] = worst <= 1e-5 and thr <= 1e-5
    return out


THREAD_PRED: dict = {}


def thread_predictors(key, thread_fits: dict) -> None:
    """Independent (unrounded) thread predictions, for the round trip."""
    THREAD_PRED.clear()
    member, task = key
    for k in (2, 4):

        def mk(value, k=k):
            f = thread_fits.get((k, value))
            if f is None:
                return lambda s1, c: None
            if member == "hist_gradient_boosting" or (
                member == "lasso" and task == "regression"
            ):

                def pred(s1, c, f=f):
                    d = Data([{**c}], base=np.array([s1]), combine="sum")
                    return float(np.exp(f.log_pred(d))[0])

                return pred
            if member == "random_forest":
                if value == "cpu":
                    return lambda s1, c: s1

                def pred(s1, c, f=f, k=k):
                    d = Data([{**c}], "wall", base=np.array([s1 / k]), combine="max")
                    return float(np.exp(f.log_pred(d))[0])

                return pred
            return lambda s1, c: None

        THREAD_PRED[k] = (mk("cpu"), mk("wall"))


# ------------------------------------------------------------------------------------------
# Sealed designs (from queue.json: nominal shapes; engine designs counted from their .npz)
# ------------------------------------------------------------------------------------------


def sealed_designs(queue: dict) -> list[dict]:
    cut = harness.max_bins()
    ddir = Path(queue["designs_dir"])
    if not ddir.is_absolute():
        ddir = ROOT / ddir
    out, seen = [], set()
    for b in queue["blocks"]:
        for it in b:
            if it["file"] != "sealed":
                continue
            key = (
                it["kind"],
                it["task"],
                it["member"],
                it["design"]["key"],
                tuple(it["threads"]),
            )
            if key in seen:
                continue
            seen.add(key)
            d = it["design"]
            if d["gen"] == "engine":
                data = np.load(ddir / f"{d['name']}.npz", allow_pickle=False)
                x, y = np.asarray(data["x"], float), np.asarray(data["y"], float)
                rows, shape = len(y), tuple(harness.counts4(x, cut))
                prev = float(np.mean(y)) if it["task"] == "classification" else 0.5
            else:
                rows, shape = d["rows"], tuple(d["shape"])
                prev = d["prev"] if d["prev"] is not None else 0.5
            out.append(
                {
                    "kind": it["kind"],
                    "task": it["task"],
                    "member": it["member"],
                    "design": d["key"],
                    "threads": it["threads"][0],
                    "rows": rows,
                    "shape": shape,
                    "prev": prev,
                    "label": label_of(rows, shape, prev, it["task"]),
                }
            )
    return out


def label_of(rows, shape, prev, task) -> str:
    return f"{rows}x{sum(shape)}" + (
        f" pi {prev:.3g}" if task == "classification" else ""
    )


# ------------------------------------------------------------------------------------------
# Witnesses (section 5.4)
# ------------------------------------------------------------------------------------------

# (witness, member, task or None, mutation, listed designs as (rows, shape) or a kind marker)
WITNESSES = [
    (w, m, t, w, threads)
    for m, t, ws in [
        ("random_forest", None, ["b", "e-coded", "e-dense"]),
        ("random_forest", "classification", ["u", "c"]),
        ("lasso", "regression", ["b", "premium", "h", "g"]),
    ]
    for w in ws
    for threads in ((4,) if w == "g" else (1, 4))
]


def mutant(wid: str, model: MemberCost):
    """(mutated model or None, shape transform) for witness ``wid``."""
    same = lambda s: s
    if wid == "u":
        return replace(model, cpu=replace(model.cpu, u=0)), same
    if wid == "premium":
        return replace(model, cpu=replace(model.cpu, premium=False)), same
    if wid == "a":
        f = model.cpu
        return replace(model, cpu=replace(f, a=(*f.a[:3], 0.0))), same
    if wid == "b":
        return model, (lambda s: (s[3], s[1], s[2], s[0]))
    if wid == "c":
        return (replace(model, h=0.0) if model.h else None), same
    if wid == "e-dense":
        return model, (lambda s: (s[0], s[1], 0, s[2] + s[3]))
    if wid == "e-coded":
        return model, (lambda s: (s[0], s[1] + s[2], 0, s[3]))
    if wid == "f":
        if 4 not in model.cpu_delta:
            return None, same
        z = Delta(0.0, (0.0,) * 4, (0.0,) * 4)
        return replace(model, cpu_delta={**model.cpu_delta, 4: z}), same
    if wid == "g":
        if 4 not in model.cpu_offset:
            return None, same
        return replace(model, cpu_offset={**model.cpu_offset, 4: 0.0}), same
    if wid == "h":
        if not getattr(model.cpu, "e", 0.0) or model.cpu.kappa_min != 1.25:
            return None, same
        return replace(model, cpu=replace(model.cpu, e=0.0)), same
    raise ValueError(wid)


def witness_ratios(models: dict, designs: list[dict], log: list[str]) -> dict:
    out = {}
    for wid, member, task, what, k in WITNESSES:
        for t in ("classification", "regression"):
            if task not in (None, t):
                continue
            key = f"{member}|{t}"
            name = f"({wid}-k{k}) {key}"
            if key not in models:
                out[name] = {"status": "pair not priced", "mutation": what}
                continue
            model = models[key]
            mut, shp = mutant(wid, model)
            if mut is None and wid not in ("b", "e-dense", "e-coded"):
                out[name] = {
                    "status": "not applicable (component absent)",
                    "mutation": what,
                }
                log.append(f"witness {name}: not applicable (component absent)")
                continue
            rows_out = []
            for d in designs:
                if (d["member"], d["task"]) != (member, t) or d["kind"] not in (
                    "sealed",
                    "engine",
                    "threadcheck",
                ):
                    continue
                if d["threads"] != k or (k > 1) != (d["kind"] == "threadcheck"):
                    continue
                try:
                    base = model.seconds(d["rows"], d["shape"], k, d["prev"])[0]
                    mshape = shp(d["shape"])
                    m = (mut or model).seconds(d["rows"], mshape, k, d["prev"])[0]
                except (KeyError, ZeroDivisionError, ValueError):
                    continue
                r = m / base
                listed_here = True
                rows_out.append(
                    {
                        "design": d["design"],
                        "label": d["label"],
                        "r": r,
                        "listed": listed_here,
                        "counting": listed_here and max(r, 1 / r) >= COUNT_BAR,
                    }
                )
            counting = [x for x in rows_out if x["counting"]]
            status = "counts" if counting else "cannot fail here"
            out[name] = {
                "mutation": what,
                "status": status,
                "threads": k,
                "designs": rows_out,
            }
            log.append(
                f"witness {name} [{what}]: "
                + ", ".join(
                    f"{x['label']} r {x['r']:.3f}{' COUNTS' if x['counting'] else ''}"
                    for x in rows_out
                    if x["listed"]
                )
                + f" -> {status}"
            )
    return out


# ------------------------------------------------------------------------------------------
# Fit mode
# ------------------------------------------------------------------------------------------


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def resolve_queue(args) -> Path:
    if args.queue:
        return Path(args.queue)
    local = Path(args.records) / "queue.json"
    return local


def check_records(q, progress, records, file, retained):
    from collections import Counter

    lookup = harness.item_lookup(q)
    passed = {w for w, status in SM.window_status(progress).items() if status == "pass"}
    originals = Counter(i["id"] for b in q["blocks"] for i in b)
    observed = Counter(
        e["id"]
        for e in progress
        if e["ev"] == "fit"
        and e["window"] in passed
        and not e.get("filler")
        and e["block"] != 4
    )
    if originals != observed:
        raise SystemExit("missing or duplicate original slots")
    excluded = {w for x in progress if x["ev"] == "state_exclude" for w in x["windows"]}
    replacements = {
        e["id"]
        for e in progress
        if e["ev"] == "fit" and not e.get("filler") and e["window"] in excluded
    }
    if any(
        e["id"][2:] not in replacements
        for e in progress
        if e["ev"] == "fit" and not e.get("filler") and e["id"].startswith("t:")
    ):
        raise SystemExit("foreign replacement")
    expected = Counter()
    for ev in progress:
        if ev["ev"] != "fit":
            continue
        it = lookup(ev)
        if it["file"] == file:
            for k in it["threads"]:
                expected[ev["window"], it["id"], k] += 1
    actual = Counter()
    slots = set()
    for r in records:
        it = lookup(r)
        w, i, k = r["window"], r["id"], r["threads"]
        key = w, i, k
        if (
            any(r[x] != it[x] for x in ("cell", "member", "task", "kind", "block"))
            or r["design"] != it["design"]["key"]
            or r["rows"] != it["design"]["rows"]
            or bool(r.get("filler")) != bool(it.get("filler"))
            or any(not math.isfinite(r[x]) or r[x] <= 0 for x in ("cpu_s", "wall_s"))
            or (it["design"].get("new") and r["counts"] != it["design"]["shape"])
        ):
            raise SystemExit("foreign measurement")
        actual[key] += 1
        if w in retained and not r.get("filler"):
            slot = i.removeprefix("t:"), k
            if slot in slots:
                raise SystemExit("duplicate retained slot")
            slots.add(slot)
    if actual != expected or any(v != 1 for v in actual.values()):
        raise SystemExit("missing, duplicate or foreign record")
    if file == "grid":
        wanted = Counter(
            i["cell"] for b in q["blocks"] for i in b if i["file"] == "grid"
        )
        got = Counter(
            r["cell"]
            for r in records
            if r["window"] in retained and not r.get("filler") and r["threads"] == 1
        )
        dropped = {c for ev in progress if ev["ev"] == "drop" for c in ev["cells"]}
        if {c for c, n in wanted.items() if got[c] < min(2, n)} != dropped:
            raise SystemExit("incomplete grid")
        protected = {
            i["cell"] for b in q["blocks"] for i in b if i["design"].get("new")
        }
        protected.update(
            r["cell"]
            for r in records
            if r["task"] == "classification"
            and r["member"] == "random_forest"
            and r["counts"][:3] == [0, 0, 0]
            and r["counts"][3] >= 100
            and r["observed_prev"] < 0.1
        )
        if protected & dropped:
            raise SystemExit("lost addition or anchor")
        for w in retained:
            if {r["cell"] for r in records if r["window"] == w and r.get("filler")} != {
                i["cell"] for i in q["panel"]
            }:
                raise SystemExit("incomplete panel")


def cmd_fit(args) -> None:
    rec_dir, out_dir = Path(args.records), Path(args.out)
    log: list[str] = []
    progress = read_jsonl(rec_dir / "progress.jsonl")
    state = run_state(progress)
    if (state["stopped"] or not state["finished"]) and not args.smoke:
        raise SystemExit(
            f"the run did not finish (stop events {state['stop_reasons']}, finish "
            f"{state['finished']}): a stopped attempt is not fitted (3.4). Use "
            "--smoke for a smoke fit, which --final refuses."
        )
    queue_path = resolve_queue(args)
    queue = json.loads(queue_path.read_text())
    grid_path = rec_dir / "grid.jsonl"
    records = read_jsonl(grid_path)
    cfg = state_config(progress, queue)
    ts = state_table(records, progress, cfg)
    if cfg != harness.run_config(queue):
        raise SystemExit("foreign state config")
    if queue["mode"] != "real" or state["trimmed"]:
        raise SystemExit("wrong queue")
    harness.verify(queue)
    if not harness.check_hull(queue):
        raise SystemExit("changed hull")
    if (out_dir / "p03d-frozen.json").exists() or (rec_dir / "opened-d").exists():
        raise SystemExit("already frozen or opened")
    if not (rec_dir / "sealed.sha256").is_file():
        raise SystemExit("missing digest")
    check_records(queue, progress, records, "grid", set(ts["retained"]))
    retained = set(ts["retained"])
    log.append(
        f"{PLAN}; records {rec_dir}; windows {len(state['windows'])}, pass "
        f"{len(ts['passing'])}, retained {len(retained)}; finished {state['finished']}, "
        f"stopped {state['stopped']}" + ("; SMOKE" if args.smoke else "")
    )
    final = next((e for e in progress if e.get("ev") == "state_final"), None)
    if final is None:
        if not args.smoke:
            raise SystemExit("the ledger has no state_final event (rev 7.0 3.5)")
        log.append(
            "no state_final event (unfinished smoke run): table recomputed here only"
        )
    elif (
        final["retained"] != ts["retained"]
        or final["table_sha256"] != ts["table_sha256"]
    ):
        raise SystemExit(
            f"state table differs from the harness's state_final: retained "
            f"{final['retained']} vs {ts['retained']}, sha256 "
            f"{final['table_sha256']} vs {ts['table_sha256']}"
        )
    if ts["disconnected"] and not args.smoke:
        raise SystemExit(f"candidate windows {ts['disconnected']} are disconnected")
    validity = SM.validity(
        records, set(ts["passing"]), cfg, ts["state"]["table"], ts["retained"]
    )
    log.extend(state_report(ts, validity))
    # Rev 7.1 (review 11): V1 alone gates; the slope check is a reported diagnostic.
    valid = validity["v1"]["evaluable"] and validity["v1"]["pass"]
    if not valid:
        msg = (
            f"state model check V1 fails (slope diagnostic {validity['slope']['pass']}, "
            "reported only): nothing is frozen and the sealed file stays closed (rev 7.1 3.6)"
        )
        if not args.smoke:
            raise SystemExit(msg)
        log.append("SMOKE: " + msg)
    dropped = frozenset(
        c for e in progress if e.get("ev") == "drop" for c in e["cells"]
    )
    cells = cells_of(records, retained, ts["table"], dropped)
    log.append(
        f"grid: {len(records)} records ({sum(bool(r.get('filler')) for r in records)} "
        f"filler), {sum(r['window'] in retained and not r.get('filler') for r in records)}"
        f" measurement fits from retained windows, {len(cells)} cells (adjusted by S); "
        f"dropped cells {sorted(dropped) or 'none'}"
    )
    ns_tmle = tmle_namespace(args.tmle, log)

    if ns_tmle is None:
        raise SystemExit("library reader required")
    pairs: dict[str, dict] = {}
    literals: dict[str, str] = {}
    for task, member in harness.PAIRS:
        key = (member, task)
        log.append(f"== {member} {task}")
        mine = [c for c in cells if (c["member"], c["task"]) == key]
        one_cells = [c for c in mine if c["kind"] != "triple" and c["k"] == 1]
        trip = triples(mine, key)
        TRIPLE_K1[key] = [t[1] for t in trip]
        log.append(f" {len(one_cells)} one-thread cells, {len(trip)} complete triples")
        if len(one_cells) < 6:
            log.append(" too few cells; not priced")
            pairs[f"{member}|{task}"] = {"priced": False, "reason": "too few cells"}
            continue
        fitter = {
            "hist_gradient_boosting": fit_boosting,
            "random_forest": fit_forest,
        }.get(member, fit_lasso_cls if task == "classification" else fit_lasso_reg)
        one, rec = fitter(one_cells, key, log)
        entry: dict = {"selection": rec}
        if one is None:
            entry.update(
                {
                    "priced": False,
                    "reason": "no form survives or the domain rule left nothing priced",
                }
            )
            pairs[f"{member}|{task}"] = entry
            continue
        parts, trec = fit_threads(key, one, trip, log, args.laptop)
        entry["threads"] = trec
        literal = member_literal(one, parts)
        # independent thread predictors from the unrounded thread fits
        tf = {}
        for k in (2, 4):
            for value in ("cpu", "wall"):
                r = trec.get(f"D{k}_{value}") or trec.get(f"o{k}_{value}")
                if member == "random_forest" and value == "wall":
                    r = trec.get(f"floor{k}")
                if r and "theta" in r:
                    cand = THREAD_CANDS[r["candidate"]]
                    tf[(k, value)] = Fit(
                        cand,
                        np.array(r["theta"]),
                        np.array([]),
                        np.array([t in r["pinned"] for t in cand.terms]),
                        0,
                        1,
                        0,
                        True,
                        [],
                        False,
                    )
        thread_predictors(key, tf)
        check_cells = one["fit_d"].cells if "fit_d" in one else one_cells
        if member == "lasso" and task == "regression":
            check_cells = [
                c for c in one_cells if 0.8 * c["rows"] / sum(c["counts"]) >= 1.25
            ]
        rt = [round_trip(literal, one, check_cells, trip, REFERENCE, "reference")]
        if ns_tmle:
            try:
                rt.append(round_trip(literal, one, check_cells, trip, ns_tmle, "tmle"))
            except Exception as exc:  # noqa: BLE001 -- recorded as a failed round trip
                rt.append({"where": "tmle", "pass": False, "error": repr(exc)})
        entry["round_trip"] = rt
        for x in rt:
            log.append(
                f" round trip ({x['where']}): one-thread max rel "
                f"{x.get('one_thread_max_rel')}, threads max rel "
                f"{x.get('threads_max_rel')} -> {'PASS' if x['pass'] else 'FAIL'}"
            )
        if not all(x["pass"] for x in rt):
            raise SystemExit(f"round trip failed for {key}: {rt}")
        entry.update({"priced": True, "literal": literal})
        if "lc1" in one:
            entry["lc1_literal"] = f"MemberCost(cpu={one['lc1']})"
            entry["v0"] = rec["v0"]
        if member == "lasso":
            if task == "classification":
                entry["ceiling"] = rec["ceiling"]
            else:
                entry["kappa_min"] = rec["kappa_min"]
        pairs[f"{member}|{task}"] = entry
        literals[f"{member}|{task}"] = literal

    # ceiling for an unpriced lasso classifier still recorded
    lc = pairs.get("lasso|classification", {})
    if not lc.get("priced") and "selection" in lc:
        lc["ceiling"] = lc["selection"].get("ceiling")

    designs = sealed_designs(queue)
    models = {k: eval(v, dict(REFERENCE)) for k, v in literals.items()}
    witnesses = witness_ratios(models, designs, log)
    if "lasso|classification" in pairs:
        log.append(
            "witness (d) lasso|classification: refusal witness, evaluated under --final"
        )
    hull_queue = dict(queue)
    if not Path(hull_queue["designs_dir"]).is_absolute():
        hull_queue["designs_dir"] = str(ROOT / hull_queue["designs_dir"])
    so, eo = harness.hull_lists(hull_queue, set(state["trimmed"]) | set(dropped))
    hull = {
        f"{m}|{t}": {"sealed_outside": so[(t, m)], "engine_outside": eo[(t, m)]}
        for t, m in harness.PAIRS
    }
    for k, v in hull.items():
        log.append(
            f"hull {k}: outside {v['sealed_outside'] or 'none'}; engine outside "
            f"{v['engine_outside'] or 'none'} (extrapolation; still gated)"
        )

    sha_file = rec_dir / "sealed.sha256"
    frozen = {
        "plan": PLAN,
        "script": "rows/X138/probes/p03d_fit.py",
        "smoke": bool(args.smoke),
        "records": {
            "dir": str(rec_dir),
            "grid_sha256": sha256_file(grid_path),
            "progress_sha256": sha256_file(rec_dir / "progress.jsonl"),
            "queue_sha256": sha256_file(queue_path),
            "sealed_sha256": sha_file.read_text() if sha_file.exists() else None,
        },
        "retained_windows": ts["retained"],
        "trimmed": state["trimmed"],
        "dropped": sorted(dropped),
        "state": {
            "table": ts["table"],
            "table_sha256": ts["table_sha256"],
            "pass_windows": ts["passing"],
            "excluded": ts["excluded"],
            "anchor": ts["state"]["anchor"],
            "reanchor_log_shift": ts["state"].get("reanchor_log_shift"),
            "source": {str(w): ts["state"]["source"][w] for w in ts["retained"]},
            "config": cfg,
            "validity": validity,
            "valid": valid,
            "spell_share": spell_share(records, ts["retained"], ts["table"]),
            "a_m": level_a(read_jsonl(rec_dir / "sentinels.jsonl"))
            if (rec_dir / "sentinels.jsonl").exists()
            else {},
        },
        "pairs": json.loads(json.dumps(pairs, default=_json_default)),
        "witnesses": witnesses,
        "hull": hull,
        "costs": literals,
    }
    frozen["sha256"] = hashlib.sha256(canonical(frozen)).hexdigest()
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "p03d-frozen.json").write_text(json.dumps(frozen, indent=1) + "\n")
    costs = ["COSTS: dict[tuple[str, str], MemberCost] = {"]
    for k, v in literals.items():
        m, t = k.split("|")
        costs.append(f'    ("{m}", "{t}"): {v},')
    costs.append("}")
    text = "\n".join(log + ["", *costs, "", f"frozen sha256 {frozen['sha256']}"])
    (out_dir / "p03d-fit.txt").write_text(text + "\n")
    print(text)


def _json_default(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, (Fit, Data)):
        return None
    raise TypeError(type(o))


# ------------------------------------------------------------------------------------------
# --final
# ------------------------------------------------------------------------------------------


def cmd_final(args) -> None:
    rec_dir, out_dir = Path(args.records), Path(args.out)
    frozen = json.loads((out_dir / "p03d-frozen.json").read_text())
    body = {k: v for k, v in frozen.items() if k != "sha256"}
    if hashlib.sha256(canonical(body)).hexdigest() != frozen["sha256"]:
        raise SystemExit("p03d-frozen.json does not match its own sha256")
    if frozen["smoke"]:
        raise SystemExit("p03d-frozen.json is a smoke fit; --final refuses it")
    if sha256_file(rec_dir / "grid.jsonl") != frozen["records"]["grid_sha256"]:
        raise SystemExit(
            "grid.jsonl differs from the one the frozen file was fitted on"
        )
    sha_text = (rec_dir / "sealed.sha256").read_text()
    if frozen["records"]["sealed_sha256"] != sha_text:
        raise SystemExit(
            "sealed.sha256 differs from the one recorded in the frozen file"
        )
    queue_path = resolve_queue(args)
    if (
        sha256_file(queue_path) != frozen["records"]["queue_sha256"]
        or sha256_file(rec_dir / "progress.jsonl")
        != frozen["records"]["progress_sha256"]
    ):
        raise SystemExit("changed inputs")
    queue = json.loads(queue_path.read_text())
    sealed_path = rec_dir / "blind-d.jsonl"
    if not frozen["state"]["valid"]:
        raise SystemExit("the frozen state table failed V1")
    retained, table = set(frozen["retained_windows"]), frozen["state"]["table"]
    if (
        SM.table_sha256({int(w): v for w, v in table.items()})
        != frozen["state"]["table_sha256"]
    ):
        raise SystemExit("the frozen state table does not match its sha256")
    (rec_dir / "opened-d").touch(exist_ok=False)
    raw = sealed_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha_text.split()[0]:
        raise SystemExit("blind digest")
    blind = list(map(json.loads, raw.splitlines()))
    check_records(
        queue, read_jsonl(rec_dir / "progress.jsonl"), blind, "sealed", retained
    )
    cells = cells_of(blind, retained, table)
    if {c["cell"] for c in cells} != {
        i["cell"] for b in queue["blocks"] for i in b if i["file"] == "sealed"
    }:
        raise SystemExit("missing test")
    short = [c["cell"] for c in cells if c["m"] < 2]
    if short:
        raise SystemExit(
            f"sealed cells with fewer than 2 retained measurements: {short}"
        )
    models = {k: eval(v, dict(REFERENCE)) for k, v in frozen["costs"].items()}
    log = [
        (
            f"{PLAN} --final; frozen sha256 {frozen['sha256']}; sealed sha256 "
            f"{sha_text.split()[0]}; {len(cells)} sealed cells from retained windows "
            f"{sorted(retained)}; state table {frozen['state']['table_sha256']}; gate: adjusted "
            "and raw medians must both fall inside 1.5x (R10-m6)"
        )
    ]
    for c in cells:
        log.append(
            f"  sealed cell {c['cell']} k {c['k']} ({c['design']}): windows "
            f"{[r['window'] for r in c['records']]}, raw cpu "
            f"{[round(r['cpu_s'], 4) for r in c['records']]}, adjusted "
            f"{[round(x, 4) for x in c['adjusted']]}; median adjusted {c['cpu']:.4f}, "
            f"raw {c['cpu_raw']:.4f}"
        )
    results: dict = {"pairs": {}, "witnesses": {}, "threads": {}}
    gate_q: dict[tuple[str, str], float] = {}  # (pair, design) -> model / measured

    for task, member in harness.PAIRS:
        key = f"{member}|{task}"
        entry = frozen["pairs"].get(key, {})
        mine = [c for c in cells if (c["member"], c["task"]) == (member, task)]
        rows = []
        model = models.get(key)
        lc1 = (
            eval(entry["lc1_literal"], dict(REFERENCE))
            if entry.get("lc1_literal")
            else None
        )
        pair_pi = {}  # nominal pi of the bracket pair matching the chosen v0 (3.3 table)
        if model is not None and key == "lasso|classification":
            v0 = model.cpu.v0
            n0 = next((r for r, lv in harness.BRACKETS if lv == v0), None)
            if n0 is not None:
                p0 = sum(harness.BRACKET_SHAPE)
                pair_pi = {
                    "above": (n0, round(1.2 * v0 * p0 / (0.8 * n0), 4)),
                    "below": (n0, round(v0 / 1.5 * p0 / (0.8 * n0), 4)),
                }
        for c in mine:
            if c["k"] != 1 or c["kind"] not in ("sealed", "engine", "bracket"):
                continue
            shape, n, pi = c["counts"], c["rows"], c["prev"]
            row = {
                "design": c["design"],
                "kind": c["kind"],
                "rows": n,
                "counts": shape,
                "prev": pi,
                "measured": c["cpu"],
                "measured_raw": c["cpu_raw"],
                "m": c["m"],
            }
            if model is None:
                row["status"] = "pair unpriced"
            elif n > CALIBRATED_ROWS:
                row["status"] = "refused above 90,000 rows"
            elif (
                member == "lasso"
                and task == "regression"
                and 0.8 * n / sum(shape) < model.cpu.kappa_min
            ):
                row["status"] = (
                    f"refused: kappa {0.8 * n / sum(shape):.3f} below "
                    f"{model.cpu.kappa_min}"
                )
            elif (
                c["kind"] == "bracket" and (n, c["nominal_pi"]) not in pair_pi.values()
            ):
                v = LassoLogistic.v(n, shape, pi)
                row.update({"status": f"bracket for another v0 (v {v:.2f}): reported"})
                if v >= model.cpu.v0:
                    row["ratio"] = model.seconds(n, shape, 1, pi)[0] / c["cpu"]
            elif (
                member == "lasso"
                and task == "classification"
                and LassoLogistic.v(n, shape, pi) < model.cpu.v0
            ):
                v = LassoLogistic.v(n, shape, pi)
                ref = lc1.seconds(n, shape, 1, pi)[0]
                sanity = c["cpu"] >= ref / TOL
                bound = model.cpu.bound(n, shape)
                row.update(
                    {
                        "status": f"below v0 (v {v:.2f}): sanity check",
                        "lc1": ref,
                        "sanity_pass": sanity,
                        "ceiling": bound,
                        "ceiling_failure": bound is not None and c["cpu"] > bound,
                    }
                )
                if c["kind"] == "bracket" and (n, c["nominal_pi"]) == pair_pi["below"]:
                    row["status"] = f"below-v0 bracket (v {v:.2f}): witness (d)"
                    row["lc1_ratio"] = ref / c["cpu"]
            else:
                pred = model.seconds(n, shape, 1, pi)[0]
                q, q_raw = pred / c["cpu"], pred / c["cpu_raw"]
                row.update(
                    {
                        "status": "gate",
                        "predicted": pred,
                        "ratio": q,
                        "ratio_raw": q_raw,
                        "pass": band(q) and band(q_raw),
                    }
                )
                gate_q[(key, c["design"])] = (q, q_raw)
            rows.append(row)
        gated = [r for r in rows if r["status"] == "gate"]
        fails = [r for r in gated if not r["pass"]]
        sanity_fail = [r for r in rows if r.get("sanity_pass") is False]
        ceil_fail = [r for r in rows if r.get("ceiling_failure")]
        priced = model is not None and not fails
        results["pairs"][key] = {
            "priced": priced,
            "designs": rows,
            "gated": len(gated),
            "failed": len(fails),
            "sanity_failures": len(sanity_fail),
            "ceiling_failures": len(ceil_fail),
        }
        log.append(
            f"== {key}: {len(gated)} gated, {len(fails)} outside 1.5x; "
            f"{'PRICED' if priced else 'SHIPS UNPRICED'}"
            + (f"; sanity failures {len(sanity_fail)}" if sanity_fail else "")
            + (
                f"; ceiling failures {len(ceil_fail)} (bound removed)"
                if ceil_fail
                else ""
            )
        )
        for r in rows:
            desc = (
                r["status"]
                if r["status"] != "gate"
                else (
                    f"predicted {r['predicted']:.3f}s ratio {r['ratio']:.3f} (raw "
                    f"{r['ratio_raw']:.3f}) {'PASS' if r['pass'] else 'FAIL'}"
                )
            )
            log.append(
                f"  {r['kind']} {r['design']}: measured {r['measured']:.3f}s; {desc}"
            )

        # sealed thread checks
        if model is not None:
            tres: dict[int, list] = defaultdict(list)
            for c in mine:
                if c["kind"] != "threadcheck":
                    continue
                k, shape, n, pi = c["k"], c["counts"], c["rows"], c["prev"]
                try:
                    cpu, wall = model.seconds(n, shape, k, pi)
                except KeyError:
                    tres[k].append({"design": c["design"], "status": "no model at k"})
                    continue
                qc, qw = cpu / c["cpu"], wall / c["wall"]
                rc, rw = cpu / c["cpu_raw"], wall / c["wall_raw"]
                both = band(qc) and band(rc)
                tres[k].append(
                    {
                        "design": c["design"],
                        "cpu_ratio": qc,
                        "wall_ratio": qw,
                        "cpu_ratio_raw": rc,
                        "wall_ratio_raw": rw,
                        "pass": both and band(qw) and band(rw),
                        "cpu_pass": both,
                    }
                )
                gate_q[(key, c["design"], k)] = (qc, rc)
            for k, lst in sorted(tres.items()):
                ok = priced and k == 4 and all(x.get("pass") for x in lst)
                results["threads"][f"{key}|k{k}"] = {"pass": ok, "checks": lst}
                log.append(
                    f"  threads k={k}: "
                    + ", ".join(
                        f"{x['design']} cpu {x.get('cpu_ratio', float('nan')):.3f} wall "
                        f"{x.get('wall_ratio', float('nan')):.3f}"
                        for x in lst
                    )
                    + f" -> {'PRICED' if ok else 'no threaded price'}"
                )

        # witness (d)
        if key == "lasso|classification" and model is not None:
            below = [r for r in rows if r["kind"] == "bracket" and "lc1_ratio" in r]
            fit_ok = [r for r in below if band(r["lc1_ratio"])]
            results["witnesses"]["(d) lasso|classification"] = {
                "below_v0_brackets": below,
                "outcome": (
                    "LC1 fits the below-v0 bracket within 1.5x: the 'unpredictable' "
                    "claim is withdrawn; refusal text says 'outside the validated "
                    "domain'"
                )
                if fit_ok
                else "LC1 misses the below-v0 bracket: claim stands",
            }
            log.append(
                f"witness (d): {results['witnesses']['(d) lasso|classification']['outcome']}"
            )

    for name, w in frozen["witnesses"].items():
        if w["status"] != "counts":
            results["witnesses"][name] = {
                "outcome": w["status"] + " (claim withdrawn)"
                if w["status"] == "cannot fail here"
                else w["status"]
            }
            log.append(f"witness {name}: {results['witnesses'][name]['outcome']}")
            continue
        key = name.split(" ", 1)[1]
        k = w["threads"]
        detail, passed_any, fail_req = [], False, False
        for x in w["designs"]:
            if not x["counting"]:
                continue
            q = gate_q.get((key, x["design"], k) if k > 1 else (key, x["design"]))
            if q is None:
                detail.append(
                    {"design": x["design"], "status": "not measured or not gated"}
                )
                continue
            # R10-m6: the model passes on both the adjusted and the raw median; the mutant
            # fails the gate when either of its ratios leaves the band.
            model_pass = band(q[0]) and band(q[1])
            mq = (x["r"] * q[0], x["r"] * q[1])
            outside = not (band(mq[0]) and band(mq[1]))
            passed_any |= model_pass
            fail_req |= model_pass and outside
            detail.append(
                {
                    "design": x["design"],
                    "model_ratio": q[0],
                    "model_ratio_raw": q[1],
                    "mutant_ratio": mq[0],
                    "mutant_ratio_raw": mq[1],
                    "model_pass": model_pass,
                    "mutant_outside": outside,
                }
            )
        outcome = (
            "fails as required"
            if fail_req
            else "uninformative (claim withdrawn)"
            if not passed_any
            else "did not fail (claim withdrawn)"
        )
        results["witnesses"][name] = {"outcome": outcome, "designs": detail}
        log.append(f"witness {name}: {outcome}")

    text = "\n".join(log)
    (out_dir / "p03d-results.txt").write_text(text + "\n")
    (out_dir / "p03d-results.json").write_text(
        json.dumps(results, indent=1, default=_json_default) + "\n"
    )
    print(text)


def cmd_state_only(args) -> None:
    """The state model and its checks on a run's grid and ledger; never the sealed file, and
    no frozen file. ``--discarded-as-pass`` counts set-rule discards as pass windows, for
    ledgers written before rev 7.0 (attempt 3 discarded windows rev 7.0 would keep)."""
    rec_dir = Path(args.records)
    progress = read_jsonl(rec_dir / "progress.jsonl")
    queue = json.loads(resolve_queue(args).read_text())
    records = read_jsonl(rec_dir / "grid.jsonl")
    cfg = state_config(progress, queue)
    ts = state_table(records, progress, cfg, discarded_as_pass=args.discarded_as_pass)
    validity = (
        SM.validity(
            records, set(ts["passing"]), cfg, ts["state"]["table"], ts["retained"]
        )
        if ts["retained"]
        else None
    )
    lines = [
        f"{PLAN} --state-only; records {rec_dir}; {len(records)} grid records"
        + ("; discarded windows counted as pass" if args.discarded_as_pass else ""),
        *state_report(ts, validity),
    ]
    if ts["retained"]:
        lines.append(
            f"  spell share (> 1.15x, single-thread grid): "
            f"{spell_share(records, ts['retained'], ts['table'])}"
        )
    if (rec_dir / "sentinels.jsonl").exists():
        lines.append(f"  a(m): {level_a(read_jsonl(rec_dir / 'sentinels.jsonl'))}")
    print("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--records", required=True, help="p02d records directory")
    ap.add_argument("--queue", help="queue.json (default: records dir)")
    ap.add_argument(
        "--out", default=str(PROBES), help="where the frozen file and results go"
    )
    ap.add_argument("--tmle", help="tmle src directory, for the literal round trip")
    ap.add_argument("--laptop", help="p02b-format laptop thread records (k = 8, 16)")
    ap.add_argument(
        "--smoke",
        action="store_true",
        help="fit records of an unfinished run; the frozen file is marked smoke",
    )
    ap.add_argument("--final", action="store_true", help="gate on blind-d.jsonl, once")
    ap.add_argument(
        "--state-only",
        action="store_true",
        help="state table, V1 and the slope diagnostic only; reads no sealed file",
    )
    ap.add_argument(
        "--discarded-as-pass",
        action="store_true",
        help="with --state-only: count set-rule discards as pass windows",
    )
    args = ap.parse_args()
    if args.state_only:
        cmd_state_only(args)
    elif args.final:
        cmd_final(args)
    else:
        cmd_fit(args)


if __name__ == "__main__":
    main()
