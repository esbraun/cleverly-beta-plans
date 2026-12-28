"""Rerun the shipped recount on the archived captures. Arguments: tree, census directory, archived report.

The two serial smoke parts are not in the archive, so the merge check cannot run; the shards are read directly."""
import hashlib, json, sys
tree, cen, rep = sys.argv[1:4]; sys.path[:0] = [tree + "/src", tree]
from pathlib import Path
from tests.studies import curve_levels_recount as r, curve_levels_replay as c
crossed = set(); strict = c._compare
def compare(a, b):  # the shipped check refuses the archive on these two decisions, so count them instead
    crossed.update((b["replicate"], k) for k in ("covered", "rejected") if a[k] != b[k])
    strict(a | {k: b[k] for k in ("covered", "rejected")}, b)
c._compare = compare
root = Path(cen); merged = c._load(root / "merge.json"); orig = c._evidence(Path(tree)); recs = []; pairs = []
for i in range(1600):
    p = {s: c._block(root / c._part("shard", s, 1 + i % 6), i, merged["parts"][c._part("shard", s, 1 + i % 6)], orig[i]) for s in c.SIDES}
    c._pair(p["base"], p["head"]); recs.append({"index": i, "seed": c.seed(i), **{k: c._project(v) for k, v in p.items()}})
    assert [c._digest(c._json(p[s])) for s in c.SIDES] == merged["capture_sha256"][2 * i:2 * i + 2]
    pairs.append({s: {k: p[s][k] for k in ("views", "catalog")} for s in c.SIDES} if i % 8 == 4 or i in (0, 84, 97, 305, 986, 1417, 1585) else None)
print("projection digest matches the merge:", c._digest(c._json(recs)) == merged["projection_sha256"])
new = r.audit(recs); old = json.loads(Path(rep).read_text())
views = [x.pop("views") for x in old["ledger"]]; tables = old.pop("tables_sha256")
print("report identical:", json.loads(json.dumps(new)) == old, "| blockers", new["blockers"], "| kept", {k: v["kept"] for k, v in new["results"].items()})
print("tables:", {p.name: hashlib.sha256(p.read_bytes()).hexdigest() == tables[p.name] for p in (r.counts.CELLS, r.counts.DESIGNS)})
n = bad = 0
for i, p in enumerate(pairs):
    if p: n += 1; bad += json.loads(json.dumps(r._compare_views(p, new["proposal"]["additions"], new["ledger"][i]))) != views[i]
print("view comparisons rerun:", n, "different:", bad)
print("decisions the shipped check refuses:", len(crossed), sorted(crossed))
