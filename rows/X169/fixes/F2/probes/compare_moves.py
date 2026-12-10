"""X169-F2: compare SurvivalCTMLE selection moves before and after the blocked censoring fit.

The F2 change fits the pooled censoring (g2) candidates over row blocks instead of on one
stacked design, and replaces the dense alias check with a blocked TSQR followed by
Gram-Schmidt at tolerance 1e-11.  Both changes move the fitted coefficients by rounding only,
but a greedy selection compares candidate losses, so a rounding change can flip a near tie and
change a move.  This script refits the study's ``SurvivalCTMLE`` arm on every replicate of
``survival-ctmle`` (7 gated cells x 1,600 and 8 reported cells x 400) in two source trees and
compares the selection of each (scenario, replicate, arm) record.

Usage (one virtual environment for both trees, so only the source differs)::

    python compare_moves.py run --tree OLD_TREE --out OUT/old --jobs J [--shard I/K]
    python compare_moves.py run --tree NEW_TREE --out OUT/new --jobs J [--shard I/K]
    python compare_moves.py compare OUT/old OUT/new --report OUT/comparison.md

``run`` writes one CSV per chunk of 25 replicates of one cell and skips chunks already written,
so a relaunch resumes.  ``compare`` needs every chunk of both trees.

Verdict (declared before the run): the change is rounding-only for the study when, on every
record, the move sequence, the selected position, the selected g1 and g2 terms and the dropped
term counts are identical, and every estimate differs by at most 1e-8 in absolute value.  Any
difference in a move or a selected term means the survival-ctmle study is regenerated on the
new code before the F2 PR merges.  An estimate difference above 1e-8 with identical moves is
reported and judged in the row (it would point at a fit difference above rounding).
"""

from __future__ import annotations

import argparse
import multiprocessing
import os
import sys
import warnings
from pathlib import Path

CHUNK = 25
ESTIMATE_TOLERANCE = 1e-8


def _bind_tree(tree: Path) -> None:
    """Import ``cleverly`` and ``tests.studies`` from ``tree`` and check that they did."""
    tree = tree.resolve()
    sys.path.insert(0, str(tree))
    sys.path.insert(0, str(tree / "src"))
    import cleverly
    import tests.studies.survival_ctmle as study

    for module in (cleverly, study):
        if not Path(module.__file__).resolve().is_relative_to(tree):
            raise SystemExit(f"{module.__name__} imported from {module.__file__}, not {tree}")


def _cells(cap: int | None = None) -> list[tuple[str, int, int, str]]:
    """``(scenario, n, replicates, kind)`` of every cell, in a fixed order.

    ``cap`` limits each cell's replicates, for a smoke run only.
    """
    import tests.studies.survival_ctmle as study

    sizes = study.STUDY.sizes(study.PRIMARY_N)
    cells = [(s, sizes[s], study.PRIMARY_REPLICATES, "gated") for s in study.GATED_SCENARIOS]
    cells += [
        (s, study.SCENARIOS[s][3], study.REPORTED_REPLICATES, "reported")
        for s in study.REPORTED_SCENARIOS
    ]
    if cap is not None:
        cells = [(s, n, min(r, cap), kind) for s, n, r, kind in cells]
    return cells


def _draw(scenario: str, n: int, replicate: int, kind: str):
    import tests.studies.survival_ctmle as study
    import tests.studies.survival_ctmle_properties as properties

    if kind == "gated":
        return study.draw_scenario(scenario, n, replicate)[0]
    return study.draw_from_seed(scenario, n, properties.reported_seed(scenario, replicate))[0]


def _records(task: tuple[str, int, int, str, int]) -> list[dict]:
    """The selection record of each arm of one replicate's ``SurvivalCTMLE`` fit."""
    import tests.studies.survival_ctmle as study

    scenario, n, replicate, kind, _ = task
    frame = _draw(scenario, n, replicate, kind)
    base = {"scenario": scenario, "kind": kind, "replicate": replicate, "n": n}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = study.fit(frame, scenario, study.CTMLE_ARM)
    except Exception as error:  # noqa: BLE001 - a refusal is a record too
        return [{**base, "arm": arm, "error": f"{type(error).__name__}: {error}"} for arm in study.ARMS]
    estimates = {
        f"psi[{name}]": repr(float(result[name].psi)) for name in study.ESTIMAND_NAMES
    }
    rows = []
    for arm in study.ARMS:
        record = result.selection[(arm, study.HORIZON)]
        g1, g2 = record.selected_terms
        rows.append(
            {
                **base,
                "arm": arm,
                "error": "",
                "moves": repr(record.moves),
                "selected": int(record.selected),
                "g1_selected": "|".join(g1),
                "g2_selected": "|".join(g2),
                "dropped_terms": repr(tuple(int(v) for v in record.dropped_terms)),
                "clipped": repr(tuple(int(v) for v in record.clipped)),
                "n_steps": repr(tuple(int(v) for v in record.n_steps)),
                "cv_risk": repr(tuple(float(v) for v in record.cv_risk)),
                "train_risk": repr(tuple(float(v) for v in record.train_risk)),
                **estimates,
            }
        )
    return rows


def _chunks(shard: int, shards: int, cap: int | None) -> list[tuple[str, int, str, int, int]]:
    tasks = []
    for scenario, n, replicates, kind in _cells(cap):
        for start in range(0, replicates, CHUNK):
            tasks.append((scenario, n, kind, start, min(start + CHUNK, replicates)))
    return tasks[shard::shards]


def run(tree: Path, out: Path, jobs: int, shard: int, shards: int, cap: int | None) -> None:
    import pandas as pd

    _bind_tree(tree)
    out.mkdir(parents=True, exist_ok=True)
    (out / "tree.txt").write_text(f"{tree.resolve()}\n")
    todo = [c for c in _chunks(shard, shards, cap) if not (out / _name(c)).exists()]
    print(f"{len(todo)} chunks to fit in shard {shard + 1}/{shards}", flush=True)
    with multiprocessing.get_context("fork").Pool(jobs) as pool:
        for chunk in todo:
            scenario, n, kind, start, stop = chunk
            tasks = [(scenario, n, r, kind, 0) for r in range(start, stop)]
            rows = [row for part in pool.map(_records, tasks, chunksize=1) for row in part]
            target = out / _name(chunk)
            pd.DataFrame(rows).to_csv(target.with_suffix(".tmp"), index=False)
            os.replace(target.with_suffix(".tmp"), target)
            print(f"wrote {target.name}", flush=True)


def _name(chunk: tuple[str, int, str, int, int]) -> str:
    scenario, _, _, start, stop = chunk
    return f"{scenario}__{start:04d}-{stop:04d}.csv"


def _load(directory: Path):
    import pandas as pd

    files = sorted(directory.glob("*__*.csv"))
    frame = pd.concat([pd.read_csv(f, keep_default_na=False, dtype=str) for f in files])
    return frame.set_index(["scenario", "replicate", "arm"]).sort_index()


def compare(old_dir: Path, new_dir: Path, report: Path, tree: Path | None) -> int:
    import ast

    import numpy as np

    old, new = _load(old_dir), _load(new_dir)
    if tree is not None:
        _bind_tree(tree)
        expected = sum(r for _, _, r, _ in _cells()) * 2
        for label, frame in (("old", old), ("new", new)):
            if len(frame) != expected:
                raise SystemExit(f"{label}: {len(frame)} records, expected {expected}")
    if not old.index.equals(new.index):
        raise SystemExit("the two trees hold different records")
    identity = ["error", "moves", "selected", "g1_selected", "g2_selected", "dropped_terms"]
    lines = ["# X169-F2 selection-move comparison", ""]
    lines.append(f"Records per tree: {len(old)}.  Old tree: {old_dir}.  New tree: {new_dir}.")
    lines.append("")
    differs = np.zeros(len(old), dtype=bool)
    for column in identity:
        mask = (old[column] != new[column]).to_numpy()
        differs |= mask
        lines.append(f"- `{column}` differs on {int(mask.sum())} records")
    for column in ("clipped", "n_steps"):
        mask = (old[column] != new[column]).to_numpy()
        lines.append(f"- `{column}` differs on {int(mask.sum())} records (reported)")
    psi_columns = [c for c in old.columns if c.startswith("psi[")]
    ok = old["error"] == ""
    worst = 0.0
    for column in psi_columns:
        a = old.loc[ok, column].astype(float).to_numpy()
        b = new.loc[ok, column].astype(float).to_numpy()
        gap = float(np.max(np.abs(a - b))) if len(a) else 0.0
        worst = max(worst, gap)
        lines.append(f"- largest |old - new| of `{column}`: {gap:.3g}")

    def risk_gap(column: str) -> float:
        gaps = [
            max(abs(x - y) for x, y in zip(ast.literal_eval(p), ast.literal_eval(q)))
            for p, q, same in zip(old.loc[ok, column], new.loc[ok, column], ~differs[ok.to_numpy()])
            if same
        ]
        return max(gaps, default=0.0)

    lines.append(f"- largest |old - new| of a cv_risk entry (identical moves): {risk_gap('cv_risk'):.3g}")
    lines.append(f"- largest |old - new| of a train_risk entry (identical moves): {risk_gap('train_risk'):.3g}")
    lines.append("")
    moved = int(differs.sum())
    if moved:
        verdict = f"MOVES DIFFER on {moved} records: regenerate survival-ctmle on the new code."
    elif worst > ESTIMATE_TOLERANCE:
        verdict = f"Moves identical; an estimate moved by {worst:.3g} > {ESTIMATE_TOLERANCE:g}: judge in the row."
    else:
        verdict = "ROUNDING ONLY: every move, selection and term count identical; estimates within 1e-8."
    lines.append(f"**Verdict:** {verdict}")
    if moved:
        lines += ["", "| scenario | replicate | arm | column | old | new |", "| --- | --- | --- | --- | --- | --- |"]
        for key in old.index[differs][:200]:
            for column in identity:
                if old.at[key, column] != new.at[key, column]:
                    lines.append(f"| {key[0]} | {key[1]} | {key[2]} | {column} | {old.at[key, column]} | {new.at[key, column]} |")
    report.write_text("\n".join(lines) + "\n")
    print(verdict)
    return 1 if moved else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("run")
    one.add_argument("--tree", type=Path, required=True)
    one.add_argument("--out", type=Path, required=True)
    one.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    one.add_argument("--shard", default="1/1")
    one.add_argument("--cap", type=int, help="replicates per cell, smoke runs only")
    two = sub.add_parser("compare")
    two.add_argument("old", type=Path)
    two.add_argument("new", type=Path)
    two.add_argument("--report", type=Path, required=True)
    two.add_argument("--tree", type=Path, help="a tree to count the expected records from")
    args = parser.parse_args()
    if args.command == "run":
        shard, shards = (int(v) for v in args.shard.split("/"))
        run(args.tree, args.out, args.jobs, shard - 1, shards, args.cap)
        return 0
    return compare(args.old, args.new, args.report, args.tree)


if __name__ == "__main__":
    raise SystemExit(main())
