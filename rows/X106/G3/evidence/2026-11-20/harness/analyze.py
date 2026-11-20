"""Ratio checkpoint/plain, paired: python analyze.py FILE [BOUND]. Plan 2.2: upper 95% <= BOUND."""
import json, math, sys
from collections import defaultdict
from scipy import stats
f = sys.argv[1]; bound = float(sys.argv[2]) if len(sys.argv) > 2 else 1.05
recs = defaultdict(dict)
for line in open(f):
    r = json.loads(line)
    if r.get("error"):
        print("skip", r.get("pair"), r.get("arm"), r["error"][-300:]); continue
    recs[r["pair"]][r["arm"]] = r
pairs = sorted(p for p in recs if len(recs[p]) == 2)
print("pairs", len(pairs), "values bitwise:", all(recs[p]["plain"]["values_sha"] == recs[p]["checkpoint"]["values_sha"] for p in pairs))
d = [math.log(recs[p]["checkpoint"]["t_refute"] / recs[p]["plain"]["t_refute"]) for p in pairs]
n = len(d); m = sum(d)/n; s = math.sqrt(sum((x-m)**2 for x in d)/(n-1))
q = stats.t.ppf(0.975, n-1)
upper = math.exp(m + q*s/math.sqrt(n))
print(f"ratio {math.exp(m):.4f} lower95 {math.exp(m - q*s/math.sqrt(n)):.4f} upper95 {upper:.4f} bound {bound} {'PASS' if upper <= bound else 'FAIL'}")
print("plain", [round(recs[p]["plain"]["t_refute"],2) for p in pairs], "checkpoint", [round(recs[p]["checkpoint"]["t_refute"],2) for p in pairs])
