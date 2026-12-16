"""X182 probe 1: does every cell a support row names resolve to a committed artifact row
of one of the row's evidence studies, and did that row pass?

Run from a cleverly-tmle checkout: .venv/bin/python <this file>
A cell resolves when it is
  * "property/cell" matching a properties.csv row, or
  * a bare cell name in properties.csv's `cell` column, or
  * a scenario or estimand name in summary.csv / performance-tests.csv, or
  * any token found in another CSV of the artifacts folder (reported as 'other').
"""
from __future__ import annotations
import csv, sys, collections, json
from pathlib import Path
from cleverly._support import registered_rows
from tests.studies.evidence.registry import registered

recs = {r.slug: r for r in registered()}

def load(path):
    if not path.exists():
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

cache = {}
def tables(slug):
    if slug in cache:
        return cache[slug]
    r = recs[slug]
    d = r.artifacts
    props = load(d / "properties.csv")
    perf = load(d / "performance-tests.csv")
    other = {}
    for p in sorted(d.rglob("*.csv")):
        if p.name in ("properties.csv", "performance-tests.csv"):
            continue
        try:
            other[p.relative_to(d).as_posix()] = p.read_text(errors="ignore")
        except Exception:
            pass
    cache[slug] = (props, perf, other, r)
    return cache[slug]

def truthy(v):
    return str(v).strip().lower() == "true"

out = collections.Counter()
unresolved, failing = [], []
for row in registered_rows():
    for cell0 in row.cells:
        hits = []
        slugs = row.evidence
        cell = cell0
        if ":" in cell0 and cell0.split(":", 1)[0] in recs:
            slugs = (cell0.split(":", 1)[0],)
            cell = cell0.split(":", 1)[1]
        for slug in slugs:
            props, perf, other, rec = tables(slug)
            if "/" in cell:
                prop, c = cell.split("/", 1)
                m = [p for p in props if p["property"] == prop and p["cell"] == c]
                if m:
                    hits.append(("prop", slug, [truthy(x.get("passed")) for x in m], [x.get("role") for x in m]))
                    continue
            m = [p for p in props if p["cell"] == cell]
            if m:
                hits.append(("cell", slug, [truthy(x.get("passed")) for x in m], [x.get("role") for x in m]))
                continue
            m = [p for p in perf if cell in (p.get("scenario"), p.get("estimand"))]
            if m:
                hits.append(("perf", slug, [truthy(x.get("passed")) for x in m], []))
                continue
            if cell in rec.scenarios or any(cell in v for v in rec.scenarios.values()):
                hits.append(("declared", slug, [], []))
                continue
            if any(p["property"] == cell for p in props):
                hits.append(("property", slug, [], []))
                continue
            combos = {f"{i}_{sc}" for i in rec.implementations for sc in rec.scenarios} | {
                f"{sc}_{i}" for i in rec.implementations for sc in rec.scenarios}
            if cell in combos:
                hits.append(("impl_scenario", slug, [], []))
                continue
            o = [k for k, t in other.items() if cell in t]
            if o:
                hits.append(("other", slug, o, []))
        if not hits:
            unresolved.append((row.id, cell0, row.evidence))
            out["unresolved"] += 1
        else:
            out[hits[0][0]] += 1
            for kind, slug, passed, roles in hits:
                if kind in ("prop", "cell") and passed and not all(passed):
                    failing.append((row.id, cell, slug, passed, roles, sorted(row.kinds)))
                if kind == "perf" and passed and not all(passed):
                    failing.append((row.id, cell, slug, passed, roles, sorted(row.kinds)))
print(dict(out))
print("UNRESOLVED", len(unresolved))
for u in unresolved:
    print("  ", u)
print("FAILING-OR-MIXED", len(failing))
for f in failing:
    print("  ", f)
