"""The cells of plan section 4 and the growth fits over them.

- R0: n = 100,000, p = 100, L0. R1: the same with L1 (the verdict cells).
- R2: n = 100,000, p = 300, L1, for routes whose cost grows with p.
- n ladder: 10k, 30k, 100k, 300k at p = 100, L0. p ladder: 20, 100, 300 at n = 100k, L0.
- threads: one cell with ``n_jobs=4`` and CatBoost ``thread_count=1`` (oversubscription), and
  the library default against ``thread_limit(4)`` for each route.
- default: the library's default learner library once at the reference size (recorded, not
  judged; its cost belongs to X138).

:func:`cells` expands a route into specs; :func:`run` runs them in order; :func:`exponent` fits
the growth exponent of library overhead (or another measure) against n or p from the records.
"""

from __future__ import annotations

import json
import math
import os
from collections.abc import Iterable
from typing import Any

N_REF = 100_000
P_REF = 100
N_LADDER = (10_000, 30_000, 100_000, 300_000)
P_LADDER = (20, 100, 300)
GROUPS = ("R0", "R1", "R2", "n", "p", "threads", "default")


#: Wall budgets per group. R1, R2 and the default library must be able to run past 4 h, so the
#: usability class (usable < 1 h, slow 1 to 4 h, unusable > 4 h) can be read from the cold fit;
#: their cells stop after the cold fit when it passes ``WARM_LIMIT_S`` (a fit that long gets no
#: warm repeats: its class is read from the cold fit, and its overhead from R0).
BUDGETS = {"R0": 3 * 3600, "n": 3 * 3600, "p": 3 * 3600, "R1": 5 * 3600, "R2": 5 * 3600,
           "threads": 5 * 3600, "default": 5 * 3600}
WARM_LIMIT_S = 1800


def _spec(route: str, data: dict[str, Any], learner: str, cell_id: str, group: str,
          **extra: Any) -> dict[str, Any]:
    spec = {"cell_id": cell_id, "group": group, "route": route, "data": data, "learner": learner,
            "wall_budget_s": BUDGETS[group]}
    if group in ("R1", "R2", "threads", "default"):
        spec["warm_limit_s"] = WARM_LIMIT_S
    return {**spec, **extra}


def cells(route: str, data: dict[str, Any], groups: Iterable[str] = ("R0", "R1"), *,
          prefix: str | None = None, **extra: Any) -> list[dict[str, Any]]:
    """Specs for ``route`` over the named groups. ``data`` is the generator spec without ``n``
    and ``p`` (``{"family": "point", "outcome": "binary"}``); ``extra`` goes into every spec
    (``route_options``, budgets, ``repeats``)."""
    prefix = prefix or route.rsplit(":", 1)[-1]
    out: list[dict[str, Any]] = []

    def add(tag: str, n: int, p: int, learner: str, **more: Any) -> None:
        out.append(_spec(route, {**data, "n": n, "p": p}, learner, f"{prefix}-{tag}", group,
                         **{**extra, **more}))

    for group in groups:
        if group == "R0":
            add("R0", N_REF, P_REF, "L0")
        elif group == "R1":
            add("R1", N_REF, P_REF, "L1")
        elif group == "R2":
            add("R2", N_REF, 300, "L1")
        elif group == "n":
            for n in N_LADDER:
                add(f"n{n}", n, P_REF, "L0")
        elif group == "p":
            for p in P_LADDER:
                add(f"p{p}", N_REF, p, "L0")
        elif group == "threads":
            add("R1-tl4", N_REF, P_REF, "L1", thread_limit=4)
            add("R1-jobs4", N_REF, P_REF, "L1", n_jobs=4, catboost_threads=1)
        elif group == "default":
            add("default", N_REF, P_REF, "default", repeats=0)
        else:
            raise ValueError(f"unknown group {group!r}; one of {GROUPS}")
    return out


RESUMABLE = ("completed", "refused", "rejected", "memory_guarded", "timed_out", "memory_budget")


def run(specs: list[dict[str, Any]], out_root: str, python: str | None = None,
        skip_done: bool = True) -> list[dict[str, Any]]:
    """Run each spec into ``out_root/<cell_id>``. On a rerun a cell is skipped when its record
    has the same spec hash and a final status; a changed spec, an ``error`` or a ``killed``
    cell (possibly a harness or machine failure) runs again."""
    from harness.cell import DEFAULTS, HARNESS_ROOT, brief, run_cell, spec_hash

    records = []
    for spec in specs:
        out = os.path.join(out_root, spec["cell_id"])
        done = os.path.join(out, "record.json")
        record = None
        if skip_done and os.path.exists(done):
            with open(done, encoding="utf-8") as handle:
                old = json.load(handle)
            full = {**DEFAULTS, **spec, "harness_root": HARNESS_ROOT}
            if old.get("spec_hash") == spec_hash(full) and old.get("status") in RESUMABLE:
                record = old
        if record is None:
            record = run_cell(spec, out, python)
        print(brief(record), flush=True)
        records.append(record)
    return records


def load(out_root: str) -> list[dict[str, Any]]:
    records = []
    for name in sorted(os.listdir(out_root)):
        path = os.path.join(out_root, name, "record.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as handle:
                records.append(json.load(handle))
    return records


def _measure(record: dict[str, Any], measure: str) -> list[float]:
    warm = [f for f in record.get("fits", []) if not f["cold"]]
    if measure == "overhead":
        return [f["overhead"] for f in warm]
    if measure == "wall":
        return [f["wall"] for f in warm]
    if measure == "peak_above_data":
        return [f["peak_above_data"] for f in warm if f.get("peak_above_data") is not None]
    raise ValueError(measure)


def exponent(records: list[dict[str, Any]], axis: str = "n", measure: str = "overhead",
             n_boot: int = 2000, seed: int = 0, group: str | None = None) -> dict[str, Any]:
    """Least-squares slope of log(measure) on log(axis) over the completed cells of one ladder,
    using every warm repeat, with a bootstrap SE that resamples repeats within each cell, and
    the local slopes between adjacent rungs (a fixed cost flattens the low rungs, so the
    largest-rung local slope is the one to read for growth).

    ``group`` (default: ``"n"`` for the n axis, ``"p"`` for the p axis) keeps only that
    ladder's cells, matched exactly; the fit refuses cells with mixed learners, or with more
    than one value of the other axis."""
    import numpy as np

    group = group or axis
    records = [r for r in records if (r.get("group") or (r.get("spec") or {}).get("group")) == group]
    other = "p" if axis == "n" else "n"
    learners = {r["spec"].get("learner") for r in records}
    others = {r["spec"]["data"].get(other) for r in records}
    if len(learners) > 1 or len(others) > 1:
        raise ValueError(f"cells mix learners {learners} or {other} values {others}")
    points: list[tuple[float, list[float]]] = []
    left_out = []
    for r in records:
        if r.get("status") != "completed":
            left_out.append((r.get("cell_id"), r.get("status")))
            continue
        x = r["spec"]["data"][axis]
        ys = [y for y in _measure(r, measure) if y and y > 0]
        if not ys:
            left_out.append((r.get("cell_id"), "no positive measure"))
            continue
        points.append((float(x), ys))
    points.sort()
    if len({x for x, _ in points}) < 2:
        return {"slope": None, "se": None, "points": points, "left_out": left_out}

    def slope(sample: list[tuple[float, list[float]]]) -> float:
        xs = np.array([math.log(x) for x, ys in sample for _ in ys])
        ys = np.array([math.log(y) for _, yl in sample for y in yl])
        return float(np.polyfit(xs, ys, 1)[0])

    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        boots.append(slope([(x, list(rng.choice(ys, size=len(ys)))) for x, ys in points]))
    local = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        local.append({"from": x0, "to": x1,
                      "slope": (math.log(np.median(y1)) - math.log(np.median(y0))) / (math.log(x1) - math.log(x0))})
    return {"slope": slope(points), "se": float(np.std(boots, ddof=1)), "local_slopes": local,
            "points": points, "left_out": left_out, "measure": measure, "axis": axis, "group": group,
            "note": "the SE resamples warm repeats only; it carries no between-cell variation"}


def table(records: list[dict[str, Any]]) -> str:
    """A Markdown table of the cells (warm medians), for a row's evidence file."""
    head = ("| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | "
            "peak above data, designs | fits counted | planned |")
    lines = [head, "|" + " --- |" * 12]
    for r in records:
        warm = r.get("warm") or {}
        med = lambda key: (warm.get(key) or {}).get("median")  # noqa: E731
        fits = [f for f in r.get("fits", []) if not f["cold"]]
        designs = [f.get("peak_above_data_in_designs") for f in fits if f.get("peak_above_data_in_designs") is not None]
        fmt = lambda v, d=1: "-" if v is None else f"{v:.{d}f}"  # noqa: E731
        lines.append(
            f"| {r.get('cell_id')} | {r.get('status')} | {r['spec']['data'].get('n')} | "
            f"{r['spec']['data'].get('p')} | {r['spec'].get('learner')} | {fmt(med('wall'))} | "
            f"{fmt(med('learner'))} | {fmt(med('overhead'))} | {fmt((r.get('peak_rss') or 0) / 1024**3, 2)} | "
            f"{fmt(max(designs) if designs else None, 2)} | {r.get('counted_fits')} | "
            f"{(r.get('planned') or {}).get('total_fits')} |")
    return "\n".join(lines)
