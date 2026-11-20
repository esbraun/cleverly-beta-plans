"""K2d key selection (plan rev 3.1, Mode and replay rule, items 4 and 5).

Run from a cleverly-tmle worktree (it captures the studies' keys as ``replay.py`` does)::

    PYTHONPATH=<arm>/src:<arm> python select.py pilot DIR    # needs DIR/project-baseline.json
    PYTHONPATH=<arm>/src:<arm> python select.py replay DIR   # needs DIR/tolerances.json too

``pilot`` writes ``pilot-keys.json`` and ``pilot-strata.json``: eleven strata, drawn in the listed
order without replacement across strata, ten keys each (all of a smaller stratum), seed
``20261120``. ``replay`` writes ``replay-keys.json`` and ``replay-sources.json``: the K2c margin
keys within the K2d delta of a decision, 50 path keys per study (seed ``20261121``), the first key
of every path-reading cell, every key the K2c replay refit, every learner-cell key, and K2c's 30
pilot keys. A key of the K2c records is matched to this capture by (study, job, position), and its
recorded cell and replicate must agree, or the selection stops.
"""

from __future__ import annotations

import gzip
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
K2C = HERE.parent / "k2c-replay"
sys.path.insert(0, str(HERE))

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
              "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

import replay as harness  # noqa: E402

PILOT_SEED = 20261120
RANDOM_SEED = 20261121
PER_STRATUM = 10
RANDOM_KEYS = 50
LEARNER_CELLS = {("canonical-ctmle-sequences", "binary_learners"), ("option-patience", "stream/lc2_learners")}
K2C_FILES = {
    "pilot": [K2C / "pilot" / "pilot.jsonl"],
    "margins": [K2C / "run" / "margins.jsonl.gz", K2C / "run-three-class" / "margins.jsonl.gz"],
    "replay": [K2C / "run" / "replay.jsonl.gz", K2C / "run-three-class" / "replay.jsonl.gz"],
}


def _lines(path: Path) -> list[dict[str, Any]]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _k2c(kind: str) -> dict[tuple[str, int, int], list[dict[str, Any]]]:
    out: dict[tuple[str, int, int], list[dict[str, Any]]] = {}
    for path in K2C_FILES[kind]:
        for item in _lines(path):
            out.setdefault((item["study"], int(item["job"]), int(item["position"])), []).append(item)
    return out


def _path_cells(directory: Path) -> dict[tuple[str, int], set[str]]:
    data = json.loads((directory / "project-baseline.json").read_text())
    cells: dict[tuple[str, int], set[str]] = {}
    for s in data["cells"]:
        if s["paths"]:
            cells.setdefault((s["study"], s["job"]), set()).add(s["cell"])
    return cells


def _all_keys(directory: Path) -> dict[tuple[str, int, int], tuple[str, int]]:
    """Every path key, with its cell and replicate."""
    harness._load_jobs()
    cells = _path_cells(directory)
    out: dict[tuple[str, int, int], tuple[str, int]] = {}
    for slug in harness.STUDIES:
        for j, job in enumerate(harness._JOBS[slug]):
            for position, key in enumerate(job.keys):
                cell = str(job.cell_of(key))
                if cell in cells.get((slug, j), set()):
                    out[(slug, j, position)] = (cell, int(job.replicate_of(key)))
    return out


def _check(keys: dict[tuple[str, int, int], tuple[str, int]], items: dict[Any, list[dict[str, Any]]]) -> None:
    for key, recorded in items.items():
        if key in keys:
            cell, replicate = keys[key]
            if recorded[0]["cell"] != cell or int(recorded[0]["replicate"]) != replicate:
                raise SystemExit(f"K2c key {key} is {recorded[0]['cell']}/{recorded[0]['replicate']}, "
                                 f"this capture says {cell}/{replicate}")


def _smaller_penalty(items: list[dict[str, Any]]) -> float:
    values = [
        min(pair)
        for item in items
        for record in item.get("records", [])
        if record.get("type") == "CTMLEDerivativeFit"
        for pair in record.get("penalties", [])
    ]
    return min(values, default=math.nan)


def pilot(directory: Path) -> None:
    keys = _all_keys(directory)
    margins, k2c_pilot, k2c_replay = _k2c("margins"), _k2c("pilot"), _k2c("replay")
    for items in (margins, k2c_pilot, k2c_replay):
        _check(keys, items)
    polished = {
        k for source in (k2c_pilot, k2c_replay) for k, items in source.items()
        if any(item.get("arm") == "glmstar" and any(p.get("polished", 0) > 0 for p in item.get("paths", []))
               for item in items)
    }
    derivative = [k for k in keys if k[0] == "ctmle-derivative"]

    def band(lower: float, upper: float) -> list[tuple[str, int, int]]:
        out = []
        for k in derivative:
            value = _smaller_penalty(margins.get(k, []) + k2c_pilot.get(k, []))
            if math.isfinite(value) and lower <= value < upper:
                out.append(k)
        return out

    def cells(study: str, *parts: str) -> list[tuple[str, int, int]]:
        return [k for k in keys if k[0] == study and any(part in keys[k][0] for part in parts)]

    strata = [
        ("derivative, smaller penalty below 1e-4", band(-math.inf, 1e-4)),
        ("derivative, smaller penalty 1e-4 to 5e-4", band(1e-4, 5e-4)),
        ("derivative, smaller penalty above 5e-4", band(5e-4, math.inf)),
        ("derivative, treatment-correct cells", cells("ctmle-derivative", "treatment_correct")),
        ("derivative, three-class cells", cells("ctmle-derivative", "multi_arm")),
        ("derivative, cross-fitted cells", cells("ctmle-derivative", "cross_fitted")),
        ("glmstar-polished in K2c", sorted(polished & set(keys))),
        ("lasso cells", cells("canonical-ctmle-sequences", "lasso")),
        ("patience cells", cells("option-patience", "lc2_lasso")),
        ("binary_learners", cells("canonical-ctmle-sequences", "binary_learners")),
        ("lc2_learners", cells("option-patience", "lc2_learners")),
    ]
    rng = np.random.default_rng(PILOT_SEED)
    chosen: list[tuple[str, int, int]] = []
    report = []
    for name, members in strata:
        pool = sorted(set(members) - set(chosen))
        take = min(PER_STRATUM, len(pool))
        picked = [pool[i] for i in rng.choice(len(pool), size=take, replace=False)] if take else []
        chosen.extend(picked)
        report.append({"stratum": name, "members": len(members), "available": len(pool), "drawn": picked})
    (directory / "pilot-keys.json").write_text(json.dumps([list(k) for k in chosen]))
    (directory / "pilot-strata.json").write_text(json.dumps({"seed": PILOT_SEED, "strata": report}, indent=1))
    for row in report:
        print(row["stratum"], row["members"], row["available"], len(row["drawn"]))


def replay(directory: Path) -> None:
    keys = _all_keys(directory)
    tol = json.loads((directory / "tolerances.json").read_text())
    margins, k2c_pilot, k2c_replay = _k2c("margins"), _k2c("pilot"), _k2c("replay")
    for items in (margins, k2c_pilot, k2c_replay):
        _check(keys, items)
    import judge  # the K2d judge's margin rules

    near = set()
    for k, items in margins.items():
        for item in items:
            risk = min((judge.risk_margin(r) for r in item["records"]), default=math.inf)
            active = min((p.get("min_margin", math.inf) for p in item["paths"]), default=math.inf)
            missing = any("error" in r for r in item["records"])
            if missing or risk <= tol["delta_risk"] or active <= tol["delta_active"]:
                near.add(k)
    rng = np.random.default_rng(RANDOM_SEED)
    random_keys = set()
    for slug in harness.STUDIES:
        own = sorted(k for k in keys if k[0] == slug)
        picked = rng.choice(len(own), size=min(RANDOM_KEYS, len(own)), replace=False)
        random_keys |= {own[i] for i in picked}
    firsts = {}
    for k, (cell, replicate) in keys.items():
        group = (k[0], k[1], cell)
        if group not in firsts or replicate < keys[firsts[group]][1]:
            firsts[group] = k
    learners = {k for k, (cell, _) in keys.items() if (k[0], cell) in LEARNER_CELLS}
    sources = {
        "near_ties": near & set(keys),
        "random": random_keys,
        "first_of_cell": set(firsts.values()),
        "k2c_replay": set(k2c_replay) & set(keys),
        "learner_cells": learners,
        "k2c_pilot": set(k2c_pilot) & set(keys),
    }
    union = sorted(set().union(*sources.values()))
    (directory / "replay-keys.json").write_text(json.dumps([list(k) for k in union]))
    (directory / "replay-sources.json").write_text(
        json.dumps({"seed": RANDOM_SEED, "keys": len(union), "sources": {n: len(s) for n, s in sources.items()},
                    "tolerances": tol}, indent=1)
    )
    print({n: len(s) for n, s in sources.items()}, "total", len(union))


if __name__ == "__main__":
    {"pilot": pilot, "replay": replay}[sys.argv[1]](Path(sys.argv[2]))
