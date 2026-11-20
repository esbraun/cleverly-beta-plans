import json, math, sys
from collections import defaultdict
from scipy import stats
f = sys.argv[1]; floor = float(sys.argv[2]) if len(sys.argv) > 2 else None
recs = defaultdict(dict)
for line in open(f):
    r = json.loads(line)
    if r.get("censored") or r.get("error"):
        print("skip", r.get("pair"), r.get("arm"), r.get("error", "")[-300:]); continue
    recs[r["pair"]][r["arm"]] = r
pairs = sorted(p for p in recs if len(recs[p]) == 2)
print("pairs", len(pairs), "values bitwise:", all(recs[p]["base"]["values_sha"] == recs[p]["cand"]["values_sha"] for p in pairs))
d = [math.log(recs[p]["base"]["t_refute"] / recs[p]["cand"]["t_refute"]) for p in pairs]
n = len(d); m = sum(d)/n; s = math.sqrt(sum((x-m)**2 for x in d)/(n-1))
q = stats.t.ppf(0.975, n-1)
print(f"speedup {math.exp(m):.3f} lower95 {math.exp(m - q*s/math.sqrt(n)):.3f} upper95 {math.exp(m + q*s/math.sqrt(n)):.3f}")
print("base", [round(recs[p]["base"]["t_refute"],1) for p in pairs], "cand", [round(recs[p]["cand"]["t_refute"],1) for p in pairs])
if floor:
    su = s*math.sqrt((n-1)/stats.chi2.ppf(0.20, n-1)); margin = m - math.log(floor)
    for k in range(7, 1000):
        if stats.t.ppf(0.975, k-1)*su/math.sqrt(k) <= margin/2: print("count rule n", k); break
