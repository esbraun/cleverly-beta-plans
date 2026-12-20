"""Reconcile only prior page records without importing the package or running examples."""
import json
from pathlib import Path
import random
import sys

random.seed(72113)
runs = Path(__file__).resolve().parents[2] / "runs"
partial = sys.argv[1:] == ["--partial"]


def collect(kind):
    package = "src" if kind == "source" else "site-packages"
    prior = []
    for line in (runs / "A" / (kind + ".jsonl")).read_text(encoding="utf8").splitlines():
        if line.startswith("{"):
            prior.append(json.loads(line))
    assert prior[1]["package"][0] == package
    pages = {i: row for i, row in enumerate(r for r in prior if "page" in r)}
    assert len(pages) == 7
    for file in sorted((runs / "A-1" / kind).glob("*.json")):
        data = json.loads(file.read_text(encoding="utf8"))
        i = data["index"]
        assert 7 <= i < 68 and i not in pages and file.stem == f"{i:02d}"
        events = data["events"]
        assert events[1]["package"][0] == package
        assert events[0]["versions"]["cleverly"] == "0.2.11"
        assert events[2] == {"total_pages": 68, "total_cells": 641}
        end = events[-1]
        if data["status"] or data["stderr"] or "page" not in end:
            print(kind, i, "review process", data["status"], "stderr length", len(data["stderr"]))
        if "page" not in end:
            continue
        assert events[3]["start"] == end["page"]
        pages[i] = end
    assert len(set(r["page"] for r in pages.values())) == len(pages)
    counts = {key: sum(len(r[key]) for r in pages.values()) for key in ["errors", "moves"]}
    cells = sum(r["cells"] for r in pages.values())
    print(kind, "pages", len(pages), "cells", cells, counts)
    for i, row in sorted(pages.items()):
        if row["errors"] or row["moves"]:
            print(i, row["page"], "errors", [(e[0], e[1]) for e in row["errors"]],
                  "text flags", row["moves"])
    if not partial:
        assert len(pages) == 68 and cells == 641
    return pages


source, wheel = collect("source"), collect("wheel")
common = source.keys() & wheel.keys()
print("paired", len(common), "cells", sum(source[k]["cells"] for k in common))
for i in sorted(common):
    for key in ("page", "cells", "errors", "moves", "outputs"):
        if source[i][key] != wheel[i][key]:
            print("difference", i, key)
            assert key not in ("page", "cells")
assert all(k in common for k in range(7))
def paired_inventory(left, right):
    return len(left) == len(right) and all(
        i in right and r["page"] == right[i]["page"] and r["cells"] == right[i]["cells"]
        for i, r in left.items()
    )


left = {i: source[i] for i in common}
right = {i: wheel[i] for i in common}
assert paired_inventory(left, right)
assert not paired_inventory(left, {i: r for i, r in right.items() if i})
assert not paired_inventory(left, {**right, 0: dict(right[0], cells=right[0]["cells"] + 1)})
print("detected omitted page and changed count")
