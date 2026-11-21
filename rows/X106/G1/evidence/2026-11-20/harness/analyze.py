"""python analyze.py FILE [mode] ; mode: mem FLOOR_BYTES | wall LIMIT | n1
Pairs read from FILE (both arms present, neither censored). Pilot pairs = first 5 by pair id
unless --all. Prints pilot n (count rule) and acceptance bound."""
import json, math, sys
from collections import defaultdict
from scipy import stats
f, mode = sys.argv[1], sys.argv[2]
arg = float(sys.argv[3]) if len(sys.argv) > 3 else None
recs = defaultdict(dict)
for line in open(f):
    r = json.loads(line)
    if r.get("censored") or r.get("error"):
        print("skip", r.get("pair"), r.get("arm"), "censored" if r.get("censored") else "error"); continue
    recs[r["pair"]].setdefault(r["arm"], []).append(r)
pairs = sorted(p for p in recs if len(recs[p]) == 2)
shas = {len({x["values_sha"] for arm in ("base", "cand") for x in recs[p][arm]}) == 1 for p in pairs}
def _median(xs):
    xs = sorted(xs); k = len(xs)
    return xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2
# A blocked file (drive_block.py, amendment 2.2) has several processes per arm and pair: each arm
# is reduced to the median of each measured quantity; a one-process arm is unchanged.
recs = {p: {arm: {**rs[0], **{key: _median([x[key] for x in rs]) for key in ("t_refute", "rss_refute_incr") if all(key in x for x in rs)}} for arm, rs in recs[p].items()} for p in recs}
print("pairs", len(pairs), "values bitwise on every pair:", shas == {True})
def summary(d):
    n = len(d); m = sum(d) / n; s = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1)) if n > 1 else float("nan")
    return n, m, s
def s80(s, n):  # upper 80% confidence bound of the SD
    return s * math.sqrt((n - 1) / stats.chi2.ppf(0.20, n - 1))
def count(m, s, n, margin):
    su = s80(s, n)
    for k in range(7, 1000):
        if stats.t.ppf(0.975, k - 1) * su / math.sqrt(k) <= margin / 2:
            return k
if mode == "mem":
    d = [recs[p]["base"]["rss_refute_incr"] - recs[p]["cand"]["rss_refute_incr"] for p in pairs]
    n, m, s = summary(d)
    print(f"reduction mean {m/1e6:.1f} MB sd {s/1e6:.2f} MB floor {arg/1e6:.1f} MB")
    print("count rule n:", count(m, s, n, m - arg) if m > arg else "REVISE (mean at or below floor)")
    lo = m - stats.t.ppf(0.975, n - 1) * s / math.sqrt(n)
    print(f"lower 95% bound {lo/1e6:.1f} MB ->", "PASS" if lo >= arg else "FAIL")
elif mode == "wall":
    d = [math.log(recs[p]["cand"]["t_refute"] / recs[p]["base"]["t_refute"]) for p in pairs]
    n, m, s = summary(d)
    hi = m + stats.t.ppf(0.975, n - 1) * s / math.sqrt(n)
    print(f"ratio {math.exp(m):.4f} upper95 {math.exp(hi):.4f} limit {arg} ->", "PASS" if math.exp(hi) <= arg else "FAIL")
    print("count rule n:", count(m, s, n, math.log(arg) - m) if m < math.log(arg) else "REVISE")
elif mode == "n1":
    for key, lim, floor in (("t_refute", 1.10, 0.05), ("rss_refute_incr", 1.05, 20 * 2**20)):
        b = [recs[p]["base"][key] for p in pairs]; c = [recs[p]["cand"][key] for p in pairs]
        mb, mc = sum(b) / len(b), sum(c) / len(c)
        print(key, f"base {mb:.4g} cand {mc:.4g} ratio {mc/mb:.3f}", "PASS" if (mc <= lim * mb or mc - mb <= floor) else "CHECK")
