"""Own rule on the committed fixture, without the library. Argument: tree."""
import csv, gzip, json, sys
S = sys.argv[1] + "/tests/studies/"
views, records = json.load(gzip.open(S + "g14_views.json.gz"))
cells = {int(r["id"]): r for r in csv.DictReader(open(S + "g14_cells_v1.csv"))}
LIM = {2: (15, {"plan_rows": 448, "events": 432.61}), 3: (31, {"plan_rows": 348, "events": 164})}; keep = {}; low = {}
for r in records:
    ok = True
    for j in views[15]["reads"]:
        c = r["catalog"][j]; k = (c["plan"], c["visit"], c["unit"]); low[k] = min(low.get(k, (9e9, 0)), (c["units"], r["i"]))
        if c["columns"] / c["units"] <= .02 * (1 + 1e-9): continue
        if c["visit"] not in LIM or c["columns"] > LIM[c["visit"]][0] or c["units"] < LIM[c["visit"]][1][c["unit"]] * (1 - 1e-9): ok = False
    keep[r["i"]] = ok; assert int(cells[r["i"]]["amended"]) == ok
print(sum(keep.values()), [i for i, k in keep.items() if not k]); print(low)
