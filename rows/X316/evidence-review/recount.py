"""Recount the visit-3 2-minus-0 labels from the raw head captures of the width census.

usage: recount.py <width-census directory>
"""
import collections, glob, gzip, json, sys

TOL, LIMIT = 1e-9, 0.02
root = sys.argv[1]
FROZEN = {("plan_rows", 2): (15, 448.0), ("events", 2): (15, 432.61),
          ("plan_rows", 3): (23, 348.0), ("events", 3): (23, 164.0)}
AMENDED = dict(FROZEN) | {("plan_rows", 3): (31, 348.0), ("events", 3): (31, 164.0)}
NAIVE = {k: (c, 0.0) for k, (c, _) in AMENDED.items()}

rows = {}
for path in glob.glob(f"{root}/shard-head-*/*.json.gz"):
    v = json.load(gzip.open(path))["value"]
    rows[v["index"]] = v
assert sorted(rows) == list(range(1600))

def reads(v, arms, horizon=3):
    out = [c for c in v["capture"]["catalog"] if c["plan"] in arms and c["horizon"] == horizon]
    assert len(out) == 2 * 3 * len(arms) and all(c["fitted_horizon"] == horizon for c in out)
    # the catalog against the separately recorded nodes
    nodes = {(n["plan"], n["visit"]): n for n in v["capture"]["nodes"] if n["horizon"] == horizon}
    for c in out:
        other = nodes[c["plan"], c["visit"]][{"plan_rows": "plan_rows", "events": "events"}[c["unit"]]]
        assert abs(c["units"] - other) <= 1e-9 * other
    return out

def opened(v, caps, arms=(0, 2)):
    bad = []
    for c in reads(v, arms):
        if c["columns"] / c["units"] <= LIMIT * (1 + TOL):
            continue
        cols, units = caps[c["unit"], c["visit"]] if (c["unit"], c["visit"]) in caps else (0, 1e99)
        if c["columns"] <= cols and c["units"] >= units * (1 - TOL) and (c["unit"] != "events" or c["units"] >= 4 * c["columns"]):
            continue
        bad.append((c["plan"], c["visit"], c["unit"], c["units"]))
    return bad

print("columns by visit", collections.Counter((c["visit"], c["columns"]) for v in rows.values() for c in reads(v, (0, 2))))
for name, caps in (("frozen", FROZEN), ("amended", AMENDED), ("31 columns, no minimum at visit 3 or 2", NAIVE)):
    lost = {i: opened(v, caps) for i, v in rows.items() if opened(v, caps)}
    print(name, "kept", 1600 - len(lost), "lost", len(lost), dict(sorted(lost.items())) if len(lost) < 20 else "")
only3 = {i for i, v in rows.items() if any(b[1] == 3 for b in opened(v, AMENDED))}
print("lost at visit 3", sorted(only3))
for arm in (0, 2, 1):
    for unit in ("plan_rows", "events"):
        s = sorted((c["units"], i) for i, v in rows.items() for c in reads(v, (arm,)) if c["visit"] == 3 and c["unit"] == unit)
        print("arm", arm, unit, "five smallest", s[:5], "largest", s[-1])
# joint
pairs = [(i, {c["unit"]: c["units"] for c in reads(v, (2,)) if c["visit"] == 3}) for i, v in rows.items()]
print("ID 90, 580, 305, 986, 124, 1364:", {i: p for i, p in pairs if i in (90, 580, 305, 986, 124, 1364)})
kept = [(i, p) for i, p in pairs if i not in {*[j for j, v in rows.items() if opened(v, AMENDED)]}]
print("kept fits with rows<=360 and events<=180:", [(i, p) for i, p in kept if p["plan_rows"] <= 360 and p["events"] <= 180])
print("smallest rows and events among kept", min(p["plan_rows"] for _, p in kept), min(p["events"] for _, p in kept))
# coverage by region
cov = lambda ids: (len(ids), sum(rows[i]["capture"]["row"]["covered"] for i in ids))
print("covered in the head capture, all", cov(list(rows)), "kept", cov([i for i, _ in kept]))
low = sorted(kept, key=lambda t: t[1]["events"])
print("covered in the head capture, kept, lowest fifth of arm-2 events", cov([i for i, _ in low[:320]]), "lowest hundred", cov([i for i, _ in low[:100]]))
low = sorted(kept, key=lambda t: t[1]["plan_rows"])
print("covered in the head capture, kept, lowest fifth of arm-2 rows", cov([i for i, _ in low[:320]]))
