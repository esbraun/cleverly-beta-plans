"""K2c-2 decision-equivalence replay: the glmstar arm against the built-in arm (plan rev 3.1).

Run from the cleverly-tmle worktree with the glmstar extra installed::

    OMP_NUM_THREADS=1 ... PYTHONPATH=. python <this file> project
    ... python <this file> pilot   --jobs N --out DIR      # 10 keys per study, both arms
    ... python <this file> margins --jobs N --out DIR      # built-in arm, every path key
    ... python <this file> replay  --jobs N --out DIR      # near ties + 50 random keys

**Arms.** Every L1 path C-TMLE solves goes through ``_l1_logistic.penalty_path``, directly or
through ``cv_penalty``. The harness wraps it for calls made from C-TMLE (``L1Logistic``, which
the keyword does not reach, runs unchanged). The built-in arm calls it unchanged. The glmstar arm calls it with
``solver="glmstar"`` (what ``CTMLE(l1_solver="glmstar")`` passes) and, on the same inputs, also
solves the built-in path, so each call yields quantities at fixed decisions: the largest
probability change, the largest change of the loss gradient at the solution, and the
active-set coordinates whose membership differs, each with its built-in margin
(``lambda - |g_j|`` for a zero coefficient, ``|b_j| c_j`` for a nonzero one, in gradient
units). The value returned to the study is the glmstar path. A study therefore runs exactly as
under the keyword. Both arms run in one venv on one head.

**Replay set.** The near ties of the margin pass, 50 keys per study drawn from the path keys
with :data:`SELECTION_SEED` (disjoint from the 10 pilot keys), and the first key of every
path-reading cell.

**Keys.** A study's keys come from its own code: ``asymmetric_refit.capture_primary`` and
``capture_properties`` record the ``fit_primary`` and ``fit_properties`` calls without fitting.
A key reads the path when its fit calls ``penalty_path``; ``project`` fits replicate 0 of each
cell under the built-in arm to find those cells and to time them.

**Records.** Per key and arm: every row the worker returned (estimate, standard error), every
C-TMLE record (selected, final, stopped_at, cv_risk, the derivative penalties and CV risks), and
the path measurements. ``margins`` adds the built-in margins of every discrete decision whose
margin the record holds: the CV-risk gap between the chosen candidate and the best other one
(risk units), the derivative CV-risk gap per training set, and the smallest active-set margin
(gradient units).

The fit-level checks are in ``judge.py``.
"""

from __future__ import annotations

import os

for _name in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    if os.environ.get(_name) != "1":
        raise SystemExit(f"set {_name}=1 before running the replay")

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import multiprocessing  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402

STUDIES = ("canonical-ctmle-sequences", "option-patience", "ctmle-derivative")
PILOT_KEYS = 10
RANDOM_KEYS = 50
#: The stated seed of the random replay keys and of the pilot keys (disjoint draws).
SELECTION_SEED = 20261119

_STATE: dict[str, Any] = {"arm": "builtin", "paths": [], "records": []}
_JOBS: dict[str, list[Any]] = {}
#: ``--keys FILE``: restrict ``margins`` to, and set ``replay`` to, the listed keys.
ONLY: set[tuple[str, int, int]] | None = None


# ------------------------------------------------------------------- path measurements


def _gradient_and_scale(fit: Any, x: np.ndarray, codes: np.ndarray, w: np.ndarray) -> Any:
    """The loss gradient and the coordinate scales at a solution, in standardized units."""
    used = fit.scale > 0.0
    z = (x[:, used] - fit.center[used]) / fit.scale[used]
    prob = fit.predict_proba(x)
    k = prob.shape[1]
    y = np.zeros_like(prob)
    y[np.arange(codes.size), codes] = 1.0
    n = codes.size
    gradient = z.T @ (w[:, None] * (prob - y)) / n
    scale = (z**2).T @ (w[:, None] * prob * (1.0 - prob)) / n
    coef = fit.coef[used]
    if k == 2:
        return gradient[:, 1:], scale[:, 1:], coef[:, 1:]
    return gradient, scale, coef


def _margins(fit: Any, gradient: np.ndarray, scale: np.ndarray, coef: np.ndarray) -> np.ndarray:
    zero = coef == 0.0
    return np.where(zero, fit.penalty - np.abs(gradient), np.abs(coef) * scale)


def _measure(fast: list[Any] | None, slow: list[Any], x: Any, y: Any, weights: Any, classes: Any):
    from cleverly.learners import _l1_logistic as l1

    matrix = np.asarray(x, dtype=float)
    labels = np.asarray(y)
    order = np.unique(labels) if classes is None else np.asarray(classes)
    codes = np.searchsorted(order, labels).astype(np.int64)
    raw = np.ones(labels.size) if weights is None else np.asarray(weights, dtype=float)
    w = l1._normalized(raw)
    entry: dict[str, Any] = {
        "n": int(labels.size),
        "p": int(matrix.shape[1]),
        "k": int(order.size),
        "penalties": len(slow),
        "min_margin": float("inf"),
    }
    if fast is not None:
        entry.update(prob_gap=0.0, grad_gap=0.0, flips=0, flip_margin=float("inf"))
    for index, s in enumerate(slow):
        if s.constant is not None or s.penalty <= 0.0:
            continue
        gs, cs, bs = _gradient_and_scale(s, matrix, codes, w)
        margin = _margins(s, gs, cs, bs)
        if margin.size:
            entry["min_margin"] = min(entry["min_margin"], float(np.min(margin)))
        if fast is None:
            continue
        f = fast[index]
        entry["prob_gap"] = max(
            entry["prob_gap"], float(np.max(np.abs(f.predict_proba(matrix) - s.predict_proba(matrix))))
        )
        if f.constant is not None:
            continue
        gf, _, bf = _gradient_and_scale(f, matrix, codes, w)
        entry["grad_gap"] = max(entry["grad_gap"], float(np.max(np.abs(gf - gs))))
        flipped = (bf == 0.0) != (bs == 0.0)
        if flipped.any():
            entry["flips"] += int(flipped.sum())
            entry["flip_margin"] = min(entry["flip_margin"], float(np.min(margin[flipped])))
    return entry


def install() -> None:
    """Wrap ``penalty_path`` and ``cv_penalty`` where C-TMLE reads them, and ``CTMLE.fit``.

    Only C-TMLE's own paths change arm: ``L1Logistic`` (a declared learner) also calls
    ``penalty_path``, and ``l1_solver`` does not reach it, so a call outside the C-TMLE wrappers
    runs unchanged and unmeasured.
    """
    from cleverly.estimators import ctmle
    from cleverly.learners import _l1_logistic as l1

    original = l1.penalty_path
    original_cv = l1.cv_penalty

    def penalty_path(x, y, weights, lambdas, classes=None, *, layer="the fit", solver="builtin", work=None):  # noqa: E501
        if not _STATE.get("in_ctmle"):
            return original(x, y, weights, lambdas, classes, layer=layer, solver=solver, work=work)
        # A glmstar fallback re-enters penalty_path by its module name; outside C-TMLE's
        # wrappers that call runs unchanged, so the calls below never recurse here.
        _STATE["in_ctmle"] = False
        try:
            slow = original(x, y, weights, lambdas, classes, layer=layer)
            if _STATE["arm"] == "builtin":
                _STATE["paths"].append(_measure(None, slow, x, y, weights, classes))
                return slow
            used = l1.L1Work()
            fast = original(
                x, y, weights, lambdas, classes, layer=layer, solver="glmstar", work=used
            )
        finally:
            _STATE["in_ctmle"] = True
        entry = _measure(fast, slow, x, y, weights, classes)
        entry.update(polished=used.polished, fallbacks=used.fallbacks, reasons=list(used.reasons))
        _STATE["paths"].append(entry)
        return fast

    def entering(function):  # type: ignore[no-untyped-def]
        def wrapped(*args, **kwargs):  # type: ignore[no-untyped-def]
            outer = _STATE.get("in_ctmle", False)
            _STATE["in_ctmle"] = True
            try:
                return function(*args, **kwargs)
            finally:
                _STATE["in_ctmle"] = outer

        return wrapped

    l1.penalty_path = penalty_path
    ctmle.penalty_path = entering(penalty_path)
    ctmle.cv_penalty = entering(original_cv)
    fit = ctmle.CTMLE.fit

    def recorded_fit(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        result = fit(self, *args, **kwargs)
        try:
            for single in _singles(result):
                record = getattr(single, "extra", {}).get("ctmle")
                if record is not None:
                    _STATE["records"].append(_record(record, single))
        except Exception:  # the record is evidence, never a reason to fail the study's fit
            _STATE["records"].append({"error": traceback.format_exc(limit=2)})
        return result

    ctmle.CTMLE.fit = recorded_fit


def _singles(result: Any) -> list[Any]:
    try:
        return [result.single()]
    except Exception:
        return list(getattr(result, "results", []) or [])


def _floats(values: Any) -> list[float]:
    return [float(v) for v in np.asarray(values, dtype=float).ravel()]


def _record(record: Any, single: Any) -> dict[str, Any]:
    out: dict[str, Any] = {"type": type(record).__name__, "strategy": str(record.strategy)}
    try:  # a multi-arm result has no single estimate and raises here (acceptance review 1)
        estimate = getattr(single, "estimate", None)
    except ValueError:
        estimate = None
    if estimate is not None and hasattr(estimate, "psi"):
        out["psi"] = float(estimate.psi)
        out["variance"] = float(getattr(estimate, "variance", float("nan")))
    if out["type"] == "CTMLESelection":
        out.update(
            selected=int(record.selected),
            n_steps=[int(v) for v in record.n_steps],
            path=[list(map(str, names)) for names in record.path],
            labels=[str(v) for v in record.labels],
            final=None if record.final is None else int(record.final),
            stopped_at=None if record.stopped_at is None else int(record.stopped_at),
            cv_risk=_floats(record.cv_risk),
            train_risk=_floats(record.train_risk),
        )
    elif out["type"] == "CTMLEDerivativeFit":
        out.update(
            source=str(record.source),
            penalties=[[float(a), float(b)] for a, b in record.penalties],
            cv_risk=[_floats(r) for r in record.cv_risk],
        )
    return out


# ------------------------------------------------------------------------- key capture


def _capture(slug: str) -> list[Any]:
    from tests.studies.evidence import asymmetric_refit, band_rerun

    record = band_rerun.record_for(slug)
    return [*asymmetric_refit.capture_primary(record), *asymmetric_refit.capture_properties(record)]


def _cells(job: Any) -> dict[str, list[int]]:
    """Each cell's key positions, in replicate order."""
    out: dict[str, list[tuple[int, int]]] = {}
    for position, key in enumerate(job.keys):
        out.setdefault(str(job.cell_of(key)), []).append((int(job.replicate_of(key)), position))
    return {cell: [p for _, p in sorted(items)] for cell, items in out.items()}


def _fit_task(task: tuple[str, int, int, str]) -> dict[str, Any]:
    from tests.studies.evidence import band_rerun

    slug, job_index, position, arm = task
    job = _JOBS[slug][job_index]
    key = job.keys[position]
    _STATE.update(arm=arm, paths=[], records=[])
    started, wall = time.process_time(), time.monotonic()
    out: dict[str, Any] = {
        "study": slug,
        "job": job_index,
        "label": job.label,
        "position": position,
        "cell": str(job.cell_of(key)),
        "replicate": int(job.replicate_of(key)),
        "arm": arm,
    }
    try:
        drawn = None if job.draw is None else job.draw(key)
        value = job.fit_one(key, drawn)
        rows = band_rerun.rows_of(value, job.rows_at)
        out["rows"] = [
            {
                name: (float(row[name]) if row.get(name) is not None else None)
                for name in ("estimate", "std_error")
                if name in row
            }
            | {k: str(row[k]) for k in ("estimand", "scenario", "cell", "property") if k in row}
            for row in rows
        ]
        out["error"] = None
    except Exception as raised:
        out["rows"], out["error"] = [], f"{type(raised).__name__}: {raised}"
    out["paths"] = list(_STATE["paths"])
    out["records"] = list(_STATE["records"])
    out["cpu_seconds"] = time.process_time() - started
    out["wall_seconds"] = time.monotonic() - wall
    return out


def _run(tasks: list[tuple[str, int, int, str]], jobs: int, path: Path) -> list[dict[str, Any]]:
    done: set[tuple[str, int, int, str]] = set()
    results: list[dict[str, Any]] = []
    if path.exists():
        for line in path.read_text().splitlines():
            item = json.loads(line)
            results.append(item)
            done.add((item["study"], item["job"], item["position"], item["arm"]))
    todo = [t for t in tasks if t not in done]
    print(f"{len(done)} done, {len(todo)} to fit -> {path}", flush=True)
    context = multiprocessing.get_context("fork")
    with path.open("a") as handle, context.Pool(jobs, initializer=install) as pool:
        for count, item in enumerate(pool.imap_unordered(_fit_task, todo), 1):
            handle.write(json.dumps(item, allow_nan=True) + "\n")
            handle.flush()
            results.append(item)
            if count % 10 == 0 or count == len(todo):
                print(f"  {count}/{len(todo)}", flush=True)
    return results


# --------------------------------------------------------------------------- commands


def _environment() -> dict[str, Any]:
    import importlib.metadata as md

    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=False
    ).stdout.strip()
    return {
        "head": head,
        "harness_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "python": sys.version.split()[0],
        "glmstar": md.version("glmstar"),
        "numpy": md.version("numpy"),
        "scipy": md.version("scipy"),
        "nproc": os.cpu_count(),
    }


def _load_jobs() -> None:
    for slug in STUDIES:
        _JOBS[slug] = _capture(slug)


def project(out: Path, jobs: int) -> None:
    """Fit replicate 0 of every cell under the built-in arm: which cells read the path, and
    what each costs."""
    _load_jobs()
    tasks = [
        (slug, j, positions[0], "builtin")
        for slug in STUDIES
        for j, job in enumerate(_JOBS[slug])
        for positions in _cells(job).values()
    ]
    results = _run(tasks, jobs, out / "project.jsonl")
    summary = []
    for item in results:
        job = _JOBS[item["study"]][item["job"]]
        cell_keys = _cells(job)[item["cell"]]
        summary.append(
            {
                "study": item["study"],
                "job": item["job"],
                "cell": item["cell"],
                "keys": len(cell_keys),
                "paths": len(item["paths"]),
                "cpu_seconds": round(item["cpu_seconds"], 2),
                "error": item["error"],
            }
        )
    reading = [s for s in summary if s["paths"]]
    hours = sum(s["keys"] * s["cpu_seconds"] for s in reading) / 3600
    (out / "project.json").write_text(
        json.dumps(
            {"environment": _environment(), "cells": summary, "margin_pass_cpu_hours": hours},
            indent=1,
        )
    )
    for s in summary:
        print(s)
    print(f"margin pass (built-in arm over every path key): {hours:.1f} CPU-hours")


def _path_cells(out: Path) -> dict[tuple[str, int], set[str]]:
    data = json.loads((out / "project.json").read_text())
    cells: dict[tuple[str, int], set[str]] = {}
    for s in data["cells"]:
        if s["paths"]:
            cells.setdefault((s["study"], s["job"]), set()).add(s["cell"])
    return cells


def _path_keys(out: Path) -> list[tuple[str, int, int]]:
    keys = []
    cells = _path_cells(out)
    for slug in STUDIES:
        for j, job in enumerate(_JOBS[slug]):
            for cell, positions in _cells(job).items():
                if cell in cells.get((slug, j), set()):
                    keys.extend((slug, j, p) for p in positions)
    return keys


def _draws(out: Path) -> tuple[dict[str, list[tuple[str, int, int]]], dict[str, list[Any]]]:
    """The pilot keys and the random replay keys of each study, disjoint, from the stated seed."""
    rng = np.random.default_rng(SELECTION_SEED)
    pilot: dict[str, list[tuple[str, int, int]]] = {}
    random_keys: dict[str, list[Any]] = {}
    keys = _path_keys(out)
    for slug in STUDIES:
        own = [k for k in keys if k[0] == slug]
        chosen = rng.choice(len(own), size=min(len(own), PILOT_KEYS + RANDOM_KEYS), replace=False)
        picked = [own[i] for i in chosen]
        pilot[slug] = picked[:PILOT_KEYS]
        random_keys[slug] = picked[PILOT_KEYS:]
    return pilot, random_keys


def pilot(out: Path, jobs: int) -> None:
    _load_jobs()
    keys, _ = _draws(out)
    tasks = [(s, j, p, arm) for slug in STUDIES for s, j, p in keys[slug] for arm in ("builtin", "glmstar")]
    _run(tasks, jobs, out / "pilot.jsonl")
    (out / "pilot-environment.json").write_text(json.dumps(_environment(), indent=1))


def margins(out: Path, jobs: int) -> None:
    _load_jobs()
    pilot_keys, _ = _draws(out)
    excluded = {k for keys in pilot_keys.values() for k in keys}
    tasks = [(s, j, p, "builtin") for s, j, p in _path_keys(out) if (s, j, p) not in excluded]
    if ONLY is not None:
        tasks = [t for t in tasks if t[:3] in ONLY]
    _run(tasks, jobs, out / "margins.jsonl")
    (out / "margins-environment.json").write_text(json.dumps(_environment(), indent=1))


def replay(out: Path, jobs: int) -> None:
    _load_jobs()
    _, random_keys = _draws(out)
    tolerances = json.loads((out / "tolerances.json").read_text())
    near = json.loads((out / "near-ties.json").read_text())["keys"]
    # The first key of every path-reading cell joins the set, so each cell (the three-class
    # multi_arm path, cross-fitted, missing-outcome and clustered cells included) is replayed.
    firsts = {
        (slug, j, _cells(_JOBS[slug][j])[cell][0])
        for (slug, j), cells in _path_cells(out).items()
        for cell in cells
    }
    chosen = (
        {tuple(k) for keys in random_keys.values() for k in keys}
        | {tuple(k) for k in near}
        | firsts
    )
    if ONLY is not None:  # a targeted rerun: exactly the listed keys
        chosen = set(ONLY)
    tasks = [(s, j, p, arm) for s, j, p in sorted(chosen) for arm in ("builtin", "glmstar")]
    _run(tasks, jobs, out / "replay.jsonl")
    (out / "replay-environment.json").write_text(
        json.dumps({**_environment(), "tolerances": tolerances}, indent=1)
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("project", "pilot", "margins", "replay"))
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--out", type=Path, default=Path("k2c-replay-out"))
    parser.add_argument("--keys", type=Path, default=None, help="JSON list of [study, job, position]")
    arguments = parser.parse_args()
    global ONLY
    if arguments.keys is not None:
        ONLY = {(str(s), int(j), int(p)) for s, j, p in json.loads(arguments.keys.read_text())}
    arguments.out.mkdir(parents=True, exist_ok=True)
    {"project": project, "pilot": pilot, "margins": margins, "replay": replay}[arguments.command](
        arguments.out, arguments.jobs
    )


if __name__ == "__main__":
    main()
