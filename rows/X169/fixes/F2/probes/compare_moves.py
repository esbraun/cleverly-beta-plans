"""X169-F2: compare SurvivalCTMLE selection moves before and after the blocked censoring fit.

The F2 change fits the pooled censoring (g2) candidates over row blocks instead of on one
stacked design, and replaces the dense alias check with a blocked TSQR followed by
Gram-Schmidt at tolerance 1e-11.  Both changes should move the fitted coefficients by
rounding only, but a greedy selection compares candidate losses, so a rounding change can flip
a near tie and change a move.  This script refits the study's ``SurvivalCTMLE`` arm on every
replicate of ``survival-ctmle`` (7 gated cells x 1,600 and 8 reported cells x 400) in two
source trees and compares the selection of each (scenario, replicate, arm) record.

Scope.  The study's pooled g2 stack holds at most n x 2 rows (4,000), far below the block
size of 65,536, so every study fit is one block: the comparison tests the alias change and
layout rounding in the study's regime.  ``--block-rows 512`` (new tree only) forces several
blocks, as a witness of the multi-block summation; it is reported, not part of the verdict.

Usage (one virtual environment for both trees, so only the source differs; each tree a
dedicated clean worktree at a fixed commit)::

    python compare_moves.py run --tree OLD --out OUT/old --jobs J [--shard I/K]
    python compare_moves.py run --tree NEW --out OUT/new --jobs J [--shard I/K]
    python compare_moves.py compare OUT/old OUT/new --tree NEW --report OUT/comparison.md
    # controls
    python compare_moves.py run --tree OLD --out OUT/null --jobs J --cap 25
    python compare_moves.py compare OUT/old OUT/null --tree NEW --cap 25 --report OUT/null.md
    python compare_moves.py selftest OUT/old --tree NEW --report OUT/selftest.md
    python compare_moves.py run --tree NEW --out OUT/blocks --jobs J --cap 25 --block-rows 512
    python compare_moves.py compare OUT/old OUT/blocks --tree NEW --cap 25 --report OUT/blocks.md

``run`` writes one CSV per chunk of 25 replicates of one cell, skips chunks already written,
and refuses to resume into a directory whose recorded tree, commit, environment, cap or block
size differ, so a relaunch resumes safely.  ``compare`` requires exactly the expected chunks
in both directories (the first ``--cap`` replicates of each cell when given).

Verdict (declared before the run): the change is rounding-only for the study when, on every
record, the error type, the move sequence, the selected position, the selected g1 and g2
terms, and the dropped-term, clip and restart (n_steps) tuples are identical, and every
estimate and standard error differs by at most 1e-8 in absolute value (NaN or infinite on one
side only counts as a difference).  Any difference in those identity columns, or a non-finite
mismatch, means the survival-ctmle study is regenerated on the new code before the F2 PR
merges (exit 1).  A value gap above 1e-8 with identical identity columns is judged in the row
(exit 2).  The report also gives the count of value gaps above 1e-12, the relative cv_risk
gaps, the selection margins (how close ``selected`` came to flipping), records whose cv_risk
moved far above rounding with the same selection (a selection-fold path flip, which no fold
keeps), and per cell how many records dropped an aliased term (whether the alias code ran).
"""

from __future__ import annotations

import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_variable] = "1"
os.environ["PYTHONHASHSEED"] = "0"

import argparse  # noqa: E402
import ast  # noqa: E402
import json  # noqa: E402
import multiprocessing  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import warnings  # noqa: E402
from collections import defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

CHUNK = 25
ESTIMATE_TOLERANCE = 1e-8
REPORT_TOLERANCE = 1e-12
#: A relative cv_risk move above this, with the same selection, is read as a fold-path flip.
FOLD_FLIP_RELATIVE = 1e-6
IDENTITY = (
    "error_type", "moves", "selected", "g1_selected", "g2_selected", "dropped_terms",
    "clipped", "n_steps",
)


def _bind_tree(tree: Path, block_rows: int | None = None) -> None:
    """Import ``cleverly`` and ``tests.studies`` from ``tree`` and check that they did."""
    tree = tree.resolve()
    sys.path.insert(0, str(tree))
    sys.path.insert(0, str(tree / "src"))
    import cleverly
    import tests.studies.survival_ctmle as study

    for module in (cleverly, study):
        if not Path(module.__file__).resolve().is_relative_to(tree):
            raise SystemExit(f"{module.__name__} imported from {module.__file__}, not {tree}")
    if block_rows is not None:
        from cleverly.longitudinal import collaborative

        if not hasattr(collaborative, "_G2_BLOCK_ROWS"):
            raise SystemExit("--block-rows needs the new tree (no _G2_BLOCK_ROWS here)")
        collaborative._G2_BLOCK_ROWS = int(block_rows)


def _meta(tree: Path, cap: int | None, block_rows: int | None) -> dict:
    import numpy
    import scipy
    import sklearn

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(tree), *args], capture_output=True, text=True, check=True
        ).stdout.strip()

    try:
        blas = numpy.show_config(mode="dicts").get("Build Dependencies", {}).get("blas", {})
    except TypeError:  # an older numpy prints only
        blas = {}
    return {
        "tree": str(tree.resolve()),
        "commit": git("rev-parse", "HEAD"),
        "dirty": bool(git("status", "--porcelain", "--untracked-files=no")),
        "python": sys.version.split()[0],
        "numpy": numpy.__version__,
        "scipy": scipy.__version__,
        "sklearn": sklearn.__version__,
        "blas": f"{blas.get('name')} {blas.get('version')}",
        "cap": cap,
        "block_rows": block_rows,
    }


def _cells(cap: int | None = None) -> list[tuple[str, int, int, str]]:
    """``(scenario, n, replicates, kind)`` of every cell, in a fixed order.

    ``cap`` limits each cell to its first ``cap`` replicates (controls only).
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


def _chunks(cap: int | None) -> list[tuple[str, int, str, int, int]]:
    tasks = []
    for scenario, n, replicates, kind in _cells(cap):
        for start in range(0, replicates, CHUNK):
            tasks.append((scenario, n, kind, start, min(start + CHUNK, replicates)))
    return tasks


def _name(chunk: tuple[str, int, str, int, int]) -> str:
    scenario, _, _, start, stop = chunk
    return f"{scenario}__{start:04d}-{stop:04d}.csv"


def _draw(scenario: str, n: int, replicate: int, kind: str):
    import tests.studies.survival_ctmle as study
    import tests.studies.survival_ctmle_properties as properties

    if kind == "gated":
        return study.draw_scenario(scenario, n, replicate)[0]
    return study.draw_from_seed(scenario, n, properties.reported_seed(scenario, replicate))[0]


def _records(task: tuple[str, int, int, str]) -> tuple[tuple[str, int], list[dict]]:
    """The selection record of each arm of one replicate's ``SurvivalCTMLE`` fit."""
    import tests.studies.survival_ctmle as study

    scenario, n, replicate, kind = task
    frame = _draw(scenario, n, replicate, kind)
    base = {"scenario": scenario, "kind": kind, "replicate": replicate, "n": n}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = study.fit(frame, scenario, study.CTMLE_ARM)
    except Exception as error:  # noqa: BLE001 - a refusal is a record too
        return (scenario, replicate), [
            {**base, "arm": arm, "error_type": type(error).__name__, "error": str(error)}
            for arm in study.ARMS
        ]
    estimates = {}
    for name in study.ESTIMAND_NAMES:
        estimate = result[name]
        estimates[f"psi[{name}]"] = repr(float(estimate.psi))
        estimates[f"se[{name}]"] = repr(float(study.reported_inference(estimate)[0]))
    rows = []
    for arm in study.ARMS:
        record = result.selection[(arm, study.HORIZON)]
        g1, g2 = record.selected_terms
        rows.append(
            {
                **base,
                "arm": arm,
                "error_type": "",
                "error": "",
                "moves": repr(record.moves),
                "selected": int(record.selected),
                "g1_selected": repr(tuple(g1)),
                "g2_selected": repr(tuple(g2)),
                "dropped_terms": repr(tuple(int(v) for v in record.dropped_terms)),
                "clipped": repr(tuple(int(v) for v in record.clipped)),
                "n_steps": repr(tuple(int(v) for v in record.n_steps)),
                "cv_risk": repr(tuple(float(v) for v in record.cv_risk)),
                "train_risk": repr(tuple(float(v) for v in record.train_risk)),
                **estimates,
            }
        )
    return (scenario, replicate), rows


def run(
    tree: Path, out: Path, jobs: int, shard: int, shards: int, cap: int | None,
    block_rows: int | None,
) -> None:
    import pandas as pd

    _bind_tree(tree, block_rows)
    meta = _meta(tree, cap, block_rows)
    if meta["dirty"]:
        raise SystemExit(f"{tree} has uncommitted changes")
    out.mkdir(parents=True, exist_ok=True)
    recorded = out / "tree.json"
    if recorded.exists():
        before = json.loads(recorded.read_text())
        if before != meta:
            raise SystemExit(f"{out} was written by {before}, not {meta}: use a new directory")
    else:
        recorded.write_text(json.dumps(meta, indent=1) + "\n")
    todo = [c for c in _chunks(cap)[shard::shards] if not (out / _name(c)).exists()]
    print(f"{len(todo)} chunks to fit in shard {shard + 1}/{shards}", flush=True)
    owner = {}
    tasks = []
    for chunk in todo:
        scenario, n, kind, start, stop = chunk
        for r in range(start, stop):
            owner[(scenario, r)] = chunk
            tasks.append((scenario, n, r, kind))
    pending: dict[tuple, list] = defaultdict(list)
    done: dict[tuple, int] = defaultdict(int)
    with multiprocessing.get_context("fork").Pool(jobs, maxtasksperchild=50) as pool:
        for key, rows in pool.imap_unordered(_records, tasks, chunksize=1):
            chunk = owner[key]
            pending[chunk].extend(rows)
            done[chunk] += 1
            if done[chunk] == chunk[4] - chunk[3]:
                target = out / _name(chunk)
                frame = pd.DataFrame(pending.pop(chunk)).sort_values(["replicate", "arm"])
                frame.to_csv(target.with_suffix(".tmp"), index=False)
                os.replace(target.with_suffix(".tmp"), target)
                print(f"wrote {target.name}", flush=True)


def _load(directory: Path, cap: int | None):
    import pandas as pd

    expected = sorted(_name(c) for c in _chunks(cap))
    missing = [name for name in expected if not (directory / name).exists()]
    if missing:
        raise SystemExit(f"{directory}: {len(missing)} chunks missing, e.g. {missing[:3]}")
    frames = [pd.read_csv(directory / name, keep_default_na=False, dtype=str) for name in expected]
    frame = pd.concat(frames).fillna("")
    frame["replicate"] = frame["replicate"].astype(int)
    frame = frame.set_index(["scenario", "replicate", "arm"]).sort_index()
    if frame.index.has_duplicates:
        raise SystemExit(f"{directory}: duplicate records")
    meta = json.loads((directory / "tree.json").read_text())
    return frame, meta


def _floats(values):
    import numpy as np

    return np.array([float(v) if v != "" else np.nan for v in values])


def compare(old_dir: Path, new_dir: Path, report: Path, tree: Path, cap: int | None) -> int:
    import numpy as np

    _bind_tree(tree)
    old, old_meta = _load(old_dir, cap)
    new, new_meta = _load(new_dir, cap)
    for column in set(old.columns) | set(new.columns):
        for frame in (old, new):
            if column not in frame:
                frame[column] = ""
    if not old.index.equals(new.index):
        raise SystemExit("the two trees hold different records")
    expected = sum(r for _, _, r, _ in _cells(cap)) * 2
    if len(old) != expected:
        raise SystemExit(f"{len(old)} records, expected {expected}")
    lines = ["# X169-F2 selection-move comparison", ""]
    lines.append(f"Records per tree: {len(old)} (cap {cap}).")
    lines.append(f"- old: `{json.dumps(old_meta)}`")
    lines.append(f"- new: `{json.dumps(new_meta)}`")
    environment = sorted(
        k for k in old_meta
        if k not in ("tree", "commit", "block_rows", "cap") and old_meta[k] != new_meta.get(k)
    )
    if environment:
        lines.append(f"- WARNING: environments differ in {environment}")
    lines += ["", "## Identity columns (verdict)"]
    differs = np.zeros(len(old), dtype=bool)
    for column in IDENTITY:
        mask = (old[column] != new[column]).to_numpy()
        differs |= mask
        lines.append(f"- `{column}` differs on {int(mask.sum())} records")
    ok = ((old["error_type"] == "") & (new["error_type"] == "")).to_numpy()
    lines.append(f"- records with an error in either tree: {int((~ok).sum())}")
    lines += ["", "## Estimates and standard errors"]
    worst, worst_key, above_report, nonfinite = 0.0, None, 0, 0
    for column in [c for c in old.columns if c.startswith(("psi[", "se["))]:
        a, b = _floats(old.loc[ok, column]), _floats(new.loc[ok, column])
        finite = np.isfinite(a) & np.isfinite(b)
        same_nan = np.isnan(a) & np.isnan(b)
        same_inf = np.isinf(a) & np.isinf(b) & (a == b)
        mismatch = ~finite & ~same_nan & ~same_inf
        nonfinite += int(mismatch.sum())
        gaps = np.where(finite, np.abs(a - b), 0.0)
        above_report += int((gaps > REPORT_TOLERANCE).sum())
        largest = float(gaps.max()) if gaps.size else 0.0
        if largest > worst:
            worst, worst_key = largest, old.index[ok][int(gaps.argmax())]
        lines.append(f"- largest |old - new| of `{column}`: {largest:.3g}")
    lines.append(f"- non-finite on one side only, or differing non-finite values: {nonfinite}")
    lines.append(
        f"- value gaps above {REPORT_TOLERANCE:g}: {above_report}; worst {worst:.3g} at {worst_key}"
    )
    lines += ["", "## Risks, margins and fold paths"]
    same = ok & ~differs
    rel_gaps, margins, fold_flips = [], [], []
    for key, p, q, chosen in zip(
        old.index[same], old.loc[same, "cv_risk"], new.loc[same, "cv_risk"],
        old.loc[same, "selected"],
    ):
        x, y = np.array(ast.literal_eval(p), float), np.array(ast.literal_eval(q), float)
        both = np.isfinite(x) & np.isfinite(y)
        rel = np.where(both, np.abs(x - y) / np.maximum(np.abs(x), 1e-300), 0.0)
        rel_gaps.append(float(rel.max(initial=0.0)))
        if rel.max(initial=0.0) > FOLD_FLIP_RELATIVE:
            fold_flips.append(key)
        s = int(chosen)
        others = np.delete(x, s)
        others = others[np.isfinite(others)]
        if others.size and np.isfinite(x[s]):
            margins.append((others.min() - x[s]) / max(abs(x[s]), 1e-300))
    train = []
    for p, q in zip(old.loc[same, "train_risk"], new.loc[same, "train_risk"]):
        pairs = [
            abs(a - b) / max(abs(a), 1e-300)
            for a, b in zip(ast.literal_eval(p), ast.literal_eval(q))
            if np.isfinite(a) and np.isfinite(b)
        ]
        train.append(max(pairs, default=0.0))
    largest_gap = max(rel_gaps, default=0.0)
    lines.append(f"- largest relative cv_risk gap (identical identity columns): {largest_gap:.3g}")
    lines.append(f"- largest relative train_risk gap: {max(train, default=0.0):.3g}")
    margins_ = np.array(margins)
    if margins_.size:
        lines.append(
            f"- relative selection margin: min {margins_.min():.3g}, 1st percentile "
            f"{np.percentile(margins_, 1):.3g}; records with a margin under 100x the largest "
            f"gap: {int((margins_ < 100 * largest_gap).sum())}"
        )
    lines.append(
        f"- fold-path flips (relative cv_risk move above {FOLD_FLIP_RELATIVE:g} with the same "
        f"selection): {len(fold_flips)} {fold_flips[:20]}"
    )
    lines += ["", "## Was the alias code exercised (records with a nonzero dropped-term count)"]
    for scenario in dict.fromkeys(old.index.get_level_values(0)):
        rows = old.loc[scenario]
        count = sum(any(ast.literal_eval(v)) for v in rows["dropped_terms"] if v)
        lines.append(f"- {scenario}: {count} of {len(rows)}")
    lines.append("")
    moved = int(differs.sum())
    if moved or nonfinite:
        verdict = (
            f"IDENTITY DIFFERS on {moved} records ({nonfinite} non-finite mismatches): "
            "regenerate survival-ctmle on the new code."
        )
        code = 1
    elif worst > ESTIMATE_TOLERANCE:
        verdict = (
            f"Identity columns equal; a value moved by {worst:.3g} > {ESTIMATE_TOLERANCE:g}: "
            "judge in the row."
        )
        code = 2
    else:
        verdict = "ROUNDING ONLY: every identity column equal; estimates and SEs within 1e-8."
        code = 0
    lines.append(f"**Verdict:** {verdict}")
    if moved:
        lines += [
            "", "| scenario | replicate | arm | column | old | new |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for key in old.index[differs][:200]:
            for column in IDENTITY:
                if old.at[key, column] != new.at[key, column]:
                    lines.append(
                        f"| {key[0]} | {key[1]} | {key[2]} | {column} | "
                        f"{old.at[key, column]} | {new.at[key, column]} |"
                    )
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(lines) + "\n")
    print(verdict)
    return code


def selftest(base: Path, tree: Path, report: Path) -> int:
    """Deliberate mutations of one record: ``compare`` must flag each one."""
    import pandas as pd

    _bind_tree(tree)
    work = report.parent / "selftest"

    def set_first(frame, column, value):
        frame = frame.copy()
        frame.at[0, column] = value(frame.at[0, column])
        return frame

    def psi(frame):
        return next(c for c in frame.columns if c.startswith("psi["))

    mutations = {
        "moves": (lambda f: set_first(f, "moves", lambda v: "(None,)"), 1),
        "g2_selected": (lambda f: set_first(f, "g2_selected", lambda v: "('Z',)"), 1),
        "clipped": (lambda f: set_first(f, "clipped", lambda v: "(9,)"), 1),
        "n_steps": (lambda f: set_first(f, "n_steps", lambda v: "(9,)"), 1),
        "psi_nan": (lambda f: set_first(f, psi(f), lambda v: "nan"), 1),
        "psi_plus_1e-6": (lambda f: set_first(f, psi(f), lambda v: repr(float(v) + 1e-6)), 2),
        "unchanged": (lambda f: f, 0),
    }
    sizes = {s: r for s, _, r, _ in _cells(json.loads((base / "tree.json").read_text())["cap"])}
    first_cell = _chunks(1)[0][0]
    results = []
    for label, (mutate, expected) in mutations.items():
        left, right = work / label / "old", work / label / "new"
        for target in (left, right):
            if target.exists():
                shutil.rmtree(target)
            target.mkdir(parents=True)
            shutil.copy(base / "tree.json", target / "tree.json")
        for chunk in _chunks(1):
            scenario = chunk[0]
            source = base / _name((scenario, 0, "", 0, min(CHUNK, sizes[scenario])))
            frame = pd.read_csv(source, keep_default_na=False, dtype=str)
            frame = frame[frame["replicate"] == "0"].reset_index(drop=True)
            frame.to_csv(left / _name(chunk), index=False)
            changed = mutate(frame) if scenario == first_cell else frame
            changed.to_csv(right / _name(chunk), index=False)
        code = compare(left, right, work / label / "report.md", tree, 1)
        results.append((label, code, expected))
    lines = ["# compare_moves selftest", ""]
    lines += [f"- {label}: exit {code} (expected {expected})" for label, code, expected in results]
    passed = all(code == expected for _, code, expected in results)
    lines.append(f"**{'PASS' if passed else 'FAIL'}**")
    report.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if passed else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("run")
    one.add_argument("--tree", type=Path, required=True)
    one.add_argument("--out", type=Path, required=True)
    one.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    one.add_argument("--shard", default="1/1")
    one.add_argument("--cap", type=int, help="first CAP replicates per cell (controls only)")
    one.add_argument("--block-rows", type=int, help="new tree only: force g2 blocks this size")
    two = sub.add_parser("compare")
    two.add_argument("old", type=Path)
    two.add_argument("new", type=Path)
    two.add_argument("--report", type=Path, required=True)
    two.add_argument("--tree", type=Path, required=True, help="a tree to count records from")
    two.add_argument("--cap", type=int)
    three = sub.add_parser("selftest")
    three.add_argument("base", type=Path, help="a run directory holding each cell's first chunk")
    three.add_argument("--tree", type=Path, required=True)
    three.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "run":
        shard, shards = (int(v) for v in args.shard.split("/"))
        run(args.tree, args.out, args.jobs, shard - 1, shards, args.cap, args.block_rows)
        return 0
    if args.command == "selftest":
        return selftest(args.base, args.tree, args.report)
    return compare(args.old, args.new, args.report, args.tree, args.cap)


if __name__ == "__main__":
    raise SystemExit(main())
