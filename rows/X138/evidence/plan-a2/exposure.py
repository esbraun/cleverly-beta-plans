from replay import single, grid, factor, Counter, median
from collections import defaultdict

engine = [r for r in single if r["kind"] == "engine"]
print("engine slots with unpriced pair", len(engine))
for d in engine:
    print(d["design"], d["member"], round(d["cpu_s"], 4), round(d["attempt4_ratio"], 4))
print(
    "binary ATE share using calibration-result rounded seconds",
    26.9 / (26.9 + 5.5 + 3.2),
)
cells = defaultdict(list)
for r in grid:
    if not r["filler"] and r["threads"] == 1:
        cells[r["cell"]].append(r["cpu_s"])
print("repeat structure", Counter((k.split("|")[2], len(v)) for k, v in cells.items()))
for k, v in cells.items():
    if ("random_forest" in k and "|mid|" in k) or (
        "lasso|regression" in k and "|lrb|" in k
    ):
        print(k, median(v))
