"""Read the pinned lookup and frozen ledgers. No study draws."""
from pathlib import Path
from collections import Counter
import sys
import csv

old = Path(__file__).resolve().parents[1] / "rev4"
sys.path.insert(0, str(old))
from floors import base, reachable, coeff, finish, check, law

with (old/"entries.csv").open() as src:
    rows = list(csv.DictReader(src))
entries = {(r["family"], r["design"], r["kind"]): r for r in rows}
assert len(entries) == len(rows) == 281 and entries.keys() == reachable
assert all(base[k] == int(r["shipped"]) for k, r in entries.items())
shared = reachable - coeff
assert len(shared) == 187 and len(coeff) == 94
assert sum(v < 40 and not k[2].startswith("msm_") for k, v in base.items()) == 364
queued = {k for k in entries if int(entries[k]["queued"])}
untouched = {k for k in entries if int(entries[k]["a"]) < 40}
assert (len(queued), len(untouched), len(untouched-queued)) == (91, 23, 7)
print("shared", Counter(k[2] for k in shared))
print("untouched outside queue", len(untouched-queued))
with (old/"order.csv").open() as src:
    order = list(csv.DictReader(src))
assert len(order) == 43
keys = set()
for i, r in enumerate(order, 1):
    assert int(r["rank"]) == i and int(r["selected"]) == (i <= 14)
    group = {k for k in reachable if k[1] == r["design"] and (k in coeff) == (r["study"] == "msm")}
    assert len(group) == int(r["entries"]) and not keys & group
    assert (group & queued) == (group if i <= 14 else set())
    keys.update(group)
assert keys == reachable
for subset in (order[:14], order):
    for outcome in ("end", "survival", "competing"):
        batch = [r for r in subset if law.DESIGNS_BY_NAME[r["design"]].outcome == outcome]
        print(outcome, sum(int(r["entries"]) for r in batch), round(sum(float(r["total"]) for r in batch), 3))
print("property hours", sum(float(r["property"]) for r in order[:14]))
root = old.parents[4] / "tmle/tests/canonical"
cost = 0
for study in ("designs", "msm"):
    names = {r["design"] for r in order[:14] if r["study"] == study}
    with (root/("few_cluster_longitudinal_"+study)/"property-timing.csv").open() as src:
        for r in csv.DictReader(src):
            if r["design"] in names:
                cost += float(r["cpu_seconds"]) * 8000/int(r["replicates"])
print("at 8000", cost/3600)
# Synthetic X353 raises on every shared key. Drop their inherited effects too.
before = finish((q, 40) for q in shared)
rerouted = finish((q, max(base[q], base[q]-1)) for q in shared)
assert rerouted == base
print("stale direct and identity", sum(before[q]>base[q] for q in shared),
      sum(before[q]>base[q] for q in coeff))
best = finish((q, 40) for q in reachable-queued)
assert sum(best[q] == 40 for q in queued) == 4
check(best)
static = {q for q in base if q not in reachable and not q[2].startswith("msm_") and base[q]<39}
raised = finish([(q, 40) for q in reachable-queued]+[(q, 39) for q in static])
assert all(raised[q] == 39 for q in static)
print("static maximum checks", check(raised))
