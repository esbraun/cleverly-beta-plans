"""Register the revision F18 record of ``sparse-arm-support`` (X151-F18 step 8).

Run from a clean checkout of the library branch ``claude/x151-f18-pr``:

    PYTHONPATH=src:. python register_step7.py check    --units M --results DIR
    PYTHONPATH=src:. python register_step7.py register --units M --results DIR \
        --units-branches "claude/x151-f18-step7-out-<i> (i = 1 to 4)" \
        --units-commits SHA1,SHA2,SHA3,SHA4 --summarized-at SHA

``M`` holds the merged units, ``M/0d99f0708cb2/<cell>/<a>-<b>.npz``. ``DIR`` holds the run's
``summary.json`` and ``report.txt``. ``check`` refuses a smoke run, a partial run, another HEAD,
other pins, a wrong replicate count, a failing gate, and a summary that ``summarize`` does not
reproduce from the units. ``register`` runs the same checks, then writes the record, removes the
replaced record's ``registered-*`` files, and edits the test module, the study docstring and the
result paragraph of ``inference.md``. It changes nothing under ``src/``. It prints the readings for the two documentation placeholders and the pull
request body. It commits nothing.

A failing verdict stops here. The documentation then has to say so, and no change is registered.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
from pathlib import Path
from typing import Any

from tests.studies import sparse_arm_support as sas

RUN = "0d99f0708cb29cd344fc5cd0d58c24dec888008a"
RECORD = Path("tests/canonical/sparse_arm_support")
DOC = Path("docs/technical-reference/inference.md")
TEST = Path("tests/unit/test_sparse_arm_support.py")
MARK = "X151-F18-STEP7-RESULT"
SCALE = ("scale_L0.0065_noid", "scale_L0.0065_id", "scale_rigidQ", "scale_noise30")


def refuse(ok: bool, why: str) -> None:
    if not ok:
        raise SystemExit(f"refused: {why}")


def cells(units: Path) -> dict[str, dict[str, Any]]:
    """The file count and digest of each cell, under the record's ``cell_hash`` rule."""
    out = {}
    root = units / RUN[:12]
    refuse(
        root.is_dir(), f"{root} is missing (a smoke run's folder starts with 'smoke-')"
    )
    extra = {p.name for p in root.iterdir()} - {c.name for c in sas.CELLS}
    refuse(not extra, f"undeclared cells {sorted(extra)}")
    for cell in sorted(c.name for c in sas.CELLS):
        files = sorted((root / cell).glob("*.npz"))
        refuse(bool(files), f"cell {cell} has no units")
        lines = "".join(
            f"{f.name} {hashlib.sha256(f.read_bytes()).hexdigest()}\n" for f in files
        )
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
        return (math.isnan(a) and math.isnan(b)) or math.isclose(
            a, b, rel_tol=1e-9, abs_tol=1e-12
        )
    return bool(a == b)


def check(units: Path, results: Path) -> tuple[dict[str, Any], dict[str, Any], int]:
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
        json.dumps(
            sas._jsonable(sas.summarize(data) | {"head": head, "partial": False})
        )
    )
    refuse(
        same(again, summary),
        "summarize does not reproduce summary.json from these units",
    )
    failed = [g for g, ok in summary["gates"].items() if not ok]
    refuse(
        summary["verdict"] == "pass" and not failed,
        f"verdict fail, gates {failed}: STOP",
    )
    refuse(
        report.rstrip().endswith("verdict: pass"),
        "report.txt does not end in its verdict",
    )
    return summary, hashes, errored


def quotes(summary: dict[str, Any]) -> dict[str, str]:
    """The readings the documentation quotes, each as the text it must hold.

    The same rule is in the committed test, which reads them from the committed summary.
    """

    def span(rows: list[dict[str, Any]], key: str) -> str:
        low, high = min(r[key] for r in rows), max(r[key] for r in rows)
        return f"{low:.3f} to {high:.3f}"

    gated = summary["calibration"]
    scale = [r for r in gated if r["cell"] in SCALE]
    three = [r for r in summary["reported"] if r["cell"] == "A3_ATT"]
    return {
        "calibration coverage": span(gated, "coverage"),
        "calibration ratio": span(gated, "ratio"),
        "scale coverage": span(scale, "coverage"),
        "scale ratio": span(scale, "ratio"),
        "three-arm ATT coverage": span(three, "coverage"),
        "three-arm ATT ratio": span(three, "ratio"),
    }


def paragraph(q: dict[str, str]) -> str:
    return (
        "Every gate passes. Over the gated calibration cells, supported intervals cover\n"
        f"{q['calibration coverage']}, with an SE ratio of {q['calibration ratio']}. On the "
        "120-stratum law they\n"
        f"cover {q['scale coverage']}, with an SE ratio of {q['scale ratio']}. The reported "
        "three-arm ATT contrasts\n"
        f"cover {q['three-arm ATT coverage']}, with an SE ratio of {q['three-arm ATT ratio']}."
    )


NEW_TEST = """def _span(rows: list[dict], key: str) -> str:
    return f"{min(r[key] for r in rows):.3f} to {max(r[key] for r in rows):.3f}"


def test_the_readings_the_docs_quote_are_the_records() -> None:
    summary = _record("summary.json")
    root = Path(__file__).resolve().parents[2]
    page = (root / "docs/technical-reference/inference.md").read_text(encoding="utf-8")
    text = " ".join(page.split())
    gated = summary["calibration"]
    scale = [r for r in gated if r["cell"].startswith("scale_")]
    three = [r for r in summary["reported"] if r["cell"] == "A3_ATT"]
    assert len(scale) == 8 and len(three) == 2
    for rows in (gated, scale):
        assert f"{_span(rows, 'coverage')}, with an SE ratio of {_span(rows, 'ratio')}" in text
    assert f"{_span(three, 'coverage')}, with an SE ratio of {_span(three, 'ratio')}" in text
"""


def swap(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    refuse(
        text.count(old) == 1,
        f"{path}: expected one {old[:60]!r}, found {text.count(old)}",
    )
    path.write_text(text.replace(old, new), encoding="utf-8")


def cut(text: str, name: str) -> tuple[str, str]:
    """``text`` split around the top-level test ``name``: before it, and after it."""
    start = text.index(f"def {name}(")
    following = re.compile(r"^(?:def |@|class )", re.M).search(text, start + 4)
    return text[:start], text[following.start() :] if following else ""


def edits(q: dict[str, str]) -> None:
    text = TEST.read_text(encoding="utf-8")
    before, after = cut(
        text, "test_the_registered_summary_differs_only_in_the_amended_control"
    )
    text = before + after
    before, after = cut(text, "test_the_readings_the_docs_quote_are_the_records")
    text = before + NEW_TEST + ("\n\n" + after if after else "")
    TEST.write_text(text, encoding="utf-8")
    swap(
        Path("tests/studies/sparse_arm_support.py"),
        "The\ncommitted record ran on the earlier pins (the bracket at 2.42, the first-order "
        "factor) and is\nregenerated at the plan's step 7; until then its pins differ from "
        "these. Labels",
        "The\ncommitted record ran on these pins; the record it replaced ran on the bracket at "
        "2.42 and the\nfirst-order factor. Labels",
    )
    page = DOC.read_text(encoding="utf-8")
    comment = next(line for line in page.splitlines() if MARK in line)
    DOC.write_text(page.replace(comment, "\n" + paragraph(q)), encoding="utf-8")


def register(a: argparse.Namespace) -> None:
    summary, hashes, errored = check(a.units, a.results)
    commits = a.units_commits.split(",")
    prov = {
        "study": "sparse-arm-support",
        "module": "tests/studies/sparse_arm_support.py",
        "revision": "F18",
        "run": RUN,
        "summarized_at": a.summarized_at,
        "replicates": sum(c.R for c in sas.CELLS),
        "errored_replicates": errored,
        "units": {
            "repository": "esbraun/cleverly-beta-plans",
            "branch": a.units_branches,
            "commit": commits if len(commits) > 1 else commits[0],
            "path": f"rows/X151/fixes/F18/step7/out/shard-<i>/{RUN[:12]}",
        },
        "cell_hash": "sha256 over a line '<name> <sha256>' and a newline for each .npz file, "
        "in name order",
        "cells": hashes,
    }
    for name in ("summary.json", "report.txt"):
        shutil.copyfile(a.results / name, RECORD / name)
    for name in ("registered-summary.json", "registered-report.txt"):
        (RECORD / name).unlink(missing_ok=True)
    (RECORD / "provenance.json").write_text(
        json.dumps(prov, indent=1) + "\n", encoding="utf-8"
    )
    edits(quotes(summary))
    print("record written; by hand (registration.md, step 4):")
    print("  - docs/roadmap.md placeholder, and the comments the steps list")
    print("readings:", json.dumps(quotes(summary), indent=1))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("check", "register"))
    p.add_argument("--units", type=Path, required=True)
    p.add_argument("--results", type=Path, required=True)
    p.add_argument("--units-branches")
    p.add_argument("--units-commits")
    p.add_argument("--summarized-at")
    a = p.parse_args()
    if a.command == "check":
        summary, hashes, errored = check(a.units, a.results)
        print(f"ok: {len(hashes)} cells, {errored} errored replicates")
        print(json.dumps(quotes(summary), indent=1))
        return
    refuse(
        bool(a.units_branches and a.units_commits and a.summarized_at),
        "register needs the --units-branches, --units-commits and --summarized-at provenance",
    )
    register(a)


if __name__ == "__main__":
    main()
