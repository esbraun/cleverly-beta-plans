"""Review 9: pool the 1,500 fresh S n = 2000 paired draws of paired_fit.py into route_state_pooled.json's
S rows (both arms; inverse-variance for the SE ratio with bootstrap SDs, counts for coverage), print
the pooled S rows, and write review9_state.json for screen_recompute.py.
Usage: PYTHONPATH=/home/user/x5r9:../plan python pool_state.py S2000.jsonl"""
import json
import sys

import numpy as np

import paired_read as pr

recs = [json.loads(x) for x in open(sys.argv[1]) if x.strip()]
st = json.load(open("../route/route_state_pooled.json"))
rng = np.random.default_rng(5)
R = len(recs)
idx = [rng.integers(0, R, R) for _ in range(1000)]
for arm in ("study", "param"):
    S = pr.series("S", 2000, recs, arm)
    for row in st[arm]:
        if row[0] != "S":
            continue
        e, s, t, eff = S[row[1]]
        ratio = s.mean() / e.std(ddof=1)
        sd = np.std([s[k].mean() / e[k].std(ddof=1) for k in idx])
        cov = float(np.mean(np.abs(e - t) <= 1.96 * s))
        so = row[4] * np.sqrt(4000 / row[5])  # route SD at its own draws
        w1, w2 = 1 / so ** 2, 1 / sd ** 2
        se = (w1 * row[2] + w2 * ratio) / (w1 + w2)
        nn = row[5] + R
        cv = (row[5] * row[3] + R * cov) / nn
        sd4 = np.sqrt(1 / (w1 + w2)) * np.sqrt(nn / 4000)
        print(f"{arm:5s} S {row[1]:8s} route {row[2]:.3f}/{row[3]:.3f} ({row[5]})  review9 {ratio:.3f}/{cov:.3f} ({R}, SD {sd:.3f})  pooled {se:.3f}/{cv:.3f} ({nn})")
        row[2], row[3], row[4], row[5] = float(se), float(cv), float(sd4), nn
json.dump(st, open("review9_state.json", "w"), indent=1)
