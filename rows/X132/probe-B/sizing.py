"""Size the declared groups by Part A's rule from the pilot counts (development)."""
import json, math, sys, functools
sys.path.insert(0, ".")
from tests.studies import inverse_weight_calibration_longitudinal as S

pilot = {k: tuple(v) for k, v in json.load(open(sys.argv[1])).items()}
LADDERS = {g: [1_000] + [1_200 + S.SIZING_STEP * i for i in range(0, 80)] for g in S.GROUPS}
for g in ("T-LB0", "T-LB3"):
    LADDERS[g] = list(range(20_000, 80_001, 2_000))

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
        cost = (LADDERS[g][i + 1] - LADDERS[g][i]) * float(sys.argv[2] if False else 1) * {"oracle": 1.5, "tail": 1.5, "fit": 6, "balance": 30}[S.GROUPS[g].kind]
        if best is None or gain / cost > best[0]:
            best = (gain / cost, g)
    if best is None or best[0] <= 0:
        print("cannot reach"); break
    index[best[1]] += 1
print("product %.4f" % math.exp(total))
for g, i in index.items():
    print("  %-12s %6d  log %.4f" % (g, LADDERS[g][i], group_log(g, LADDERS[g][i])))
