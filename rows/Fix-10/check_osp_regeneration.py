"""Acceptance check of the Fix-10 regeneration of ``option-stopping-point`` (plan 5.2).

Run from the cleverly-tmle root with ``PYTHONPATH=.``::

    check_osp_regeneration.py check --baseline <sha or dir> --study-dir <dir> --commit <sha>
    check_osp_regeneration.py controls --out <new dir> [--swap 400] [--jobs 4]

``check`` compares a regenerated study directory with the baseline artifacts and exits 1 on any
failed clause:

1. ``replicates.parquet``, ``summary.csv``, ``performance-tests.csv``, ``equivalence.csv``:
   byte-identical.  Primary fits take no bound.
2. ``property-replicates.parquet``: the same columns, types, keys and order.  Every row outside
   the step-bound cell equal in every column, floats bit for bit (NaN equal to NaN).
3. The step-bound cell: keys, flags and counts exactly equal; ``|delta estimate| <= 1e-6``,
   ``|delta std_error| <= 1e-9``, ``|delta residual| <= 1e-5`` (absolute, per row), and at
   least half the cell's estimates moved (a run on the old step moves none).  The
   residual is ``score / std_error`` and moves about 50 times as much as the estimate.
4. ``properties.csv``, exactly: the baseline replicate rows with the regenerated step-bound rows
   swapped in, re-summarised by the study's own code, give the regenerated file byte for byte.
   Every other line equals the baseline line, and the step-bound row keeps every verdict and
   count column.  No property-failure file is present.
5. ``manifest.json``: the subject names ``--commit`` and a clean tree, the stack (the six
   versions and ``dependency_lock_sha256``) and the configuration equal the baseline's, and
   its ``sha256`` entries are the files' hashes.

``controls`` first builds the converse case: the baseline with the step-bound cell's first
``--swap`` replicates (default all 16,400) refitted at the current code and re-summarised, which
must pass.  Each mutation is applied to a copy of that directory and must fail exactly the
clauses listed for it.  The committed artifacts against themselves, and restamped with the head
commit, must fail clause 3 alone (no estimate moved).  It exits 1 if any control misbehaves.  This file lives in the plans repo and is not
committed to cleverly-tmle.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

STUDY_PATH = "tests/canonical/option_stopping_point"
CELL = "binary_ss_newton_step_bound__widened"
BYTE_FILES = ("replicates.parquet", "summary.csv", "performance-tests.csv", "equivalence.csv")
ROWS = "property-replicates.parquet"
SUMMARY = "properties.csv"
MANIFEST = "manifest.json"
ARTIFACTS = (*BYTE_FILES, ROWS, SUMMARY)
KEYS = ("property", "cell", "replicate")
EXACT_IN_CELL = (
    "property",
    "cell",
    "role",
    "replicate",
    "n",
    "requested_replicates",
    "failed_replicates",
    "truth",
    "covered",
    "rejected",
    "rule_met",
)
LIMITS = {"estimate": 1e-6, "std_error": 1e-9, "residual": 1e-5}
#: The least share of the cell's rows whose estimate must move.  The exact step moves about 96%
#: of them (385 of the first 400); a run on the old step moves none.
MOVED_SHARE = 0.5
VERDICT_COLUMNS = (
    "property",
    "cell",
    "role",
    "n",
    "replicates",
    "failed_replicates",
    "truth",
    "coverage",
    "rejection_rate",
    "rule_met_share",
    "passed",
    "property_passed",
)
STACK = (
    "python",
    "numpy",
    "scipy",
    "pandas",
    "scikit_learn",
    "joblib",
    "dependency_lock_sha256",
)


# ------------------------------------------------------------------------------ the sources


class Source:
    """A set of study artifacts: a directory, or a cleverly-tmle commit read with git show."""

    def __init__(self, where: str, repo: Path) -> None:
        self.where = where
        self.repo = repo
        self.directory = Path(where) if Path(where).is_dir() else None

    def read(self, name: str) -> bytes:
        if self.directory is not None:
            return (self.directory / name).read_bytes()
        return subprocess.run(
            ["git", "-C", str(self.repo), "show", f"{self.where}:{STUDY_PATH}/{name}"],
            check=True,
            capture_output=True,
        ).stdout

    def exists(self, name: str) -> bool:
        if self.directory is not None:
            return (self.directory / name).exists()
        found = subprocess.run(
            ["git", "-C", str(self.repo), "cat-file", "-e", f"{self.where}:{STUDY_PATH}/{name}"],
            capture_output=True,
        )
        return found.returncode == 0

    def names(self) -> set[str]:
        if self.directory is not None:
            return {path.name for path in self.directory.iterdir() if path.is_file()}
        listed = subprocess.run(
            ["git", "-C", str(self.repo), "ls-tree", "--name-only", f"{self.where}:{STUDY_PATH}"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        return set(listed.split())

    def rows(self) -> pd.DataFrame:
        from tests.studies.evidence.manifest import read_rows

        return read_rows(io.BytesIO(self.read(ROWS)))


def failure_files() -> tuple[str, ...]:
    from tests.studies.evidence import property_failures

    return tuple(
        name
        for name in (
            getattr(property_failures, "PROPERTY_FAILURES", None),
            getattr(property_failures, "PROPERTY_ACCOUNTING", None),
            getattr(property_failures, "PROPERTY_WITNESSES", None),
        )
        if name
    )


def summary_bytes(rows: pd.DataFrame, accounting: pd.DataFrame | None = None) -> bytes:
    """``properties.csv`` as the study's code writes it from ``rows``.

    The recipe of ``tests.canonical.property_summary_identity.recomputed_bytes``, which
    reproduces the committed file byte for byte.
    """
    from tests.studies import option_stopping_point_properties as module
    from tests.studies.evidence import property_failures
    from tests.studies.evidence.manifest import write_csv

    summary = module.summarize_properties(rows)
    if accounting is not None:
        summary = property_failures.correct_properties(summary, accounting, module=module)
    buffer = io.StringIO()
    write_csv(summary, buffer)  # type: ignore[arg-type]
    return buffer.getvalue().encode("utf-8")


def swapped(base: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """The baseline rows with every step-bound row replaced by the new one of the same key."""
    out = base.copy()
    mask = (base["cell"] == CELL).to_numpy()
    replacement = new[new["cell"] == CELL].set_index("replicate")
    order = base.loc[mask, "replicate"].to_numpy()
    for column in base.columns:
        if column in ("cell", "replicate"):
            continue
        out.loc[mask, column] = replacement.loc[order, column].to_numpy()
    return out


# ------------------------------------------------------------------------------ the clauses


def same_values(a: pd.Series, b: pd.Series) -> bool:
    """Equal in every entry; floats bit for bit, NaN equal to NaN."""
    if a.dtype != b.dtype:
        return False
    if a.dtype.kind == "f":
        x, y = a.to_numpy(), b.to_numpy()
        bits = x.view(np.int64) == y.view(np.int64)
        return bool(np.all(bits | (np.isnan(x) & np.isnan(y))))
    return bool(a.reset_index(drop=True).equals(b.reset_index(drop=True)))


def clause_1(base: Source, new: Source, _: Any) -> list[str]:
    return [f"{name} differs in bytes" for name in BYTE_FILES if base.read(name) != new.read(name)]


def clause_2(base: Source, new: Source, _: Any) -> list[str]:
    a, b = base.rows(), new.rows()
    if list(a.columns) != list(b.columns):
        return [f"columns differ: {list(a.columns)} against {list(b.columns)}"]
    if a.dtypes.to_dict() != b.dtypes.to_dict():
        return [f"column types differ: {a.dtypes.to_dict()} against {b.dtypes.to_dict()}"]
    if len(a) != len(b):
        return [f"row counts differ: {len(a)} against {len(b)}"]
    problems = [f"key column {key} differs" for key in KEYS if not same_values(a[key], b[key])]
    if problems:
        return problems
    outside = (a["cell"] != CELL).to_numpy()
    for column in a.columns:
        if not same_values(a.loc[outside, column], b.loc[outside, column]):
            moved = int(np.sum(a.loc[outside, column].to_numpy() != b.loc[outside, column].to_numpy()))
            problems.append(f"column {column} differs outside the step-bound cell ({moved} rows)")
    print(f"  clause 2: {int(outside.sum())} rows outside the cell compared, {int((~outside).sum())} in it")
    return problems


def clause_3(base: Source, new: Source, _: Any) -> list[str]:
    a, b = base.rows(), new.rows()
    if len(a) != len(b) or not same_values(a["cell"], b["cell"]):
        return ["the row sets differ (clause 2), so the cell cannot be paired"]
    inside = (a["cell"] == CELL).to_numpy()
    a, b = a.loc[inside].reset_index(drop=True), b.loc[inside].reset_index(drop=True)
    problems = []
    if len(a) != 16400:
        problems.append(f"the cell holds {len(a)} rows, not 16400")
    for column in EXACT_IN_CELL:
        if not same_values(a[column], b[column]):
            moved = int(np.sum(a[column].to_numpy() != b[column].to_numpy()))
            problems.append(f"{column} differs in the cell ({moved} rows)")
    for column, limit in LIMITS.items():
        x, y = a[column].to_numpy(), b[column].to_numpy()
        if not np.array_equal(np.isnan(x), np.isnan(y)):
            problems.append(f"{column} is NaN on different rows")
            continue
        delta = np.abs(np.where(np.isnan(x), 0.0, x - y))
        worst = float(delta.max()) if len(delta) else 0.0
        print(
            f"  clause 3: max |delta {column}| = {worst:.3e} (limit {limit:g}), "
            f"{int(np.sum(delta > 0))} rows moved"
        )
        if worst > limit:
            problems.append(f"max |delta {column}| = {worst:.3e} exceeds {limit:g}")
        if column == "estimate" and len(delta):
            share = float(np.mean(delta > 0))
            print(f"  clause 3: {share:.1%} of the cell's estimates moved (floor {MOVED_SHARE:.0%})")
            if share < MOVED_SHARE:
                problems.append(
                    f"only {share:.1%} of the cell's estimates moved; the exact step moves most "
                    "of them, so the bounded step did not take effect"
                )
    return problems


def clause_4(base: Source, new: Source, _: Any) -> list[str]:
    problems = []
    present = sorted(name for name in failure_files() if new.exists(name) or base.exists(name))
    if present:
        problems.append(f"property-failure files present: {present}")
    a, b = base.rows(), new.rows()
    if len(a) != len(b) or not same_values(a["cell"], b["cell"]):
        return [*problems, "the row sets differ (clause 2), so the summary cannot be recomputed"]
    regenerated = new.read(SUMMARY)
    if summary_bytes(swapped(a, b)) != regenerated:
        problems.append(
            "properties.csv is not the baseline rows with the new cell swapped in, re-summarised"
        )
    old_lines = base.read(SUMMARY).decode("utf-8").splitlines(keepends=True)
    new_lines = regenerated.decode("utf-8").splitlines(keepends=True)
    if len(old_lines) != len(new_lines) or old_lines[0] != new_lines[0]:
        return [*problems, "properties.csv changed its header or its row count"]

    def is_cell(line: str) -> bool:
        return line.split(",")[1] == CELL

    if sum(map(is_cell, old_lines)) != 1 or sum(map(is_cell, new_lines)) != 1:
        problems.append("properties.csv does not hold exactly one step-bound row")
    for number, (old, line) in enumerate(zip(old_lines, new_lines, strict=True)):
        if not is_cell(old) and old != line:
            problems.append(f"properties.csv line {number + 1} differs off the step-bound row")
    old_frame = pd.read_csv(io.BytesIO(base.read(SUMMARY)), dtype=str, keep_default_na=False)
    new_frame = pd.read_csv(io.BytesIO(regenerated), dtype=str, keep_default_na=False)
    x = old_frame[old_frame["cell"] == CELL].iloc[0]
    y = new_frame[new_frame["cell"] == CELL].iloc[0]
    for column in VERDICT_COLUMNS:
        if column in x.index and x[column] != y[column]:
            problems.append(f"step-bound {column}: {x[column]} -> {y[column]}")
    moved = [column for column in x.index if x[column] != y[column]]
    print(f"  clause 4: step-bound row columns that moved: {moved or 'none'}")
    for column in moved:
        print(f"    {column}: {x[column]} -> {y[column]}")
    return problems


def _declared_name(commit: str) -> str:
    """``STUDY.name`` of the declared record at ``commit``, read from git, not imported."""
    source = subprocess.run(
        ["git", "show", f"{commit}:tests/studies/canonical_option_stopping_point.py"],
        capture_output=True, text=True, check=True,
    ).stdout
    found = re.search(r'STUDY = StudyRecord\(\s*name="([^"]+)"', source)
    if found is None:
        raise ValueError("no StudyRecord name in the declared study module")
    return found.group(1)


def clause_5(base: Source, new: Source, commit: str) -> list[str]:
    old = json.loads(base.read(MANIFEST))
    manifest = json.loads(new.read(MANIFEST))
    subject = manifest.get("generated_with", {}).get("subject", {})
    reference = old["generated_with"]["subject"]
    problems = []
    if subject.get("cleverly_commit") != commit:
        problems.append(f"subject commit {subject.get('cleverly_commit')} is not {commit}")
    if subject.get("cleverly_worktree_clean") is not True:
        problems.append("the run's worktree was not clean")
    for key in STACK:
        if subject.get(key) != reference.get(key):
            problems.append(f"stack {key}: {reference.get(key)} -> {subject.get(key)}")
    for key in ("schema_version", "slug", "configuration"):
        if manifest.get(key) != old.get(key):
            problems.append(f"manifest {key} differs from the baseline")
    # The study's display name is read from the declared record at the run commit: main
    # capitalised it after the baseline run (51c8758a "stopping rules ..." -> 0ffb28e5
    # "Stopping rules ..."), a metadata change that moves no result.
    declared = _declared_name(commit)
    if manifest.get("study") != declared:
        problems.append(f"manifest study {manifest.get('study')!r} is not the declared {declared!r}")
    for name in ARTIFACTS:
        digest = hashlib.sha256(new.read(name)).hexdigest()
        if manifest.get("sha256", {}).get(name) != digest:
            problems.append(f"manifest sha256 of {name} is not the file's hash")
    return problems


CLAUSES: dict[int, Callable[[Source, Source, Any], list[str]]] = {
    1: clause_1,
    2: clause_2,
    3: clause_3,
    4: clause_4,
    5: clause_5,
}


def check(base: Source, new: Source, commit: str) -> dict[int, list[str]]:
    """Every clause's failures, printed as it goes."""
    results = {}
    for number, clause in CLAUSES.items():
        try:
            problems = clause(base, new, commit)
        except Exception as error:  # a malformed artifact fails its clause
            problems = [f"error: {type(error).__name__}: {error}"]
        results[number] = problems
        print(f"clause {number}: {'PASS' if not problems else 'FAIL'}")
        for problem in problems:
            print(f"  - {problem}")
    return results


# ------------------------------------------------------------------------------ the controls


def copy_committed(base: Source, out: Path) -> Path:
    out.mkdir(parents=True)
    for name in base.names():
        if name in (*ARTIFACTS, MANIFEST):
            (out / name).write_bytes(base.read(name))
    return out


def restamp(directory: Path, commit: str | None = None) -> None:
    """Rewrite the manifest's hashes (and subject commit) to the files now in ``directory``."""
    manifest = json.loads((directory / MANIFEST).read_text())
    for name in ARTIFACTS:
        manifest["sha256"][name] = hashlib.sha256((directory / name).read_bytes()).hexdigest()
    if commit is not None:
        manifest["generated_with"]["subject"]["cleverly_commit"] = commit
        manifest["study"] = _declared_name(commit)
    (directory / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n")


def write_rows_to(rows: pd.DataFrame, directory: Path) -> None:
    from tests.studies.evidence.manifest import write_rows

    write_rows(rows, directory / ROWS)


def mutate_rows(directory: Path, edit: Callable[[pd.DataFrame], None]) -> None:
    from tests.studies.evidence.manifest import read_rows

    rows = read_rows(directory / ROWS)
    edit(rows)
    write_rows_to(rows, directory)


def flip_bit_outside(rows: pd.DataFrame) -> None:
    index = int(np.flatnonzero((rows["cell"] != CELL).to_numpy())[0])
    value = np.array([rows.at[index, "estimate"]], dtype=np.float64)
    value.view(np.int64)[0] ^= 1
    rows.at[index, "estimate"] = float(value[0])


def flip_covered(rows: pd.DataFrame) -> None:
    index = int(np.flatnonzero((rows["cell"] == CELL).to_numpy())[0])
    rows.at[index, "covered"] = 1 - int(rows.at[index, "covered"])


def nudge_estimate(rows: pd.DataFrame) -> None:
    index = int(np.flatnonzero((rows["cell"] == CELL).to_numpy())[1])
    rows.at[index, "estimate"] = float(rows.at[index, "estimate"]) + 2e-6


def flip_verdict(directory: Path) -> None:
    text = (directory / SUMMARY).read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    for number, line in enumerate(lines[1:], start=1):
        if line.split(",")[1] != CELL and ",True," in line:
            lines[number] = line.replace(",True,", ",False,", 1)
            break
    (directory / SUMMARY).write_bytes("".join(lines).encode("utf-8"))


def change_summary_byte(directory: Path) -> None:
    data = bytearray((directory / "summary.csv").read_bytes())
    position = data.rindex(b"0")
    data[position] = ord("1")
    (directory / "summary.csv").write_bytes(bytes(data))


def refit_swap(base: Source, directory: Path, count: int, jobs: int) -> pd.DataFrame:
    """Replace the cell's first ``count`` replicates with refits at the current code."""
    from joblib import Parallel, delayed

    from tests.studies import option_stopping_point_properties as module

    keys = [(("binary", r, module.CALIBRATION_N, module.REPLICATES),) for r in range(count)]
    fitted = Parallel(n_jobs=jobs)(delayed(module.fit_keys)([key]) for key in keys)
    fresh = pd.DataFrame([row for batch in fitted for rows in batch for row in rows])
    fresh = fresh[fresh["cell"] == CELL]
    rows = base.rows()
    mask = ((rows["cell"] == CELL) & (rows["replicate"] < count)).to_numpy()
    lookup = fresh.set_index("replicate")
    for column in rows.columns:
        if column in ("cell", "replicate"):
            continue
        rows.loc[mask, column] = lookup.loc[rows.loc[mask, "replicate"], column].to_numpy()
    write_rows_to(rows, directory)
    return rows


def change_subject(key: str, value: Any) -> Callable[[Path], None]:
    def edit(directory: Path) -> None:
        manifest = json.loads((directory / MANIFEST).read_text())
        manifest["generated_with"]["subject"][key] = value
        (directory / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n")

    return edit


def controls(arguments: argparse.Namespace) -> int:
    repo = Path(arguments.repo)
    base = Source(arguments.baseline, repo)
    commit = json.loads(base.read(MANIFEST))["generated_with"]["subject"]["cleverly_commit"]
    head = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    out = Path(arguments.out)
    if out.exists():
        raise SystemExit(f"--out {out} exists; give a new directory")
    verdicts: list[tuple[str, bool]] = []

    def run(label: str, directory: Path, expected: set[int], run_commit: str) -> None:
        print(f"\n=== control: {label} (expect failed clauses {sorted(expected) or 'none'})")
        results = check(base, Source(str(directory), repo), run_commit)
        failed = {number for number, problems in results.items() if problems}
        good = failed == expected
        print(f"=== control {label}: failed clauses {sorted(failed) or 'none'} -> {'OK' if good else 'WRONG'}")
        verdicts.append((label, good))

    swap = copy_committed(base, out / f"swap-{arguments.swap}")
    rows = refit_swap(base, swap, arguments.swap, arguments.jobs)
    (swap / SUMMARY).write_bytes(summary_bytes(rows))
    restamp(swap, head)
    run(f"first {arguments.swap} cell replicates refitted at {head[:12]}", swap, set(), head)

    run("committed against itself", copy_committed(base, out / "self"), {3}, commit)
    directory = copy_committed(base, out / "restamped-baseline")
    restamp(directory, head)
    run("committed artifacts restamped with the head commit", directory, {3}, head)

    mutations: list[tuple[str, str, Callable[[Path], None], set[int]]] = [
        ("clause1-summary-byte", "one byte of summary.csv", change_summary_byte, {1}),
        (
            "clause2-bit-outside",
            "one bit of an estimate outside the cell",
            lambda d: mutate_rows(d, flip_bit_outside),
            {2},
        ),
        (
            "clause3-covered",
            "one covered flag in the cell",
            lambda d: mutate_rows(d, flip_covered),
            {3, 4},
        ),
        (
            "clause3-estimate",
            "2e-6 added to one cell estimate",
            lambda d: mutate_rows(d, nudge_estimate),
            {3, 4},
        ),
        ("clause4-verdict", "one verdict of properties.csv", flip_verdict, {4}),
    ]
    for name, label, edit, expected in mutations:
        directory = out / name
        shutil.copytree(swap, directory)
        edit(directory)
        restamp(directory)
        run(label, directory, expected, head)
    subject_edits: list[tuple[str, str, Callable[[Path], None]]] = [
        ("clause5-numpy", "numpy version in the manifest", change_subject("numpy", "0.0.0")),
        (
            "clause5-dirty",
            "cleverly_worktree_clean false in the manifest",
            change_subject("cleverly_worktree_clean", False),
        ),
        ("clause5-commit", "the subject names another commit", change_subject("cleverly_commit", commit)),
    ]
    def change_study(directory: Path) -> None:
        manifest = json.loads((directory / MANIFEST).read_text())
        manifest["study"] = manifest["study"] + " (renamed)"
        (directory / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n")

    subject_edits.append(("clause5-study", "a study name the record does not declare", change_study))
    for name, label, edit in subject_edits:
        directory = out / name
        shutil.copytree(swap, directory)
        edit(directory)
        run(label, directory, {5}, head)

    print("\n=== controls")
    for label, good in verdicts:
        print(f"  {'OK   ' if good else 'WRONG'} {label}")
    return 0 if all(good for _, good in verdicts) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    one = sub.add_parser("check", help="check a regenerated study directory")
    one.add_argument("--baseline", required=True, help="baseline commit, or a directory")
    one.add_argument("--study-dir", required=True, help="the regenerated study directory")
    one.add_argument("--commit", required=True, help="the commit the run must name")
    one.add_argument("--repo", default=".", help="the cleverly-tmle checkout")
    two = sub.add_parser("controls", help="run the checker's own controls")
    two.add_argument("--baseline", default="7833316a48167b5330bf8fa3718682f8b204a0a6")
    two.add_argument("--out", required=True, help="a new directory for the copies")
    two.add_argument("--swap", type=int, default=16400)
    two.add_argument("--jobs", type=int, default=4)
    two.add_argument("--repo", default=".")
    arguments = parser.parse_args(argv)
    if arguments.mode == "controls":
        return controls(arguments)
    results = check(
        Source(arguments.baseline, Path(arguments.repo)),
        Source(arguments.study_dir, Path(arguments.repo)),
        arguments.commit,
    )
    failed = sorted(number for number, problems in results.items() if problems)
    print(f"\nRESULT: {'PASS' if not failed else 'FAIL (clauses ' + ', '.join(map(str, failed)) + ')'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
