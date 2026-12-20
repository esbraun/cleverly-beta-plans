"""Selector for the consolidated study re-run: which registered studies replay unchanged?

Eric 2026-12-20 21:56Z ("Replay check only") and 22:17Z ("After every study-moving fix lands"):
a study leaves the re-run only if its committed records replay unchanged at the consolidated
commit C. Plan: ``plan.md`` (this folder), section 3. Anything not literally ``equal`` re-runs.

Run from a cleverly-tmle checkout at the commit under test, its environment from ``uv.lock``
(``uv sync --frozen --extra dev``):

    PYTHONPATH=src:. python screen_replay.py run --out OUT --replicates 2 --shard 1/4 [--trace]
    python screen_replay.py committed OUT            # classify every non-MUST study
    python screen_replay.py compare OUT_A OUT_B      # A/A control: two runs at one commit, exact
    python screen_replay.py hunks OUT --base D       # changed code a study entered but did not run
    python screen_replay.py controls OUT             # deliberate mutations that must read "moved"

``run`` refits replicates 0..K-1 of every primary scenario (the runner's ``draw_and_fit``) and of
every property cell (``generate_property_rows`` or ``generate_property_artifacts``, with
``replication.fit_properties`` limited to replicates below K in every module that imported it).
It keeps the runner's full rows, the per-replicate extra artifacts the runner's
``extra_artifacts`` builds from them, the property extras and the property failure records. Each
study runs in its own process group under a wall limit. With ``--trace`` the child records every
executed line of ``src/cleverly`` and ``tests/studies`` with ``sys.monitoring`` and runs with one
job, so ``hunks`` can see the whole fit.
"""

from __future__ import annotations

import argparse
import ast
import importlib
import json
import os
import re
import signal
import subprocess
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

#: Studies that re-run whatever the replay shows (plan.md section 2).
MUST = frozenset(
    {
        # CLAIMS["X151-F5"] red keys, which X151's 0.2.12 selection is chosen to move
        "few-cluster-point-estimands", "few-cluster-arm-means", "few-cluster-floor-stacked",
        "few-cluster-floor-tmle", "few-cluster-fold-variance", "canonical-stratified-drtmle",
        "case-control-known-prevalence", "case-control-known-prevalence-small",
        "clustered-unequal-cvtmle", "ctmle-oat-per-arm-parametric", "learner-assessment-point",
        "learner-assessment-reassignment", "stacked-mar-arm-indexed-cvtmle",
        "adaptive-iptw-pairing",
        # rows of tests/canonical/reruns-pending.md on main
        "two-phase-tmle", "clustered-few-cluster-tmle", "few-cluster-adaptive-learners",
        # X151 inventory runs these unconditionally (inventory.md B1, M6): a K=2 replay of the
        # OVB studies was equal while their limits read the leverage df
        "omitted-variable-bound-se", "omitted-variable-bound-plugin-se", "riesz-weak-overlap",
    }
)

DROP = ("requested_replicates",)
RTOL = 1e-9
ATOL_SCALE = 1e-12  # times the column's median magnitude, for entries near zero
KEYS = ("scenario", "property", "cell", "estimand", "replicate", "implementation")


# ------------------------------------------------------------------------------ helpers


def _canon(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.drop(columns=[c for c in DROP if c in frame.columns]).copy()
    for c in frame.columns:
        if not (pd.api.types.is_numeric_dtype(frame[c]) or pd.api.types.is_bool_dtype(frame[c])):
            frame[c] = frame[c].astype(object).where(frame[c].notna(), None).astype(str)
    order = [c for c in KEYS if c in frame.columns] or list(frame.columns)
    rest = [c for c in frame.columns if c not in order]
    return frame.loc[:, order + rest].sort_values(order + rest, kind="mergesort").reset_index(drop=True)


def _equal_column(a: pd.Series, b: pd.Series) -> bool:
    """Per entry: exact for integers, booleans and text; floats within RTOL of the larger entry."""
    if pd.api.types.is_bool_dtype(a) or pd.api.types.is_integer_dtype(a) or pd.api.types.is_integer_dtype(b):
        return bool((a.astype("Int64").fillna(-(2**62)) == b.astype("Int64").fillna(-(2**62))).all()) \
            if pd.api.types.is_numeric_dtype(b) else False
    if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
        x, y = a.to_numpy(dtype=float), b.to_numpy(dtype=float)
        both_nan = np.isnan(x) & np.isnan(y)
        same = x == y  # equal infinities
        mag = np.abs(np.concatenate([x, y]))
        mag = mag[np.isfinite(mag)]
        atol = ATOL_SCALE * (float(np.median(mag)) if mag.size else 0.0)
        with np.errstate(invalid="ignore"):
            close = np.abs(x - y) <= RTOL * np.maximum(np.abs(x), np.abs(y)) + atol
        return bool((both_nan | same | close).all())
    return bool((a.astype(str).to_numpy() == b.astype(str).to_numpy()).all())


def _compare(new: pd.DataFrame, old: pd.DataFrame) -> str:
    """'equal', or the reason the two frames differ. ``new`` may carry extra runner columns."""
    missing = sorted(set(old.columns) - set(new.columns) - set(DROP))
    if missing:
        return f"committed columns missing from the replay: {missing}"
    shared = [c for c in old.columns if c not in DROP]
    a, b = _canon(new[shared]), _canon(old[shared])
    keys = [c for c in KEYS if c in a.columns]
    if keys and not a[keys].astype(str).equals(b[keys].astype(str)):
        return f"keys differ ({len(a)} replayed rows, {len(b)} committed)"
    if len(a) != len(b):
        return f"row counts differ: {len(a)} vs {len(b)}"
    bad = [c for c in shared if not _equal_column(a[c], b[c])]
    return "equal" if not bad else f"differs in {bad}"


def _below(frame: pd.DataFrame, k: int) -> pd.DataFrame | None:
    """Rows of replicates below k, or None when the frame has no replicate column (aggregate)."""
    if "replicate" not in frame.columns:
        return None
    return frame.loc[pd.to_numeric(frame["replicate"], errors="coerce") < k]


def _read(path: Path) -> pd.DataFrame | None:
    from tests.studies.evidence.manifest import read_rows, row_file_exists

    if path.suffix == ".parquet":
        return read_rows(path) if row_file_exists(path) else None
    if not path.exists():
        return None
    return pd.read_csv(path)


def _save(frame: pd.DataFrame, path: Path) -> None:
    frame = frame.copy()
    for c in frame.columns:
        if frame[c].dtype == object:
            frame[c] = frame[c].map(lambda v: v if v is None or isinstance(v, str | int | float | bool) else repr(v))
    frame.to_parquet(path, index=False)


# ------------------------------------------------------------------------------ one study


def _registered() -> dict:
    from tests.studies.evidence.registry import registered

    return {r.slug: r for r in registered()}


def _primary(record, k: int, jobs: int, here: Path) -> str:
    module = importlib.import_module(record.runner_module)
    result = module.draw_and_fit(replicates=k, n=record.n, n_jobs=jobs)
    rows = result.rows
    _save(rows, here / "primary.parquet")
    if hasattr(module, "extra_artifacts"):
        # in a full run the hooks see subject and reference rows together, so boolean
        # diagnostics are object columns there; give them the same dtype here
        hook_rows = rows.astype({c: object for c in rows.columns if pd.api.types.is_bool_dtype(rows[c])})
        for name, frame in module.extra_artifacts(hook_rows).items():
            _save(frame, here / f"extra-primary--{name}.parquet")
    return "ok"


def _property(record, k: int, jobs: int, here: Path) -> str:
    from tests.studies.evidence import property_failures, replication

    if not record.properties_module:
        return "no property stream"
    if record.record_kind != "replicates":
        return f"not replayable (record kind {record.record_kind})"
    module = importlib.import_module(record.properties_module)
    original = replication.fit_properties
    calls = {"n": 0}

    def limited(payloads, *args, replicate_of, **kwargs):  # type: ignore[no-untyped-def]
        calls["n"] += 1
        kept = [p for p in payloads if replicate_of(p) < k]
        return original(kept, *args, replicate_of=replicate_of, **kwargs)

    patched = [m for m in list(sys.modules.values()) if m is not None and getattr(m, "fit_properties", None) is original]
    for m in patched:
        m.fit_properties = limited
    extras: dict = {}
    try:
        with replication.recording(record.implementation, witness=getattr(module, "PROPERTY_WITNESS", None)) as recorded:
            if record.property_artifacts:
                rows, extras = module.generate_property_artifacts(n_jobs=jobs)
            else:
                rows = module.generate_property_rows(n_jobs=jobs)
    finally:
        for m in patched:
            m.fit_properties = original
    if calls["n"] == 0:
        return "not replayable (no fit_properties call)"
    _save(rows, here / "property.parquet")
    for name, frame in extras.items():
        _save(frame, here / f"extra-property--{name}.parquet")
    failures = property_failures.frame(recorded)
    if failures is not None and len(failures):
        _save(failures, here / "property-failures.parquet")
    return "ok"


def _trace_start(root: Path) -> set:
    executed: set = set()
    prefixes = (str(root / "src" / "cleverly"), str(root / "tests" / "studies"))
    mon = sys.monitoring
    tool = mon.COVERAGE_ID

    def line(code, number):  # type: ignore[no-untyped-def]
        if code.co_filename.startswith(prefixes):
            executed.add((code.co_filename, number))
        return mon.DISABLE

    mon.use_tool_id(tool, "screen")
    mon.register_callback(tool, mon.events.LINE, line)
    mon.set_events(tool, mon.events.LINE)
    return executed


def _one(out: Path, slug: str, k: int, jobs: int, trace: bool) -> None:
    warnings.simplefilter("ignore")
    root = Path.cwd()
    executed = _trace_start(root) if trace else None
    record = _registered()[slug]
    here = out / slug
    here.mkdir(exist_ok=True)
    status: dict = {"slug": slug}
    started = time.time()
    for stream, fn in (("primary", _primary), ("property", _property)):
        t = time.time()
        try:
            status[stream] = fn(record, k, jobs, here)
        except Exception as error:  # recorded; the study then re-runs
            status[stream] = f"raised {type(error).__name__}: {error}"[:400]
            (here / f"{stream}.traceback.txt").write_text(traceback.format_exc())
        status[f"{stream}_seconds"] = round(time.time() - t, 1)
    status["seconds"] = round(time.time() - started, 1)
    if executed is not None:
        lines: dict[str, list[int]] = {}
        for name, number in executed:
            lines.setdefault(str(Path(name).resolve().relative_to(root.resolve())), []).append(number)
        (here / "trace.json").write_text(json.dumps({f: sorted(v) for f, v in sorted(lines.items())}))
    (here / "status.json").write_text(json.dumps(status, indent=1) + "\n")


def run(out: Path, slugs: list[str], k: int, jobs: int, limit: float, trace: bool) -> None:
    from tests.canonical.replay_committed import source_meta

    out.mkdir(parents=True, exist_ok=True)
    meta = {**source_meta(), "replicates": k, "jobs": jobs, "trace": trace}
    path = out / "meta.json"
    if path.exists():
        old = json.loads(path.read_text())
        fields = ("head", "diff_sha256", "untracked_src_sha256", "replicates", "trace", "python")
        if any(old.get(f) != meta.get(f) for f in fields):
            sys.exit(f"{path} names another source or setting; use a fresh --out")
    else:
        path.write_text(json.dumps(meta, indent=1) + "\n")
    for slug in slugs:
        here = out / slug
        if (here / "status.json").exists():
            continue
        here.mkdir(exist_ok=True)
        child = subprocess.Popen(
            [sys.executable, __file__, "one", str(out), slug, str(k), str(jobs), "1" if trace else "0"],
            start_new_session=True,
        )
        try:
            child.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGKILL)
            child.wait()
        if not (here / "status.json").exists():
            (here / "status.json").write_text(json.dumps(
                {"slug": slug, "primary": "timeout or crash", "property": "timeout or crash", "limit_seconds": limit}, indent=1) + "\n")
        print((here / "status.json").read_text().replace("\n", " "), flush=True)


# ------------------------------------------------------------------------------ classify


def _study_verdict(record, here: Path, k: int) -> dict:
    status = json.loads((here / "status.json").read_text())
    verdict: dict = {}
    # primary rows and the per-replicate extras built from them
    if status.get("primary") != "ok":
        verdict["primary"] = status.get("primary")
    else:
        new = _read(here / "primary.parquet")
        new = new.loc[new["implementation"] == record.implementation]
        old = _read(record.artifacts / "replicates.parquet")
        old = old.loc[(old["implementation"] == record.implementation) & (old["replicate"] < k)]
        verdict["primary"] = _compare(new, old)
        for path in sorted(here.glob("extra-primary--*.parquet")):
            name = path.name.removeprefix("extra-primary--").removesuffix(".parquet")
            verdict[f"extra {name}"] = _extra(path, record.artifacts / name, k, record.implementation)
    # property rows, extras and failure records
    if status.get("property") == "no property stream":
        verdict["property"] = "equal"  # nothing committed to move
    elif status.get("property") != "ok":
        verdict["property"] = status.get("property")
    else:
        new = _read(here / "property.parquet")
        old = _below(_read(record.artifacts / "property-replicates.parquet"), k)
        verdict["property"] = _compare(new, old)
        for path in sorted(here.glob("extra-property--*.parquet")):
            name = path.name.removeprefix("extra-property--").removesuffix(".parquet")
            verdict[f"extra {name}"] = _extra(path, record.artifacts / name, k, record.implementation)
        committed_failures = _read(record.artifacts / "property-failures.csv")
        committed_failures = None if committed_failures is None else _below(committed_failures, k)
        replayed = _read(here / "property-failures.parquet") if (here / "property-failures.parquet").exists() else None
        if (committed_failures is None or committed_failures.empty) and replayed is None:
            verdict["property failures"] = "equal"
        elif committed_failures is None or replayed is None:
            verdict["property failures"] = "one side has lost replicates"
        else:
            verdict["property failures"] = _compare(replayed, committed_failures)
    return verdict


def _extra(path: Path, committed: Path, k: int, implementation: str) -> str:
    new = _read(path)
    old = _read(committed)
    if old is None:
        return f"no committed {committed.name}"
    if "implementation" in old.columns:  # reference rows are not replayed
        old = old.loc[old["implementation"] == implementation]
        new = new.loc[new["implementation"] == implementation] if "implementation" in new.columns else new
    new_k, old_k = _below(new, k), _below(old, k)
    if new_k is None or old_k is None:
        return "aggregate over replicates: not comparable at K"
    return _compare(new_k, old_k)


def committed(out: Path) -> dict:
    k = json.loads((out / "meta.json").read_text())["replicates"]
    report = {}
    for slug, record in _registered().items():
        if slug in MUST:
            continue
        here = out / slug
        if not (here / "status.json").exists():
            report[slug] = {"class": "rerun", "why": "absent from the replay"}
            continue
        verdict = _study_verdict(record, here, k)
        unchanged = verdict and all(v == "equal" for v in verdict.values())
        report[slug] = {"class": "unchanged" if unchanged else "rerun", "verdict": verdict}
        print(slug, report[slug]["class"], {a: b for a, b in verdict.items() if b != "equal"}, flush=True)
    (out / "classified.json").write_text(json.dumps(report, indent=1) + "\n")
    counts = {c: sum(1 for v in report.values() if v["class"] == c) for c in ("unchanged", "rerun")}
    print(counts)
    return report


def compare(a: Path, b: Path) -> None:
    report = {}
    for here in sorted(p for p in b.iterdir() if (p / "status.json").exists()):
        there = a / here.name
        verdict = {}
        for path in sorted(here.glob("*.parquet")):
            other = there / path.name
            verdict[path.name] = _compare(_read(path), _read(other)) if other.exists() else "missing on side A"
        verdict["equal"] = all(v == "equal" for v in verdict.values()) and len(verdict) > 0
        report[here.name] = verdict
    (b / "compare.json").write_text(json.dumps(report, indent=1) + "\n")
    print({s: v["equal"] for s, v in report.items()})


# ------------------------------------------------------------------------------ hunks


def _changed_lines(base: str) -> dict[str, set[int]]:
    """New-side changed lines of src/ and tests/studies between base and HEAD (pure deletions
    mark the line after them)."""
    diff = subprocess.run(["git", "diff", "-U0", f"{base}..HEAD", "--", "src/cleverly", "tests/studies"],
                          capture_output=True, text=True, check=True).stdout
    changed: dict[str, set[int]] = {}
    current = None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            current = None if line.endswith("/dev/null") else line[6:]
        elif line.startswith("@@") and current:
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
            start, count = int(m.group(1)), int(m.group(2) or 1)
            changed.setdefault(current, set()).update(range(start, start + max(count, 1)))
    return changed


def _functions(path: str) -> list[tuple[int, int, str]]:
    tree = ast.parse(Path(path).read_text())
    spans = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            body = node.body[0].lineno if node.body else node.lineno
            spans.append((body, node.end_lineno or node.lineno, node.name))
    return spans


def _executable(path: str) -> set[int]:
    """Lines that carry bytecode: docstrings, comments and blank lines never run."""
    lines: set[int] = set()
    stack = [compile(Path(path).read_text(), path, "exec")]
    while stack:
        code = stack.pop()
        lines.update(line for _, _, line in code.co_lines() if line is not None)
        stack.extend(c for c in code.co_consts if hasattr(c, "co_lines"))
    return lines


def _innermost(spans, line: int):
    inside = [s for s in spans if s[0] <= line <= s[1]]
    return min(inside, key=lambda s: s[1] - s[0]) if inside else None


def _module_names(path: str, lines: set[int]) -> set[str]:
    """Names assigned at module level on changed lines (constants a rare branch may read)."""
    names = set()
    for node in ast.parse(Path(path).read_text()).body:
        if isinstance(node, ast.Assign | ast.AnnAssign) and set(range(node.lineno, (node.end_lineno or node.lineno) + 1)) & lines:
            for target in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                if isinstance(target, ast.Name):
                    names.add(target.id)
    return names


def hunks(out: Path, base: str) -> dict:
    """For each traced study: changed lines whose function it entered but which it never ran.

    A function is entered when any line of its body ran. A changed module-level constant counts
    through every line in src/ or tests/studies that reads its name.
    """
    changed = _changed_lines(base)
    spans = {f: _functions(f) for f in changed if f.endswith(".py") and Path(f).exists()}
    watched: dict[str, set[int]] = {f: set(v) for f, v in changed.items() if f in spans}
    for f, lines in list(watched.items()):
        for name in _module_names(f, lines):
            hits = subprocess.run(["git", "grep", "-n", "-w", name, "--", "src/cleverly", "tests/studies"],
                                  capture_output=True, text=True, check=False).stdout
            for hit in hits.splitlines():
                g, number, _ = hit.split(":", 2)
                if g.endswith(".py"):
                    spans.setdefault(g, _functions(g))
                    watched.setdefault(g, set()).add(int(number))
    for f in watched:
        watched[f] &= _executable(f)
    report = {}
    for here in sorted(p for p in out.iterdir() if (p / "trace.json").exists()):
        ran = {f: set(v) for f, v in json.loads((here / "trace.json").read_text()).items()}
        untaken = []
        for f, lines in watched.items():
            for line in sorted(lines):
                span = _innermost(spans[f], line)
                if span is None or line in ran.get(f, set()):
                    continue
                entered = any(span[0] <= x <= span[1] for x in ran.get(f, ()))
                if entered:
                    untaken.append(f"{f}:{line} ({span[2]})")
        report[here.name] = untaken
        print(here.name, len(untaken), untaken[:5], flush=True)
    (out / f"hunks-{base[:10]}.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


# ------------------------------------------------------------------------------ controls


def controls(out: Path) -> dict:
    """Mutate copies of replayed outputs; each mutated study must classify as moved.

    Needs, in OUT, a replayed study with a wide-range float column (mtp-density-tails, else the
    first study whose std_error spans 1e3), one with a recorded text status column, and one with
    a primary extra artifact (asymmetric-wald).
    """
    import shutil

    k = json.loads((out / "meta.json").read_text())["replicates"]
    records = _registered()
    results = {}

    def check(name: str, slug: str, mutate) -> None:  # type: ignore[no-untyped-def]
        work = out / "_controls" / name / slug
        if work.exists():
            shutil.rmtree(work)
        shutil.copytree(out / slug, work)
        mutate(work)
        verdict = _study_verdict(records[slug], work, k)
        moved = not all(v == "equal" for v in verdict.values())
        results[name] = {"slug": slug, "moved": moved, "verdict": verdict}

    def first(pred):  # type: ignore[no-untyped-def]
        for here in sorted(p for p in out.iterdir() if (p / "primary.parquet").exists()):
            if pred(here):
                return here.name
        return None

    def wide(here: Path) -> bool:
        se = _read(here / "primary.parquet")["std_error"].abs()
        se = se[se > 0]
        return bool(len(se) and se.max() / se.min() > 1e3)

    slug = "mtp-density-tails" if (out / "mtp-density-tails" / "primary.parquet").exists() else first(wide)
    if slug:
        def small_se(work: Path) -> None:
            frame = _read(work / "primary.parquet")
            i = frame["std_error"].abs().replace(0, np.inf).idxmin()
            frame.loc[i, "std_error"] *= 1.004
            _save(frame, work / "primary.parquet")
        check("small entry SE x1.004", slug, small_se)

    def has_status(here: Path) -> bool:
        frame = _read(here / "primary.parquet")
        return any(c for c in frame.columns if re.search(r"status|warning|label|exit_reason|inference", c) and frame[c].dtype == object)
    slug = first(has_status)
    if slug:
        def flip_status(work: Path) -> None:
            frame = _read(work / "primary.parquet")
            c = next(c for c in frame.columns if re.search(r"status|warning|label|exit_reason|inference", c) and frame[c].dtype == object)
            frame.loc[frame.index[0], c] = "sparse_arm_plugin" if frame.loc[frame.index[0], c] != "sparse_arm_plugin" else "influence_curve"
            _save(frame, work / "primary.parquet")
        check("status text flipped", slug, flip_status)

    if (out / "asymmetric-wald" / "primary.parquet").exists():
        def extra_source(work: Path) -> None:
            module = importlib.import_module(records["asymmetric-wald"].runner_module)
            frame = _read(work / "primary.parquet")
            column = module.PRIMARY_EXTRA_COLUMNS[0]
            frame.loc[frame.index[0], column] = frame.loc[frame.index[0], column] * 1.004 + 1e-3
            for name, built in module.extra_artifacts(frame).items():
                _save(built, work / f"extra-primary--{name}.parquet")
        check("runner-only column feeding an extra", "asymmetric-wald", extra_source)

    # the hunk rule on a synthetic function: entered, changed branch not taken -> flagged
    spans = [(2, 6, "f")]
    ran = {2, 3, 6}
    flagged = [x for x in (4, 5) if _innermost(spans, x) and x not in ran and any(2 <= y <= 6 for y in ran)]
    results["untaken changed branch"] = {"moved": flagged == [4, 5]}

    (out / "controls.json").write_text(json.dumps(results, indent=1, default=str) + "\n")
    print({n: r["moved"] for n, r in results.items()})
    return results


# ------------------------------------------------------------------------------ main


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--replicates", type=int, default=2)
    r.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    r.add_argument("--studies", nargs="+")
    r.add_argument("--shard", default="1/1", help="one-based i/n")
    r.add_argument("--limit", type=float, default=1800.0, help="wall seconds per study")
    r.add_argument("--trace", action="store_true")
    o = sub.add_parser("one")
    for name, kind in (("out", Path), ("slug", str), ("k", int), ("jobs", int), ("trace", int)):
        o.add_argument(name, type=kind)
    c = sub.add_parser("committed")
    c.add_argument("out", type=Path)
    p = sub.add_parser("compare")
    p.add_argument("a", type=Path)
    p.add_argument("b", type=Path)
    h = sub.add_parser("hunks")
    h.add_argument("out", type=Path)
    h.add_argument("--base", required=True)
    t = sub.add_parser("controls")
    t.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.command == "run":
        slugs = args.studies or [s for s in _registered() if s not in MUST]
        i, n = map(int, args.shard.split("/"))
        if not 1 <= i <= n:
            sys.exit("--shard is one-based: 1/4 .. 4/4")
        jobs = 1 if args.trace else args.jobs
        run(args.out, slugs[i - 1 :: n], args.replicates, jobs, args.limit, args.trace)
    elif args.command == "one":
        _one(args.out, args.slug, args.k, args.jobs, bool(args.trace))
    elif args.command == "committed":
        committed(args.out)
    elif args.command == "compare":
        compare(args.a, args.b)
    elif args.command == "hunks":
        hunks(args.out, args.base)
    else:
        controls(args.out)


if __name__ == "__main__":
    main()
