"""Size the declared groups by Part A's rule from the pilot counts (development)."""
import json, math, sys, functools
sys.path.insert(0, ".")
from tests.studies import inverse_weight_calibration_longitudinal as S

pilot = {k: tuple(v) for k, v in json.load(open(sys.argv[1])).items()}
LADDERS = {g: [1_000] + [1_200 + S.SIZING_STEP * i for i in range(0, 80)] for g in S.GROUPS}
for g in ("T-LB0", "T-LB3"):
    LADDERS[g] = list(range(20_000, 80_001, 2_000))

SECONDS = {'B-LB0':39.8,'B-LB1':38.2,'B-LB3':41.6,'B-LBC':0.08,'B-F-LB0':40.0,'D-IPSI':5.15,'D-LB1':2.23,'D-LB1-4000':4.58,'D-LB4':3.75,'D-LB5':2.46,'F-IPSI':2.67,'F-LB0':9.14,'F-LB5c':4.13,'O-IPSI':1.17,'O-LB0':1.33,'O-LB3':1.29,'O-LB3s':1.36,'O-LB5':1.15,'O-LB6':2.26,'O-LBC':0.16,'O-LB5c':3.0,'T-LB0':1.62,'T-LB3':1.55}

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
        cost = (LADDERS[g][i + 1] - LADDERS[g][i]) * SECONDS[g]
        if best is None or gain / cost > best[0]:
            best = (gain / cost, g)
    if best is None or best[0] <= 0:
        print("cannot reach"); break
    index[best[1]] += 1
print("product %.4f" % math.exp(total))
for g, i in index.items():
    print("  %-12s %6d  log %.4f" % (g, LADDERS[g][i], group_log(g, LADDERS[g][i])))
