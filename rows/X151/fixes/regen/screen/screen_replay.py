"""X151 regen screen: which registered studies does X151's 0.2.12 change leave byte-identical?

Eric 2026-12-20 21:56Z chose "Replay check only": drop from the post-0.2.12 regeneration only the
studies whose records replay unchanged at X151's final library commit. Design: ``design.md``.

Run from a cleverly-tmle checkout at the commit under test, with its package installed:

    PYTHONPATH=src:. python <plans>/rows/X151/fixes/regen/screen/screen_replay.py run \
        --out OUT --replicates 2 --jobs 4 [--studies SLUG ...] [--skip-must] [--shard i/k]
    python screen_replay.py committed OUT [--rtol 1e-9]     # each study's rows against its committed rows
    python screen_replay.py compare OUT_A OUT_B             # two sides, same machine, exact

``run`` refits replicates ``0..K-1`` of every scenario (primary stream, the study runner's
``draw_and_fit``) and of every property cell (the property module's ``generate_property_rows``,
with ``replication.fit_properties`` limited to replicates below K), and writes
``OUT/<slug>/{primary,property}.parquet`` plus ``OUT/<slug>/status.json`` (the resume mark; a
study with a status file is skipped). Every column of both streams is kept: CI bounds,
``covered``, ``rejected`` and any status column move with the df or a label even where the SE does
not. ``requested_replicates`` is dropped (it records the run length, K here).

A property module that does not go through ``fit_properties``, or that declares
``property_artifacts`` (rows come from ``generate_property_artifacts``), is replayed on its
primary stream only and marked ``property: "not replayable"``; ``design.md`` sends such a study to
the regeneration unless its code audit clears it.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
import time
import traceback
import warnings
from pathlib import Path

import pandas as pd

from tests.canonical.replay_committed import equal_entries, source_meta
from tests.studies.evidence import failures, replication
from tests.studies.evidence.manifest import read_rows
from tests.studies.evidence.registry import StudyRecord, registered

#: Studies that regenerate whatever the screen shows (design.md section 2): they hold X151-F5 red
#: keys the 0.2.12 selection is chosen to move, or a row of tests/canonical/reruns-pending.md.
MUST = frozenset(
    {
        "few-cluster-point-estimands", "few-cluster-arm-means", "few-cluster-floor-stacked",
        "few-cluster-floor-tmle", "few-cluster-fold-variance", "canonical-stratified-drtmle",
        "case-control-known-prevalence", "case-control-known-prevalence-small",
        "clustered-unequal-cvtmle", "ctmle-oat-per-arm-parametric", "learner-assessment-point",
        "learner-assessment-reassignment", "stacked-mar-arm-indexed-cvtmle",
        "adaptive-iptw-pairing", "two-phase-tmle", "clustered-few-cluster-tmle",
        "few-cluster-adaptive-learners",
    }
)

DROP = ("requested_replicates",)


def _sorted(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.drop(columns=[c for c in DROP if c in frame.columns]).copy()
    for c in frame.columns:
        if not pd.api.types.is_numeric_dtype(frame[c]) and not pd.api.types.is_bool_dtype(frame[c]):
            frame[c] = frame[c].astype(object).where(frame[c].notna(), None).astype(str)
    return frame.sort_values(list(frame.columns), kind="mergesort").reset_index(drop=True)


def _primary(record: StudyRecord, k: int, jobs: int) -> pd.DataFrame:
    module = importlib.import_module(record.runner_module)
    result = module.draw_and_fit(replicates=k, n=record.n, n_jobs=jobs)
    rows = result.rows
    return rows.loc[rows["implementation"] == record.implementation]


def _property(record: StudyRecord, k: int, jobs: int) -> pd.DataFrame | None:
    """The property rows of replicates below k, or None when the stream has no such route.

    Every evidence module that imported ``replication.fit_properties`` (``run_cells``, the
    property modules, artifact hooks) gets the limited version, so a module whose loop does not
    go through it is caught by the call counter and by the per-study wall limit of ``run``.
    """
    if not record.properties_module or record.record_kind != "replicates":
        return None
    module = importlib.import_module(record.properties_module)
    original = replication.fit_properties
    calls = {"n": 0}

    def limited(payloads, *args, replicate_of, **kwargs):  # type: ignore[no-untyped-def]
        calls["n"] += 1
        kept = [p for p in payloads if replicate_of(p) < k]
        return original(kept, *args, replicate_of=replicate_of, **kwargs)

    patched = [m for m in list(sys.modules.values())
               if m is not None and getattr(m, "fit_properties", None) is original]
    for m in patched:
        m.fit_properties = limited
    try:
        with replication.recording(record.implementation, witness=getattr(module, "PROPERTY_WITNESS", None)):
            if record.property_artifacts:
                rows, _extras = module.generate_property_artifacts(n_jobs=jobs)
            else:
                rows = module.generate_property_rows(n_jobs=jobs)
    finally:
        for m in patched:
            m.fit_properties = original
    if calls["n"] == 0:
        return None
    return rows


def _one(out: Path, slug: str, k: int, jobs: int) -> None:
    warnings.simplefilter("ignore")
    record = next(r for r in registered() if r.slug == slug)
    here = out / slug
    here.mkdir(exist_ok=True)
    status: dict = {"slug": slug}
    started = time.time()
    for stream, fn in (("primary", _primary), ("property", _property)):
        t = time.time()
        try:
            rows = fn(record, k, jobs)
            if rows is None:
                status[stream] = "not replayable"
            else:
                _sorted(rows).to_parquet(here / f"{stream}.parquet", index=False)
                status[stream] = "ok"
        except Exception as error:  # recorded; the study then regenerates
            status[stream] = f"raised {type(error).__name__}: {error}"[:400]
            (here / f"{stream}.traceback.txt").write_text(traceback.format_exc())
        status[f"{stream}_seconds"] = round(time.time() - t, 1)
    status["seconds"] = round(time.time() - started, 1)
    (here / "status.json").write_text(json.dumps(status, indent=1) + "\n")


def run(out: Path, slugs: list[str], k: int, jobs: int, limit: float) -> None:
    import subprocess

    out.mkdir(parents=True, exist_ok=True)
    if not (out / "meta.json").exists():
        (out / "meta.json").write_text(json.dumps({**source_meta(), "replicates": k, "jobs": jobs}, indent=1) + "\n")
    for slug in slugs:
        here = out / slug
        if (here / "status.json").exists():
            continue
        here.mkdir(exist_ok=True)
        try:
            subprocess.run([sys.executable, __file__, "one", str(out), slug, str(k), str(jobs)],
                           timeout=limit, check=False)
        except subprocess.TimeoutExpired:
            pass
        if not (here / "status.json").exists():
            (here / "status.json").write_text(json.dumps({"slug": slug, "primary": "timeout or crash", "property": "timeout or crash", "limit_seconds": limit}, indent=1) + "\n")
        print((here / "status.json").read_text().replace("\n", " "), flush=True)


def _compare(a: pd.DataFrame, b: pd.DataFrame, rtol: float) -> str:
    if list(a.columns) != list(b.columns):
        return f"columns differ: {sorted(set(a.columns) ^ set(b.columns))}"
    if len(a) != len(b):
        return f"row counts differ: {len(a)} vs {len(b)}"
    bad = [c for c in a.columns if not equal_entries(a[c], b[c], rtol).all()]
    return "equal" if not bad else f"differs in {bad}"


def committed(out: Path, rtol: float) -> None:
    by_slug = {r.slug: r for r in registered()}
    report = {}
    for here in sorted(p for p in out.iterdir() if (p / "status.json").exists()):
        record = by_slug[here.name]
        status = json.loads((here / "status.json").read_text())
        k = json.loads((out / "meta.json").read_text())["replicates"]
        verdict = {}
        for stream, name, key in (("primary", "replicates.parquet", "replicate"),
                                  ("property", "property-replicates.parquet", "replicate")):
            if status.get(stream) != "ok":
                verdict[stream] = status.get(stream)
                continue
            new = read_rows(here / f"{stream}.parquet")
            old = read_rows(record.artifacts / name)
            if stream == "primary":
                old = old.loc[old["implementation"] == record.implementation]
            old = old.loc[old[key] < k]
            # replicates the committed run lost have no committed row; the replay must lose the same
            new_keys = set(map(tuple, new[[c for c in ("scenario", "property", "cell", "replicate") if c in new]].astype(str).values))
            old_keys = set(map(tuple, old[[c for c in ("scenario", "property", "cell", "replicate") if c in old]].astype(str).values))
            if new_keys != old_keys:
                verdict[stream] = f"keys differ: {len(new_keys - old_keys)} new only, {len(old_keys - new_keys)} committed only"
                continue
            # the runner's rows can carry diagnostics the record keeps in another artifact
            # (fit-diagnostics.csv); compare the columns the record holds
            shared = [c for c in old.columns if c in new.columns and c not in DROP]
            extra = sorted(set(old.columns) - set(new.columns) - set(DROP))
            if extra:
                verdict[stream] = f"committed columns missing from the replay: {extra}"
                continue
            verdict[stream] = _compare(_sorted(new[shared]), _sorted(old[shared]), rtol)
        report[here.name] = verdict
        print(here.name, verdict, flush=True)
    (out / f"committed-rtol{rtol:g}.json").write_text(json.dumps(report, indent=1) + "\n")


def compare(a: Path, b: Path) -> None:
    report = {}
    for here in sorted(p for p in b.iterdir() if (p / "status.json").exists()):
        there = a / here.name
        verdict = {}
        for stream in ("primary", "property"):
            pa, pb = there / f"{stream}.parquet", here / f"{stream}.parquet"
            if not (pa.exists() and pb.exists()):
                verdict[stream] = "missing on a side"
                continue
            verdict[stream] = _compare(read_rows(pa), read_rows(pb), 0.0)
        report[here.name] = verdict
        print(here.name, verdict, flush=True)
    (b / "compare.json").write_text(json.dumps(report, indent=1) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--replicates", type=int, default=2)
    r.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    r.add_argument("--studies", nargs="+")
    r.add_argument("--skip-must", action="store_true")
    r.add_argument("--shard", default="0/1")
    r.add_argument("--limit", type=float, default=1800.0, help="wall seconds per study")
    o = sub.add_parser("one")
    o.add_argument("out", type=Path)
    o.add_argument("slug")
    o.add_argument("k", type=int)
    o.add_argument("jobs", type=int)
    c = sub.add_parser("committed")
    c.add_argument("out", type=Path)
    c.add_argument("--rtol", type=float, default=1e-9)
    p = sub.add_parser("compare")
    p.add_argument("a", type=Path)
    p.add_argument("b", type=Path)
    args = parser.parse_args()
    if args.command == "run":
        slugs = args.studies or [r.slug for r in registered()]
        if args.skip_must:
            slugs = [s for s in slugs if s not in MUST]
        i, n = map(int, args.shard.split("/"))
        run(args.out, slugs[i::n], args.replicates, args.jobs, args.limit)
    elif args.command == "one":
        _one(args.out, args.slug, args.k, args.jobs)
    elif args.command == "committed":
        committed(args.out, args.rtol)
    else:
        compare(args.a, args.b)


if __name__ == "__main__":
    main()
