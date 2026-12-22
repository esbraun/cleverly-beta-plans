"""Register the revision F18 record of ``sparse-arm-support``: a FAIL, with a stated exception.

Eric chose "Ship with a stated exception" on 2026-12-22. Owner of the exception: X313. Run from a
checkout of the library branch ``claude/x151-f18-pr``:

    PYTHONPATH=src:. python register_step7.py check    --units M --results DIR
    PYTHONPATH=src:. python register_step7.py register --units M --results DIR \
        --units-commits SHA1,SHA2,SHA3,SHA4 --post-hoc-at SHA

``M`` holds the merged units, ``M/0d99f0708cb2/<cell>/<a>-<b>.npz``. ``DIR`` holds the run's
``summary.json`` and ``report.txt``. ``check`` refuses a partial run, another HEAD, other pins, a
wrong replicate count, any failing gate but ``implementation``, any failing check but ``safety``,
and a summary that ``summarize`` does not reproduce from the units.

``register`` keeps the run's two files as ``registered-summary.json`` and ``registered-report.txt``
and writes ``summary.json`` and ``report.txt`` as those files with the post hoc block added. The
declared part is copied, not recomputed: on another CPU the same module moves about 90 readings in
their last bits (1e-14 relative). It commits nothing.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import json
import math
import shutil
from pathlib import Path
from typing import Any

from tests.studies import sparse_arm_support as sas

RUN = "0d99f0708cb29cd344fc5cd0d58c24dec888008a"
RECORD = Path("tests/canonical/sparse_arm_support")


def refuse(ok: bool, why: str) -> None:
    if not ok:
        raise SystemExit(f"refused: {why}")


def cells(units: Path) -> dict[str, dict[str, Any]]:
    """The file count and digest of each cell, under the record's ``cell_hash`` rule."""
    out = {}
    root = units / RUN[:12]
    refuse(root.is_dir(), f"{root} is missing (a smoke run's folder starts with 'smoke-')")
    extra = {p.name for p in root.iterdir()} - {c.name for c in sas.CELLS}
    refuse(not extra, f"undeclared cells {sorted(extra)}")
    for cell in sorted(c.name for c in sas.CELLS):
        files = sorted((root / cell).glob("*.npz"))
        refuse(bool(files), f"cell {cell} has no units")
        lines = "".join(f"{f.name} {hashlib.sha256(f.read_bytes()).hexdigest()}\n" for f in files)
        out[cell] = {
            "files": len(files),
            "sha256": hashlib.sha256(lines.encode()).hexdigest(),
        }
    return out


def same(a: Any, b: Any) -> bool:
    """Equal JSON, with floats to 1e-9 relative (a merge machine may differ in the last bit)."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, float) and isinstance(b, float):
        return (math.isnan(a) and math.isnan(b)) or math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    return bool(a == b)


def check(units: Path, results: Path) -> tuple[dict[str, Any], list[Any], dict[str, Any], int]:
    summary = json.loads((results / "summary.json").read_text(encoding="utf-8"))
    report = (results / "report.txt").read_text(encoding="utf-8")
    refuse(summary["head"] == RUN, f"the summary ran at {summary['head']}, not {RUN}")
    refuse(
        not summary["partial"],
        "the summary is partial (the smoke rehearsal, or a cut run)",
    )
    hashes = cells(units)
    sas.check_pins()
    head, data = sas.load(units, RUN, allow_partial=False, smoke=False)
    refuse(head == RUN, f"the units ran at {head}")
    count = sum(len(raw["reps"]) for raw in data.values())
    refuse(count == sum(c.R for c in sas.CELLS) == 194_000, f"{count} replicates")
    errored = sum(1 for raw in data.values() for e in raw["errors"] if e)
    again = json.loads(
        json.dumps(sas._jsonable(sas.summarize(data) | {"head": head, "partial": False}))
    )
    post_hoc = again.pop("post_hoc")
    refuse(
        same(again, summary),
        "summarize does not reproduce summary.json from these units",
    )
    failed = {g for g, ok in summary["gates"].items() if not ok}
    checks = {r["check"] for r in summary["implementation"] if not r["pass"]}
    refuse(
        (summary["verdict"], failed, checks) == ("fail", {"implementation"}, {"safety"}),
        f"not the accepted exception: {summary['verdict']}, {failed}, {checks}",
    )
    refuse(report.rstrip().endswith("verdict: fail"), "report.txt does not end in its verdict")
    return summary, post_hoc, hashes, errored


def register(a: argparse.Namespace) -> None:
    summary, post_hoc, hashes, errored = check(a.units, a.results)
    prov = {
        "study": "sparse-arm-support",
        "module": "tests/studies/sparse_arm_support.py",
        "revision": "F18",
        "verdict": "fail; shipped with a stated exception (Eric 2026-12-22, owner X313)",
        "run": RUN,
        "summarized_at": RUN,
        "post_hoc": {
            "summarized_at": a.post_hoc_at,
            "note": "The fits and the declared readings (registered-summary.json, "
            "registered-report.txt) are the run commit's. The later module fitted nothing: it "
            "read the saved units and added the post_hoc block.",
        },
        "not_shipped": {
            "cells": ["DRTMLE_scale"],
            "note": "This reported cell gates nothing. It ran at the run commit, where DRTMLE "
            "read its curve and counts at the calibrated propensity. The shipped DRTMLE reads its "
            "own propensity, so these readings do not describe it.",
        },
        "replicates": sum(c.R for c in sas.CELLS),
        "errored_replicates": errored,
        "units": {
            "repository": "esbraun/cleverly-beta-plans",
            "branch": "claude/x151-f18-step7-out-<i> (i = 1 to 4)",
            "commit": a.units_commits.split(","),
            "path": f"rows/X151/fixes/F18/step7/out/shard-<i>/{RUN[:12]}",
            "note": "Each unit's metadata had a local path redacted before it was pushed. The "
            "digests here are of the pushed files; rows/X151/fixes/F18/step7/SHA256SUMS.txt pairs "
            "each with its original's.",
        },
        "cell_hash": "sha256 over a line '<name> <sha256>' and a newline for each .npz file, "
        "in name order",
        "cells": hashes,
    }
    for name in ("summary.json", "report.txt"):
        shutil.copyfile(a.results / name, RECORD / f"registered-{name}")
    (RECORD / "summary.json").write_text(
        json.dumps(summary | {"post_hoc": post_hoc}, indent=1) + "\n", encoding="utf-8"
    )
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        sas.print_post_hoc(post_hoc)
    declared = (a.results / "report.txt").read_text(encoding="utf-8")
    (RECORD / "report.txt").write_text(declared + printed.getvalue(), encoding="utf-8")
    (RECORD / "provenance.json").write_text(json.dumps(prov, indent=1) + "\n", encoding="utf-8")
    print("record written")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("check", "register"))
    p.add_argument("--units", type=Path, required=True)
    p.add_argument("--results", type=Path, required=True)
    p.add_argument("--units-commits")
    p.add_argument("--post-hoc-at")
    a = p.parse_args()
    if a.command == "check":
        _summary, post_hoc, hashes, errored = check(a.units, a.results)
        print(f"ok, the accepted FAIL: {len(hashes)} cells, {errored} errored replicates")
        sas.print_post_hoc(post_hoc)
        return
    refuse(
        bool(a.units_commits and a.post_hoc_at),
        "register needs --units-commits and --post-hoc-at",
    )
    register(a)


if __name__ == "__main__":
    main()
