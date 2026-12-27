"""Rebuild the eight set-aside fits and the four minima, and check stated text differences.

usage: tail_and_text.py <width-census directory>
"""
import glob, gzip, json, math, sys

root = sys.argv[1]
rows = {}
for path in glob.glob(f"{root}/shard-head-*/*.json.gz"):
    v = json.load(gzip.open(path))["value"]
    rows[v["index"]] = v["capture"]
groups = [("events", 2), ("events", 3), ("plan_rows", 2), ("plan_rows", 3)]
low = {i: {g: min((c["units"] for c in v["catalog"] if c["plan"] in (0, 2) and c["horizon"] == 3
                   and (c["unit"], c["visit"]) == g and c["columns"] / c["units"] > .02 * (1 + 1e-9)), default=math.inf)
           for g in groups} for i, v in sorted(rows.items())}
rank = {i: math.inf for i in low}
for g in groups:
    for k, i in enumerate(sorted(low, key=lambda i: (low[i][g], i))):
        rank[i] = min(rank[i], k)
for drop in (0, 7, 8, 9):
    out = sorted(low, key=lambda i: (rank[i], i))[:drop]
    print("set aside", drop, sorted(out), {g: math.floor(100 * min(v[g] for i, v in low.items() if i not in out)) / 100 for g in groups})

ledger = json.load(open(f"{root}/meta/report.json"))["ledger"]
name = "ate_regimen[arm2 vs arm0 @ t=3]"
diff = {}
for row in ledger:
    for c in row["views"]["changes"]:
        if c["name"] == name and c["component"] is None and not c["reverse_projection"] and c["phase"] == "report":
            if c["base"]["reason"] != c["proposal"]["reason"]:
                diff[row["index"]] = (c["base"]["open"] == c["proposal"]["open"], c["base"]["label"], c["proposal"]["label"])
print("base to proposal reason differs", diff)
ties = [i for i, v in rows.items() if len({c["units"] for c in v["catalog"] if c["plan"] in (0, 2) and c["horizon"] == 3 and c["visit"] == 3 and c["unit"] == "events"}) == 1]
print("equal terminal event units in both arms", ties)
print("views checked per fit", {row["views"]["checked"] for row in ledger})
