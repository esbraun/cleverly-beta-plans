"""X138 p02b: recalibration of the default library's cost model as its fits really run
(plan-a1.md revision 5, items 1 to 5 and "Runs").

Usage (from the plans repo root, cleverly-tmle's venv):
    python rows/X138/probes/p02b_calibrate.py grid --out DIR
    python rows/X138/probes/p02b_calibrate.py threads --out DIR --threads 1,2,4
    python rows/X138/probes/p02b_calibrate.py threads --out DIR --threads 1,2,4,8,16 --members boosting
    python rows/X138/probes/p02b_calibrate.py engine --out DIR --designs DESIGN_DIR

Every fit goes through ``cleverly.learners._fitting.fit_learner`` with ``follow_threads=True``
inside ``cleverly.learners.thread_limit(k)``, the call ``SuperLearner._cross_validate`` makes,
with ``sample_weight=np.ones(n)`` (arm "ones") or none (arm "plain"). CPU is user plus system
seconds of this process and its descendants (psutil); wall is ``perf_counter``. Each record
carries the design's class counts (binary: 2 distinct values or constant; coded: 3 to 32;
continuous: more than 32; counted with a cap at 33).

``grid`` (one thread; ``OMP_NUM_THREADS`` and BLAS set to 1): both tasks, in the order core,
interior, plain, holdout. After the core set it writes ``trim.json`` once (plan "Runs": the
projection is elapsed core wall plus every remaining fit priced by the current cost model times
the core set's measured/modelled wall ratio per (member, task); the trim level is the smallest
of 0 to 3 whose projection is at most 20 h, else 3), and applies it. Records go to
``grid.jsonl``; holdout records go to ``holdout.jsonl`` only and are never printed.

``threads`` (OpenMP left as the machine has it): the thread arm, records to
``threads-<host>.jsonl``, with ``machine-<host>.json`` holding the CPU description.

``engine``: times every ``*.npz`` in ``--designs`` (arrays ``x``, ``y``; scalars ``task``,
``name``) with ones weights, one thread, 3 repeats, records to ``engine.jsonl`` (never printed).

Every mode appends one JSON line per fit and skips fits already in its output, so it resumes.
"""

from __future__ import annotations

import argparse
import os
import sys

MODE = sys.argv[1] if len(sys.argv) > 1 else ""
if MODE in ("grid", "engine"):
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[var] = "1"

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import platform  # noqa: E402
import socket  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import psutil  # noqa: E402
from scipy.optimize import brentq  # noqa: E402

HARNESS = Path(__file__).resolve().parents[3] / "external-review" / "library-audit-2026-12-06"
sys.path.insert(0, str(HARNESS))

from harness.data import CovariateLayout, covariates  # noqa: E402

from cleverly.learners import thread_limit  # noqa: E402
from cleverly.learners._cost import core_seconds  # noqa: E402
from cleverly.learners._fitting import fit_learner  # noqa: E402
from cleverly.learners.library import default_library  # noqa: E402

TASKS = ("classification", "regression")
MIXED_P = {12: 8, 106: 30, 355: 100, 213: 60}  # encoded width -> harness p (p02's widths)
CORE_ROWS = (500, 1_000, 2_000, 5_000, 10_000, 30_000)
CORE_WIDTHS = (12, 106, 355)
FAMILIES = ("mixed", "binary", "coded", "continuous")
BUDGET_H = 20.0


def repeats_for(n: int) -> int:
    return 3 if n <= 10_000 else 2


# ------------------------------------------------------------------------------------------
# Cells: (set, family, rows, width, prevalence, repeats, arm, members, trim_level)
# trim_level: the cell is dropped when the run's trim level is >= this value (0 = never).
# ------------------------------------------------------------------------------------------


def grid_cells(task: str) -> list[dict]:
    cells: list[dict] = []

    def add(kind, family, n, w, prev=0.5, repeats=None, arm="ones", members=None, trim=0):
        cells.append({"set": kind, "family": family, "rows": n, "width": w, "prev": prev,
                      "repeats": repeats or repeats_for(n), "arm": arm, "members": members,
                      "trim": trim})

    for family in FAMILIES:
        for w in CORE_WIDTHS:
            for n in CORE_ROWS:
                add("core", family, n, w, trim=3 if (n == 500 and w == 12) else 0)
    if task == "classification":
        for w in CORE_WIDTHS:
            for n in CORE_ROWS:
                add("core", "mixed", n, w, prev=0.05, trim=3 if (n == 500 and w == 12) else 0)
    for family in ("q0.25", "q0.5", "q0.75", "thirds"):
        for w in (106, 355):
            for n in (2_000, 10_000):
                add("interior", family, n, w, trim=2 if (family == "q0.75" and n == 2_000) else 0)
    for family in FAMILIES:
        for w in CORE_WIDTHS:
            for n in CORE_ROWS:
                add("plain", family, n, w, arm="plain",
                    members=("hist_gradient_boosting", "lasso"),
                    trim=3 if (n == 500 and w == 12) else 0)
    add("holdout", "mixed", 90_000, 106, repeats=1)
    add("holdout", "mixed", 90_000, 355, repeats=1)
    add("holdout", "q0.5", 60_000, 213, repeats=3)
    add("holdout", "continuous", 60_000, 213, repeats=3)
    add("holdout", "binary", 3_000, 44, prev=0.05, repeats=3)
    add("holdout", "coded", 2_000, 106, repeats=3)
    return cells


# ------------------------------------------------------------------------------------------
# Designs
# ------------------------------------------------------------------------------------------


def stream(*parts) -> np.random.Generator:
    """A named seed stream: the same data for every member and repeat of a cell."""
    digest = hashlib.sha256(json.dumps(["x138-p02b", *parts]).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "little"))


def _class_sizes(family: str, w: int) -> tuple[int, int, int]:
    if family == "binary":
        return w, 0, 0
    if family == "coded":
        return 0, w, 0
    if family == "continuous":
        return 0, 0, w
    if family == "thirds":
        b = w // 3
        c = w // 3
        return b, c, w - b - c
    if family.startswith("q"):
        cont = round(float(family[1:]) * w)
        return w - cont, 0, cont
    raise ValueError(family)


def _synthetic(family: str, n: int, w: int, rng: np.random.Generator) -> np.ndarray:
    n_bin, n_cod, n_cont = _class_sizes(family, w)
    blocks = []
    if n_bin:
        p = rng.uniform(0.1, 0.5, size=n_bin)
        blocks.append((rng.random((n, n_bin)) < p).astype(float))
    if n_cod:
        levels = np.exp(rng.uniform(np.log(3), np.log(33), size=n_cod)).astype(int).clip(3, 32)
        blocks.append(np.floor(rng.random((n, n_cod)) * levels).astype(float))
    if n_cont:
        cont = np.empty((n, n_cont))
        cont[:, 0] = rng.standard_normal(n)
        for j in range(1, n_cont):
            cont[:, j] = 0.3 * cont[:, j - 1] + math.sqrt(1 - 0.09) * rng.standard_normal(n)
        blocks.append(cont)
    return np.hstack(blocks)


def _signal(x: np.ndarray, sizes: tuple[int, int, int]) -> np.ndarray:
    """Linear in the first 8 columns of each class present, plus one interaction."""
    cols, start = [], 0
    for size in sizes:
        cols.extend(range(start, start + min(8, size)))
        start += size
    z = x[:, cols]
    z = (z - z.mean(axis=0)) / np.where(z.std(axis=0) > 0, z.std(axis=0), 1.0)
    beta = np.linspace(0.6, -0.4, len(cols))
    s = z @ beta
    if len(cols) >= 2:
        s = s + 0.3 * z[:, 0] * z[:, 1]
    return s


def design(family: str, n: int, w: int, prev: float, task: str) -> tuple[np.ndarray, np.ndarray]:
    rng = stream(family, n, w, prev, task)
    if family == "mixed":
        frame = covariates(n, CovariateLayout(MIXED_P[w]), rng)
        x = pd.get_dummies(frame, drop_first=True, dtype=float).to_numpy(dtype=float)
        counts = class_counts(x)
        sizes = counts  # columns are not ordered by class; signal on the first 8 of each class
        order = np.argsort([_kind(x[:, j]) for j in range(x.shape[1])], kind="stable")
        s = _signal(x[:, order], sizes)
    else:
        x = _synthetic(family, n, w, rng)
        s = _signal(x, _class_sizes(family, w))
    if task == "classification":
        shift = brentq(lambda c: float(np.mean(1 / (1 + np.exp(-(s + c))))) - prev, -30, 30)
        y = (rng.random(n) < 1 / (1 + np.exp(-(s + shift)))).astype(float)
    else:
        y = s + rng.standard_normal(n)
    return x, y


def _kind(col: np.ndarray) -> int:
    distinct = len(np.unique(col[: min(len(col), 200_000)])[:33])
    return 0 if distinct <= 2 else (1 if distinct <= 32 else 2)


def class_counts(x: np.ndarray) -> tuple[int, int, int]:
    kinds = [_kind(x[:, j]) for j in range(x.shape[1])]
    return kinds.count(0), kinds.count(1), kinds.count(2)


# ------------------------------------------------------------------------------------------
# Timing
# ------------------------------------------------------------------------------------------

_PROC = psutil.Process()


def cpu_seconds() -> float:
    total = 0.0
    for proc in [_PROC, *_PROC.children(recursive=True)]:
        try:
            t = proc.cpu_times()
        except psutil.Error:
            continue
        total += t.user + t.system + getattr(t, "children_user", 0.0) + getattr(
            t, "children_system", 0.0)
    return total


def time_fit(template, x, y, arm: str, threads: int) -> tuple[float, float]:
    weights = np.ones(len(y)) if arm == "ones" else None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with thread_limit(threads):
            cpu0, wall0 = cpu_seconds(), time.perf_counter()
            fit_learner(template, x, y, weights, follow_threads=True)
            wall, cpu = time.perf_counter() - wall0, cpu_seconds() - cpu0
    return cpu, wall


def _read(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def _key(r: dict) -> tuple:
    return (r["set"], r["task"], r["member"], r["family"], r["rows"], r["width"], r["prev"],
            r["arm"], r["threads"], r["repeat"])


def _write(path: Path, record: dict, show: bool) -> None:
    with path.open("a") as handle:
        handle.write(json.dumps(record) + "\n")
    if show:
        print(json.dumps(record), flush=True)


# ------------------------------------------------------------------------------------------
# grid
# ------------------------------------------------------------------------------------------


def _fits(cell: dict, task: str, library: dict) -> list[str]:
    return [m for m in library if cell["members"] is None or m in cell["members"]]


def _projection(out: Path, cells_by_task: dict, libraries: dict) -> dict:
    core = [r for r in _read(out / "grid.jsonl") if r["set"] == "core"]
    elapsed = sum(r["wall_s"] for r in core)
    ratio = {}
    for task in TASKS:
        for member in libraries[task]:
            rs = [r for r in core if r["task"] == task and r["member"] == member]
            model = sum(core_seconds(member, task, r["rows"], r["width"]) or 0.0 for r in rs)
            ratio[(task, member)] = sum(r["wall_s"] for r in rs) / model if model else 1.0
    remaining = {level: 0.0 for level in range(4)}
    for task in TASKS:
        for cell in cells_by_task[task]:
            if cell["set"] == "core":
                continue
            for member in _fits(cell, task, libraries[task]):
                price = (core_seconds(member, task, cell["rows"], cell["width"]) or 0.0) * ratio[
                    (task, member)] * cell["repeats"]
                for level in range(4):
                    if cell["trim"] and level >= cell["trim"]:
                        continue
                    reps = cell["repeats"]
                    if (level >= 1 and cell["set"] == "holdout" and member == "random_forest"
                            and cell["rows"] == 60_000):
                        reps = 2
                    remaining[level] += price / cell["repeats"] * reps
    projected = {level: (elapsed + remaining[level]) / 3600 for level in range(4)}
    level = next((lv for lv in range(4) if projected[lv] <= BUDGET_H), 3)
    return {"elapsed_core_h": round(elapsed / 3600, 3),
            "projected_h": {str(k): round(v, 2) for k, v in projected.items()},
            "trim_level": level,
            "ratios": {f"{t}/{m}": round(v, 3) for (t, m), v in ratio.items()}}


def run_grid(out: Path) -> None:
    libraries = {task: dict(default_library(task, random_state=0)) for task in TASKS}
    cells_by_task = {task: grid_cells(task) for task in TASKS}
    files = {"grid": out / "grid.jsonl", "holdout": out / "holdout.jsonl"}
    done = {_key(r) for f in files.values() for r in _read(f)}
    trim_file = out / "trim.json"
    for kind in ("core", "interior", "plain", "holdout"):
        if kind != "core" and not trim_file.exists():
            decision = _projection(out, cells_by_task, libraries)
            trim_file.write_text(json.dumps(decision, indent=1) + "\n")
            print("TRIM", json.dumps(decision), flush=True)
        level = json.loads(trim_file.read_text())["trim_level"] if kind != "core" else 0
        for task in TASKS:
            for cell in cells_by_task[task]:
                if cell["set"] != kind or (cell["trim"] and level >= cell["trim"]):
                    continue
                repeats = cell["repeats"]
                members = _fits(cell, task, libraries[task])
                x = y = None
                for repeat in range(repeats):
                    for member in members:
                        if (kind == "holdout" and level >= 1 and member == "random_forest"
                                and cell["rows"] == 60_000 and repeat >= 2):
                            continue
                        base = {"set": kind, "task": task, "member": member,
                                "family": cell["family"], "rows": cell["rows"],
                                "width": cell["width"], "prev": cell["prev"], "arm": cell["arm"],
                                "threads": 1, "repeat": repeat}
                        if _key(base) in done:
                            continue
                        if x is None:
                            x, y = design(cell["family"], cell["rows"], cell["width"],
                                          cell["prev"], task)
                            counts = class_counts(x)
                        cpu, wall = time_fit(libraries[task][member], x, y, cell["arm"], 1)
                        record = {**base, "encoded_width": int(x.shape[1]),
                                  "counts": list(counts), "observed_prev": round(float(
                                      y.mean()), 4) if task == "classification" else None,
                                  "cpu_s": round(cpu, 3), "wall_s": round(wall, 3)}
                        _write(files["holdout" if kind == "holdout" else "grid"], record,
                               show=kind != "holdout")
                        done.add(_key(base))
                        if kind == "holdout":
                            print(f"holdout fit done ({member}, {task}); timing not shown",
                                  flush=True)
    print("GRID COMPLETE", flush=True)


# ------------------------------------------------------------------------------------------
# threads
# ------------------------------------------------------------------------------------------


def thread_cells(members: set[str]) -> list[dict]:
    cells = []
    if "hist_gradient_boosting" in members:
        for family in ("binary", "coded", "continuous", "mixed"):
            for w in (12, 106):
                for n in (1_000, 5_000, 30_000):
                    cells.append(("hist_gradient_boosting", family, n, w))
        for n in (1_000, 5_000, 30_000):
            cells.append(("hist_gradient_boosting", "mixed", n, 355))
    for member in ("random_forest", "lasso"):
        if member in members:
            for n in (1_000, 5_000, 30_000):
                cells.append((member, "mixed", n, 106))
            cells.append((member, "continuous", 5_000, 106))
    return cells


def run_threads(out: Path, threads: list[int], members: set[str]) -> None:
    host = socket.gethostname().split(".")[0] or "host"
    path = out / f"threads-{host}.jsonl"
    machine = out / f"machine-{host}.json"
    if not machine.exists():
        machine.write_text(json.dumps({
            "host": host, "platform": platform.platform(), "processor": platform.processor(),
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "omp_num_threads": os.environ.get("OMP_NUM_THREADS"),
        }, indent=1) + "\n")
    libraries = {task: dict(default_library(task, random_state=0)) for task in TASKS}
    done = {_key(r) for r in _read(path)}
    for member, family, n, w in thread_cells(members):
        for task in TASKS:
            x = y = None
            for k in threads:
                for repeat in range(2):
                    base = {"set": "threads", "task": task, "member": member, "family": family,
                            "rows": n, "width": w, "prev": 0.5, "arm": "ones", "threads": k,
                            "repeat": repeat}
                    if _key(base) in done:
                        continue
                    if x is None:
                        x, y = design(family, n, w, 0.5, task)
                        counts = class_counts(x)
                    cpu, wall = time_fit(libraries[task][member], x, y, "ones", k)
                    record = {**base, "host": host, "encoded_width": int(x.shape[1]),
                              "counts": list(counts), "cpu_s": round(cpu, 3),
                              "wall_s": round(wall, 3)}
                    _write(path, record, show=True)
                    done.add(_key(base))
    print("THREADS COMPLETE", flush=True)


# ------------------------------------------------------------------------------------------
# engine designs
# ------------------------------------------------------------------------------------------


def run_engine(out: Path, designs: Path) -> None:
    path = out / "engine.jsonl"
    libraries = {task: dict(default_library(task, random_state=0)) for task in TASKS}
    done = {_key(r) for r in _read(path)}
    for file in sorted(designs.glob("*.npz")):
        data = np.load(file, allow_pickle=False)
        x, y = data["x"], data["y"]
        task, name = str(data["task"]), str(data["name"])
        counts = class_counts(x)
        for repeat in range(3):
            for member, template in libraries[task].items():
                base = {"set": "engine", "task": task, "member": member, "family": name,
                        "rows": int(x.shape[0]), "width": int(x.shape[1]), "prev": None,
                        "arm": "ones", "threads": 1, "repeat": repeat}
                if _key(base) in done:
                    continue
                cpu, wall = time_fit(template, x, y, "ones", 1)
                _write(path, {**base, "counts": list(counts), "cpu_s": round(cpu, 3),
                              "wall_s": round(wall, 3)}, show=False)
                done.add(_key(base))
                print(f"engine fit done ({name}, {member}); timing not shown", flush=True)
    print("ENGINE COMPLETE", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("grid", "threads", "engine"))
    parser.add_argument("--out", required=True)
    parser.add_argument("--threads", default="1,2,4")
    parser.add_argument("--members", default="hist_gradient_boosting,random_forest,lasso")
    parser.add_argument("--designs")
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if args.mode == "grid":
        run_grid(out)
    elif args.mode == "threads":
        aliases = {"boosting": "hist_gradient_boosting", "forest": "random_forest"}
        members = {aliases.get(m, m) for m in args.members.split(",")}
        run_threads(out, [int(k) for k in args.threads.split(",")], members)
    else:
        run_engine(out, Path(args.designs))


if __name__ == "__main__":
    main()
