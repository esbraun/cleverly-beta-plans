"""Size the declared Part C groups by Part A's rule from the pilot counts (development)."""
import json, math, sys, functools, glob
import pandas as pd
sys.path.insert(0, ".")
from tests.studies import inverse_weight_calibration_families as S
pilot = {k: tuple(v) for k, v in json.load(open(sys.argv[1])).items()}
seconds = json.load(open(sys.argv[2]))
cap = int(sys.argv[3]) if len(sys.argv) > 3 else 40_000
LADDERS = {g: [1_000] + [1_200 + S.SIZING_STEP * i for i in range(0, cap // 400)] for g in S.GROUPS}
@functools.lru_cache(maxsize=None)
def group_log(g, r):
    total = 0.0
    for c in S.cells_of(g):
        if c.gated:
            k, n, _ = pilot[c.name]
            total += math.log(max(S.sizing_pass_probability(c, k, n, r), 1e-300))
    return total
def gated(g):
    return any(c.gated for c in S.cells_of(g))
index = {g: 0 for g in S.GROUPS if gated(g)}
while True:
    total = sum(group_log(g, LADDERS[g][i]) for g, i in index.items())
    if total >= math.log(S.FAMILY_PASS):
        break
    best = None
    for g, i in index.items():
        if i + 1 >= len(LADDERS[g]): continue
        gain = group_log(g, LADDERS[g][i + 1]) - group_log(g, LADDERS[g][i])
        cost = (LADDERS[g][i + 1] - LADDERS[g][i]) * seconds[g]
        if best is None or gain / cost > best[0]:
            best = (gain / cost, g)
    if best is None or best[0] <= 0:
        print("cannot reach"); break
    index[best[1]] += 1
print("product %.4f" % math.exp(total))
cpu = 0
for g, i in index.items():
    r = LADDERS[g][i]; cpu += r * seconds[g]
    print("  %-12s %6d  log %.4f  cpu-h %.1f" % (g, r, group_log(g, r), r * seconds[g] / 3600))
print("gated cpu-h %.1f" % (cpu / 3600))
