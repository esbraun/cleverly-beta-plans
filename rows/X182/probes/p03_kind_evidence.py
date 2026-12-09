"""X182 probe 3: every inference kind a support row licenses has, in at least one of the row's
evidence studies, a positive cell of the property family that measures that kind.

The family-to-kind map is tests/studies/evidence/support_dispositions.kinds_of (red-cell ledger).
Kinds with no property family (point, derived, wald_policy, bootstrap_bca, bootstrap_band) are
listed, not judged. Run: PYTHONPATH=. .venv/bin/python <this file>
"""
from __future__ import annotations
import csv, collections
from cleverly._support import registered_rows
from tests.studies.evidence.registry import registered
from tests.studies.evidence.support_dispositions import T_REFERENCE_SLUGS

recs = {r.slug: r for r in registered()}

def families(slug):
    a = recs[slug].artifacts
    out = collections.defaultdict(list)
    p = a / "properties.csv"
    if p.exists():
        for x in csv.DictReader(open(p, newline="")):
            if x["role"] == "positive":
                out[x["property"]].append((x["cell"], x.get("passed") == "True"))
    perf = a / "performance-tests.csv"
    if perf.exists():
        rows = list(csv.DictReader(open(perf, newline="")))
        out["__perf_coverage"] = [(f'{x.get("implementation")}/{x.get("scenario")}/{x.get("estimand")}', x.get("coverage_valid") == "True") for x in rows]
    return out

def kind_cells(kind, slug, fam):
    if kind == "wald":
        c = [x for x in fam.get("interval_calibration", []) if "boot" not in x[0]]
        for f in ("replicate_variance", "clustered_calibration", "weighted_calibration"):
            c += fam.get(f, [])
        c += fam.get("clustered_inference", []) + fam.get("few_cluster_reference", []) + fam.get("__perf_coverage", [])
        return c
    if kind == "wald_t":
        c = fam.get("few_cluster_reference", []) + fam.get("clustered_inference", [])
        # wald_t is also measured by interval_calibration cells read on the t reference, and by
        # the replicate and clustered calibration families (row limits say so).
        for f in ("interval_calibration", "replicate_variance", "clustered_calibration"):
            c += [x for x in fam.get(f, []) if "boot" not in x[0]]
        return c
    if kind == "band":
        return fam.get("simultaneous_coverage", [])
    if kind == "bootstrap":
        return [x for x in fam.get("interval_calibration", []) if "boot" in x[0]] + fam.get("bootstrap_coverage", [])
    return None

missing, unjudged = [], collections.Counter()
for row in registered_rows():
    for kind in sorted(row.kinds):
        if kind == "point":
            continue
        allc, judged = [], False
        for slug in row.evidence:
            c = kind_cells(kind, slug, families(slug))
            if c is None:
                continue
            judged = True
            allc += c
        if not judged:
            unjudged[kind] += 1
            continue
        if not allc:
            missing.append((row.id, kind, row.evidence, "no cell of the family"))
        elif not any(p for _, p in allc):
            missing.append((row.id, kind, row.evidence, f"{len(allc)} cells, none passed", dict(row.shortfalls).get(kind, "")[:80]))
print("unjudged kinds:", dict(unjudged))
print("KIND WITHOUT A PASSING CELL:", len(missing))
for m in missing:
    print("  ", m)
