"""What a fresh pilot of F draws per E1 / rule 3' cell would do to the two ATT forecasts."""
import json, zlib
import numpy as np
from scipy import stats
from tests.studies import sparse_arm_support as s
SP = "/tmp/claude-0/-home-user/76f3f2f1-6110-5911-af2d-25adcda02568/scratchpad"
alt = json.load(open(f"{SP}/rev6/devatt.json"))
held = s.inputs()["att_rule1"]; dev = alt["dev"]["att_rule1"]
D = 20_000; m = 20; thr = s.ATT_RULE1_ALPHA / m
bands = [(c, b) for c in sorted(s.ATT_POOL) for b, _l, _h in s.ATT_RULE1_BANDS
         if round(held[c]["bands"][b]["n"] * s.ATT_POOL[c] / 600) >= s.ATT_RULE1_MIN]
def pred1(inp, rng):
    pv = []
    for c, b in bands:
        x, n, N = inp[(c, b)]
        nr = round(n * s.ATT_POOL[c] / N)
        p = rng.beta(x + .5, n - x + .5, D)
        pv.append(stats.binom.cdf(rng.binomial(nr, p), nr, .935))
    return float(np.mean(np.min(pv, axis=0) > thr))
def sim(truth_src, F, sims=150, seed=7):
    rng = np.random.default_rng(seed); out = []
    for _ in range(sims):
        inp = {}
        for c, b in bands:
            h, d_ = held[c]["bands"][b], dev[c]["bands"][b]
            share = (h["n"] + d_["n"]) / 1200
            if truth_src == "pooled": pt = (h["x"] + d_["x"]) / (h["n"] + d_["n"])
            elif truth_src == "held": pt = h["x"] / h["n"]
            else: pt = truth_src.get((c, b), (h["x"] + d_["x"]) / (h["n"] + d_["n"]))
            nf = rng.binomial(F, share); xf = rng.binomial(nf, pt)
            inp[(c, b)] = (h["x"] + xf, h["n"] + nf, 600 + F)
        out.append(pred1(inp, rng))
    out = np.array(out)
    return out.mean(), np.quantile(out, [.1, .5, .9]), np.mean(out >= .9)
for F in (1200, 2400):
    for t in ("pooled", "held", {("L0.01_noid", "[F,2F)"): 0.917}):
        mu, q, p90 = sim(t, F)
        print(f"rule1 fresh {F}/cell, truth {t if isinstance(t,str) else 'pooled but L0.01 [F,2F)=0.917'}: mean pred {mu:.3f} q10/50/90 {np.round(q,3)} P(pred>=.9) {p90:.2f}")
# rule 3'(a) att
hs = s.inputs()["rule3"]["shares"]; ds = alt["dev"]["shares"]
Rs = {c: s.BY_NAME[c].R for c in s.RULE3_CELLS}
def pred3(sh, rng):
    law = 0
    v = {}
    for c in s.RULE3_CELLS:
        x, N = sh[c]
        p = rng.beta(x + .5, N - x + .5, D); v[c] = rng.binomial(Rs[c], p) / Rs[c]
    law = ((v["iid_equal100"] + v["iid_equal100_noid"]) / 2 + v["ct_equal100"]) / 2
    return float(np.mean(law >= .99))
for F in (1200, 2400):
    for t in ("pooled", "held"):
        rng = np.random.default_rng(3); out = []
        for _ in range(300):
            sh = {}
            for c in s.RULE3_CELLS:
                h, d_ = hs[c]["att"], ds[c]["att"]
                pt = (h["x"] + d_["x"]) / 1200 if t == "pooled" else h["x"] / 600
                sh[c] = (h["x"] + rng.binomial(F, pt), 600 + F)
            out.append(pred3(sh, rng))
        out = np.array(out)
        print(f"rule3a fresh {F}/cell truth {t}: mean {out.mean():.3f} q10/50/90 {np.round(np.quantile(out,[.1,.5,.9]),3)} P(>=.9) {np.mean(out>=.9):.2f}")
