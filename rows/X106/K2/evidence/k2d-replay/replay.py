"""K2d decision-equivalence replay: the new built-in L1 solver against the old one (plan rev 3.1).

Two arms, each run from its own cleverly-tmle worktree with that worktree on ``PYTHONPATH``::

    OMP_NUM_THREADS=1 ... PYTHONPATH=<arm>/src:<arm> python <this file> COMMAND --arm ARM \
        --out DIR [--reference <baseline worktree>] [--jobs N]

``ARM`` is ``baseline`` (main ``4fca3008``) or ``candidate`` (the K2d head; it needs
``--reference``, the baseline worktree). Commands: ``project`` (replicate 0 of every cell, which
cells read the path), ``pilot`` (the stratified pilot keys), ``replay`` (the replay set). Each
writes ``<command>-<arm>.jsonl`` and ``<command>-<arm>-environment.json`` and resumes from its
jsonl.

**Every caller is measured.** ``penalty_path`` is wrapped on its module and on every module that
imported it by name (``estimators.ctmle``), so C-TMLE's own paths, ``cv_penalty``'s fold paths
and ``L1Logistic.fit`` are all seen; each entry names its caller (file and function). A depth
counter measures only the outermost call (a glmstar fallback re-enters). Each key records its
count of wrapped calls beside its path entries, and the count of ``_Problem`` objects built outside
the wrapper (``bypassed``: a solve the wrapper did not see), which the judge requires to be 0.

**In-call reference (candidate arm).** The candidate's call runs first and its outcome is captured.
Then the reference, main's ``_l1_logistic.py`` read from the baseline worktree and registered as
``cleverly.learners._k2d_reference`` before it executes, solves the same inputs with
``solver="builtin"`` and ``work=None``, inside ``try`` and with warnings ignored. Then
``_measure(fast=candidate, slow=reference)`` records the probability and gradient changes, the
membership flips and each flip's reference margin, inside ``try`` (an error is an unmeasured call).
Only then does the candidate's result return, or its exception re-raise, to the study. A call where
exactly one solver raises is recorded as a refusal mismatch.

**Baseline arm.** The same wrapper with ``_measure(None, own)``: the active-set margins of the
baseline solution.

The fit-level checks are in ``judge.py``. ``select.py`` writes the pilot and replay key lists from
the K2c records.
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
BASELINE_COMMIT = "4fca30081730768e8b57c762ffcc7c8656ba1f96"
#: Blobs whose identity the run records: the solver files, and the modules the reference
#: imports from the candidate package (which must be byte-identical on both heads).
SOLVER_FILES = (
    "src/cleverly/learners/_l1_logistic.py",
    "src/cleverly/learners/_glmstar.py",
    "src/cleverly/estimators/ctmle.py",
)
SHARED_FILES = ("src/cleverly/_typing.py", "src/cleverly/_warnings.py", "src/cleverly/exceptions.py")

_STATE: dict[str, Any] = {"arm": "baseline", "paths": [], "records": [], "calls": 0, "depth": 0, "bypassed": 0}
_JOBS: dict[str, list[Any]] = {}
_ARGS: dict[str, Any] = {}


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


def _measure(
    fast: list[Any] | None, slow: list[Any], x: Any, y: Any, weights: Any, classes: Any, l1: Any
):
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


def _reference() -> Any:
    """Main's ``_l1_logistic.py`` from the baseline worktree, under a private module name."""
    import importlib.util

    path = Path(_ARGS["reference"]) / "src/cleverly/learners/_l1_logistic.py"
    name = "cleverly.learners._k2d_reference"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # before it runs, or its dataclasses cannot resolve the module
    spec.loader.exec_module(module)
    return module


def install() -> None:
    """Wrap ``penalty_path`` for every caller, and ``CTMLE.fit`` to keep the records."""
    import warnings

    from cleverly.estimators import ctmle
    from cleverly.learners import _l1_logistic as l1

    original = l1.penalty_path
    reference = _reference() if _STATE["arm"] == "candidate" else None

    def penalty_path(x, y, weights, lambdas, classes=None, *, layer="the fit", solver="builtin", work=None):  # noqa: E501
        if _STATE["depth"]:
            return original(x, y, weights, lambdas, classes, layer=layer, solver=solver, work=work)
        _STATE["depth"] += 1
        _STATE["calls"] += 1
        try:
            outcome: Any = None
            raised: BaseException | None = None
            try:
                outcome = original(x, y, weights, lambdas, classes, layer=layer, solver=solver, work=work)
            except BaseException as error:  # captured, re-raised below after the measurement
                raised = error
            caller = sys._getframe(1).f_code
            entry: dict[str, Any] = {
                "caller": f"{Path(caller.co_filename).name}:{caller.co_name}",
                "candidate_error": None if raised is None else type(raised).__name__,
            }
            if reference is None:
                if raised is None:
                    try:
                        entry.update(_measure(None, outcome, x, y, weights, classes, l1))
                    except Exception:
                        entry["measure_error"] = traceback.format_exc(limit=2)
            else:
                slow = None
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        slow = reference.penalty_path(
                            x, y, weights, lambdas, classes, layer=layer, solver="builtin", work=None
                        )
                    entry["reference_error"] = None
                except Exception as error:
                    entry["reference_error"] = type(error).__name__
                entry["refusal_mismatch"] = (raised is not None) != (entry["reference_error"] is not None)
                if raised is None and slow is not None:
                    try:
                        entry.update(_measure(outcome, slow, x, y, weights, classes, reference))
                    except Exception:
                        entry["measure_error"] = traceback.format_exc(limit=2)
            _STATE["paths"].append(entry)
            if raised is not None:
                raise raised
            return outcome
        finally:
            _STATE["depth"] -= 1

    l1.penalty_path = penalty_path
    ctmle.penalty_path = penalty_path
    problem_init = l1._Problem.__init__

    def counted_init(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        # ``_Problem`` is built only inside ``penalty_path``; one built outside the wrapper is a
        # solve the wrapper never saw (implementation review finding 5).
        if not _STATE["depth"]:
            _STATE["bypassed"] += 1
        problem_init(self, *args, **kwargs)

    l1._Problem.__init__ = counted_init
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


def _cell_value(value: Any) -> Any:
    if value is None or isinstance(value, (bool, str)):
        return value
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return float(value)
    return str(value)


def _fit_task(task: tuple[str, int, int]) -> dict[str, Any]:
    from tests.studies.evidence import band_rerun

    slug, job_index, position = task
    job = _JOBS[slug][job_index]
    key = job.keys[position]
    _STATE.update(paths=[], records=[], calls=0, depth=0, bypassed=0)
    started, wall = time.process_time(), time.monotonic()
    out: dict[str, Any] = {
        "study": slug,
        "job": job_index,
        "label": job.label,
        "position": position,
        "cell": str(job.cell_of(key)),
        "replicate": int(job.replicate_of(key)),
        "arm": _STATE["arm"],
    }
    try:
        drawn = None if job.draw is None else job.draw(key)
        value = job.fit_one(key, drawn)
        rows = band_rerun.rows_of(value, job.rows_at)
        out["rows"] = [{str(k): _cell_value(v) for k, v in row.items()} for row in rows]
        out["error"] = None
    except Exception as raised:
        out["rows"], out["error"] = [], f"{type(raised).__name__}: {raised}"
    out["paths"] = list(_STATE["paths"])
    out["calls"] = int(_STATE["calls"])
    out["bypassed"] = int(_STATE["bypassed"])
    out["records"] = list(_STATE["records"])
    out["cpu_seconds"] = time.process_time() - started
    out["wall_seconds"] = time.monotonic() - wall
    return out


def _run(tasks: list[tuple[str, int, int]], jobs: int, path: Path) -> list[dict[str, Any]]:
    done: set[tuple[str, int, int]] = set()
    results: list[dict[str, Any]] = []
    if path.exists():
        for line in path.read_text().splitlines():
            item = json.loads(line)
            results.append(item)
            done.add((item["study"], item["job"], item["position"]))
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


def _blob(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _environment() -> dict[str, Any]:
    import importlib.metadata as md
    import platform

    import cleverly
    from threadpoolctl import threadpool_info

    root = Path(cleverly.__file__).resolve().parents[2]
    head = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=False
    ).stdout.strip()
    cpu = ""
    try:
        cpu = next(
            line.split(":", 1)[1].strip()
            for line in Path("/proc/cpuinfo").read_text().splitlines()
            if line.startswith("model name")
        )
    except (OSError, StopIteration):
        cpu = platform.processor()
    out: dict[str, Any] = {
        "arm": _STATE["arm"],
        "head": head,
        "cleverly": cleverly.__file__,
        "harness_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "python": sys.version.split()[0],
        "numpy": md.version("numpy"),
        "scipy": md.version("scipy"),
        "nproc": os.cpu_count(),
        "cpu": cpu,
        "threadpools": threadpool_info(),
        "blobs": {name: _blob(root / name) for name in (*SOLVER_FILES, *SHARED_FILES)},
    }
    if _STATE["arm"] == "candidate":
        base = Path(_ARGS["reference"])
        expected = subprocess.run(
            ["git", "-C", str(base), "show", f"{BASELINE_COMMIT}:{SOLVER_FILES[0]}"],
            capture_output=True,
            check=True,
        ).stdout
        reference_blob = _blob(base / SOLVER_FILES[0])
        if reference_blob != hashlib.sha1(b"blob %d\0" % len(expected) + expected).hexdigest():
            raise SystemExit("the reference module is not main's _l1_logistic.py at 4fca3008")
        shared = {name: _blob(base / name) for name in SHARED_FILES}
        if any(shared[name] != out["blobs"][name] for name in SHARED_FILES):
            raise SystemExit("a module the reference imports differs between the two heads")
        out["reference_blob"] = reference_blob
    return out


def _load_jobs() -> None:
    for slug in STUDIES:
        _JOBS[slug] = _capture(slug)


def _keys_file(path: Path) -> list[tuple[str, int, int]]:
    return sorted({(str(s), int(j), int(p)) for s, j, p in json.loads(path.read_text())})


def project(out: Path, jobs: int) -> None:
    """Fit replicate 0 of every cell: which cells read the path, and what each costs."""
    _load_jobs()
    tasks = [
        (slug, j, positions[0])
        for slug in STUDIES
        for j, job in enumerate(_JOBS[slug])
        for positions in _cells(job).values()
    ]
    arm = _STATE["arm"]
    environment = _environment()
    results = _run(tasks, jobs, out / f"project-{arm}.jsonl")
    summary = []
    for item in results:
        job = _JOBS[item["study"]][item["job"]]
        summary.append(
            {
                "study": item["study"],
                "job": item["job"],
                "cell": item["cell"],
                "keys": len(_cells(job)[item["cell"]]),
                "first": _cells(job)[item["cell"]][0],
                "paths": len(item["paths"]),
                "calls": item["calls"],
                "cpu_seconds": round(item["cpu_seconds"], 2),
                "error": item["error"],
            }
        )
    (out / f"project-{arm}.json").write_text(
        json.dumps({"environment": environment, "cells": summary}, indent=1)
    )
    for s in summary:
        print(s)


def keyed(command: str):  # type: ignore[no-untyped-def]
    def run(out: Path, jobs: int) -> None:
        _load_jobs()
        keys = _keys_file(out / f"{command}-keys.json")
        environment = _environment()
        (out / f"{command}-{_STATE['arm']}-environment.json").write_text(json.dumps(environment, indent=1))
        _run(keys, jobs, out / f"{command}-{_STATE['arm']}.jsonl")

    return run


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("project", "pilot", "replay"))
    parser.add_argument("--arm", choices=("baseline", "candidate"), required=True)
    parser.add_argument("--reference", type=Path, default=None)
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--out", type=Path, required=True)
    arguments = parser.parse_args()
    if arguments.arm == "candidate" and arguments.reference is None:
        raise SystemExit("--arm candidate needs --reference <baseline worktree>")
    _STATE["arm"] = arguments.arm
    _ARGS["reference"] = None if arguments.reference is None else str(arguments.reference)
    arguments.out.mkdir(parents=True, exist_ok=True)
    commands = {"project": project, "pilot": keyed("pilot"), "replay": keyed("replay")}
    commands[arguments.command](arguments.out, arguments.jobs)


if __name__ == "__main__":
    main()
