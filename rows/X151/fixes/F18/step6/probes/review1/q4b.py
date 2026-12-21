import json, math, zlib
import numpy as np
from scipy import stats
from tests.studies import sparse_arm_support as s
SP = "/tmp/claude-0/-home-user/76f3f2f1-6110-5911-af2d-25adcda02568/scratchpad"
alt = json.load(open(f"{SP}/rev6/devatt.json"))
held = s.inputs()["att_rule1"]; dev = alt["dev"]["att_rule1"]
D = 200_000; m = 20; thr = s.ATT_RULE1_ALPHA / m
rng = np.random.default_rng(1)
print("per band: run n, held x/n, dev x/n, P(reject alone) held-pred / dev-pred / pooled-pred / plug-in(pooled point)")
for cell in sorted(s.ATT_POOL):
    for band, _l, _h in s.ATT_RULE1_BANDS:
        h, d_ = held[cell]["bands"][band], dev[cell]["bands"][band]
        n = round(h["n"] * s.ATT_POOL[cell] / 600)
        if n < s.ATT_RULE1_MIN: continue
        out = []
        for x0, n0 in ((h["x"], h["n"]), (d_["x"], d_["n"]), (h["x"] + d_["x"], h["n"] + d_["n"])):
            p = rng.beta(x0 + .5, n0 - x0 + .5, D)
            out.append(np.mean(stats.binom.cdf(rng.binomial(n, p), n, .935) <= thr))
        pp = (h["x"] + d_["x"]) / (h["n"] + d_["n"])
        out.append(np.mean(stats.binom.cdf(rng.binomial(n, np.full(D, pp)), n, .935) <= thr))
        # critical coverage: largest x with cdf <= thr
        xc = int(stats.binom.ppf(thr, n, .935)); 
        while stats.binom.cdf(xc, n, .935) > thr: xc -= 1
        print(f"{cell:16s} {band:9s} n {n:5d} crit cov {xc/n:.4f} held {h['x']}/{h['n']}={h['x']/max(h['n'],1):.3f} dev {d_['x']}/{d_['n']}={d_['x']/max(d_['n'],1):.3f}  " + " ".join(f"{v:.3f}" for v in out))
