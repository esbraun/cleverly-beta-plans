"""X142 9z Part B: base against head on the stratified incremental MSM study's dose cells.

Fits the continuous-dose configurations of ``tests/studies/stratified_incremental_msm_properties.py``
(``continuous_*``, ``dose_*`` and ``dose_wrong_*``) on their declared keys and seeds, at one BLAS
thread, once with the base worktree and once with the head worktree, each in its own process.
For every fit it records each reported coefficient's estimate, variance and influence-curve
norm, and every numeric field of the rows the study publishes, then compares base and head at
the tolerance plan-9z.md declares before the run: relative 1e-10, absolute 1e-13.

    python rows/X142/9z-measurements/msm_tile_identity.py \
        --base <base worktree>/src --head <head worktree>/src \
        --out rows/X142/9z-measurements/identity.json [--replicates 3]
"""

from __future__ import annotations

import argparse
import json
import os
import pickle
import subprocess
import sys
import tempfile
from pathlib import Path

RTOL, ATOL = 1e-10, 1e-13
PREFIXES = ("continuous", "dose_")


def _side(src: str, replicates: int, dump: str) -> None:
    """Run in a child process: fit the dose keys with the worktree whose ``src`` is given."""
    root = str(Path(src).resolve().parent)
    sys.path[:0] = [src, root]
    os.chdir(root)
    import warnings

    import numpy as np

    from cleverly.estimators import TMLE
    from tests.studies import stratified_incremental_msm_properties as study

    warnings.simplefilter("ignore")
    captured: list[dict[str, list[float]]] = []
    original = TMLE.fit

    def recording(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        out = original(self, *args, **kwargs)
        for result in out.values():
            captured.append(
                {
                    name: [
                        float(e.psi),
                        float(e.variance),
                        float(np.linalg.norm(np.asarray(e.influence_curve, dtype=float))),
                    ]
                    for name, e in result.items()
                }
            )
        return out

    TMLE.fit = recording  # type: ignore[method-assign]
    configurations = tuple(
        key for _, key, _, _ in study.BATCHES if key.startswith(PREFIXES)
    )
    records = {}
    for key in study._payloads(replicates, configurations=configurations):
        family, batch, replicate, *_ = key[0]
        captured.clear()
        rows = study._fit_replication(key, study._draw(key))
        numeric = [
            {k: float(v) for k, v in row.items() if isinstance(v, (int, float, np.floating))}
            for row in rows
        ]
        records[f"{family}/{batch}/{replicate}"] = {"fits": list(captured), "rows": numeric}
        print(f"{family}/{batch}/{replicate}: {len(captured)} fit(s), {len(rows)} row(s)", flush=True)
    with open(dump, "wb") as handle:
        pickle.dump(records, handle)


def _compare(base: dict, head: dict) -> dict:
    worst = {"relative": 0.0, "absolute": 0.0, "where": None}
    by_label: dict[str, dict[str, float]] = {}
    misses: list[str] = []
    compared = 0

    def check(where: str, a: float, b: float) -> None:
        nonlocal compared
        compared += 1
        gap = abs(a - b)
        if gap > ATOL + RTOL * abs(a):
            misses.append(f"{where}: base {a!r}, head {b!r}")
        relative = gap / abs(a) if a else (0.0 if gap == 0 else float("inf"))
        label = where.rsplit("/", 1)[-1]
        entry = by_label.setdefault(label, {"absolute": 0.0, "relative": 0.0, "largest": 0.0})
        entry["absolute"] = max(entry["absolute"], gap)
        entry["largest"] = max(entry["largest"], abs(a))
        if gap > ATOL:
            entry["relative"] = max(entry["relative"], relative)
        if gap > worst["absolute"]:
            worst["absolute"] = gap
        if relative > worst["relative"] and gap > ATOL:
            worst["relative"], worst["where"] = relative, where

    if set(base) != set(head):
        misses.append(f"keys differ: {sorted(set(base) ^ set(head))}")
    for key in sorted(set(base) & set(head)):
        b, h = base[key], head[key]
        if len(b["fits"]) != len(h["fits"]) or len(b["rows"]) != len(h["rows"]):
            misses.append(f"{key}: different numbers of fits or rows")
            continue
        for i, (fb, fh) in enumerate(zip(b["fits"], h["fits"])):
            for name in fb:
                for label, x, y in zip(("psi", "variance", "ic_norm"), fb[name], fh.get(name, [])):
                    check(f"{key}/fit{i}/{name}/{label}", x, y)
        for i, (rb, rh) in enumerate(zip(b["rows"], h["rows"])):
            for column in rb:
                if column in rh:
                    check(f"{key}/row{i}/{column}", rb[column], rh[column])
    return {
        "tolerance": {"relative": RTOL, "absolute": ATOL},
        "compared": compared,
        "keys": len(base),
        "largest": worst,
        "by_label": by_label,
        "misses": misses,
        "passed": not misses,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--out")
    parser.add_argument("--replicates", type=int, default=3)
    parser.add_argument("--side")
    parser.add_argument("--dump")
    arguments = parser.parse_args()
    if arguments.side:
        _side(arguments.side, arguments.replicates, arguments.dump)
        return
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    env.pop("PYTHONPATH", None)
    dumps = {}
    with tempfile.TemporaryDirectory() as scratch:
        for label, src in (("base", arguments.base), ("head", arguments.head)):
            dumps[label] = str(Path(scratch) / f"{label}.pkl")
            subprocess.run(
                [sys.executable, "-I", __file__, "--side", src, "--dump", dumps[label],
                 "--replicates", str(arguments.replicates)],
                check=True,
                env=env,
            )
        with open(dumps["base"], "rb") as a, open(dumps["head"], "rb") as b:
            report = _compare(pickle.load(a), pickle.load(b))
    report["base"], report["head"] = arguments.base, arguments.head
    report["replicates"] = arguments.replicates
    Path(arguments.out).write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: report[k] for k in ("compared", "keys", "largest", "passed")}, indent=1))
    print(f"{len(report['misses'])} miss(es)")


if __name__ == "__main__":
    main()
