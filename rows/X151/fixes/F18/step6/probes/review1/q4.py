"""Design review 1, question 4: rule 1' and rule 3' (a) on the ATT under alternative inputs."""
import json, math, zlib
import numpy as np
from scipy import stats
from tests.studies import sparse_arm_support as s

SP = "/tmp/claude-0/-home-user/76f3f2f1-6110-5911-af2d-25adcda02568/scratchpad"
alt = json.load(open(f"{SP}/rev6/devatt.json"))
held = s.inputs()["att_rule1"]
D = 200_000

def pool(*srcs):
    out = {}
    for c in s.ATT_POOL:
        out[c] = {"N": sum(x[c]["N"] for x in srcs), "bands": {}}
        for b, _l, _h in s.ATT_RULE1_BANDS:
            out[c]["bands"][b] = {k: sum(x[c]["bands"][b][k] for x in srcs) for k in ("n", "x")}
    return out

def rule1(reading, scale=1.0, holm_true=True, fixed=None):
    rng = np.random.default_rng([s.POWER_SEED, zlib.crc32(b"att_rule1")])
    pv = []
    for cell in sorted(s.ATT_POOL):
        r = reading[cell]
        for band, _l, _h in s.ATT_RULE1_BANDS:
            d = r["bands"][band]
            n = round(d["n"] * s.ATT_POOL[cell] * scale / r["N"])
            if n < s.ATT_RULE1_MIN:
                continue
            if fixed is not None and (cell, band) in fixed:
                p = np.full(D, fixed[(cell, band)])
            elif fixed is not None and "plugin" in fixed:
                p = np.full(D, d["x"] / d["n"])
            else:
                p = rng.beta(d["x"] + 0.5, d["n"] - d["x"] + 0.5, size=D)
            x = rng.binomial(n, p)
            pv.append(stats.binom.cdf(x, n, s.ATT_RULE1_NULL))
    P = np.sort(np.asarray(pv), axis=0)
    m = P.shape[0]
    if holm_true:
        return float(np.mean(P[0] > s.ATT_RULE1_ALPHA / m)), m
    steps = s.ATT_RULE1_ALPHA / (m - np.arange(m))[:, None]
    return float(np.mean(np.all(steps < P, axis=0))), m

srcs = {"held": held, "dev": alt["dev"]["att_rule1"], "dev+held": pool(held, alt["dev"]["att_rule1"])}
print("rule 1' predictive (code's all-steps form / true Holm), m tested bands")
for name, r in srcs.items():
    for sc in (1, 2, 5):
        print(f"  {name:9s} R x{sc}: code {rule1(r, sc, False)[0]:.3f}  holm {rule1(r, sc, True)[0]:.3f}  m {rule1(r, sc)[1]}")
print("rule 1' plug-in (points as truth), held:", rule1(held, 1, True, {"plugin": 1}))
print("rule 1' plug-in, dev+held:", rule1(srcs["dev+held"], 1, True, {"plugin": 1}))
print("rule 1' with L0.01_noid [F,2F) fixed at p, others predictive (held), R x1 / x2 / x5")
for p in (0.95, 0.94, 0.935, 0.93, 0.927, 0.92, 0.917, 0.91, 0.90):
    print("  ", p, [round(rule1(held, sc, True, {("L0.01_noid", "[F,2F)"): p})[0], 3) for sc in (1, 2, 5)])
# the L0.01_noid band: readings and z
for name, (x, n) in {"D7 (pre-R1s)": (611, 642), "dev": (135, 144), "held": (132, 144), "dev+held": (267, 288), "D7+dev+held": (878, 930)}.items():
    p = x / n; se = math.sqrt(p * (1 - p) / n)
    print(f"  L0.01_noid [F,2F) {name}: {x}/{n} = {p:.4f} se {se:.4f}  z vs .95 {(p-.95)/se:+.2f}  vs .935 {(p-.935)/se:+.2f}  CP99 {s.cp(x, n)[0]:.3f}-{s.cp(x, n)[1]:.3f}")
# all E1 [F,2F) bands pooled
for name, r in srcs.items():
    x = sum(r[c]["bands"]["[F,2F)"]["x"] for c in r); n = sum(r[c]["bands"]["[F,2F)"]["n"] for c in r)
    print(f"  E1 [F,2F) pooled {name}: {x}/{n} = {x/n:.4f}")
# heterogeneity of the L0.01 band across D7, dev, held
tab = np.array([[611, 31], [135, 9], [132, 12]])
print("  chi2 D7/dev/held", stats.chi2_contingency(tab)[:2])
tab = np.array([[135, 9], [132, 12]]); print("  fisher dev vs held", stats.fisher_exact(tab))

# rule 3' (a) on the ATT
def rule3a(shares, Rs=None, est="att"):
    Rs = Rs or {c: s.BY_NAME[c].R for c in s.RULE3_CELLS}
    rng = np.random.default_rng([s.POWER_SEED, zlib.crc32(est.encode())])
    sh = {}
    for c in s.RULE3_CELLS:
        d = shares[c][est]
        p = rng.beta(d["x"] + 0.5, d["N"] - d["x"] + 0.5, size=D)
        sh[c] = rng.binomial(Rs[c], p) / Rs[c] if Rs[c] else p
    law = ((sh["iid_equal100"] + sh["iid_equal100_noid"]) / 2 + sh["ct_equal100"]) / 2
    return float(np.mean(law >= s.RULE3_SHARE))
hs = s.inputs()["rule3"]["shares"]; ds = alt["dev"]["shares"]
pooled = {c: {e: {k: hs[c][e][k] + ds[c][e][k] for k in ("N", "x")} for e in hs[c]} for c in hs}
inf = {c: 0 for c in s.RULE3_CELLS}
big = {c: 4 * s.BY_NAME[c].R for c in s.RULE3_CELLS}
def law_pt(sh, e="att"):
    f = {c: sh[c][e]["x"] / sh[c][e]["N"] for c in sh}
    return ((f["iid_equal100"] + f["iid_equal100_noid"]) / 2 + f["ct_equal100"]) / 2
for name, sh in (("held", hs), ("dev", ds), ("dev+held", pooled)):
    print(f"rule3a att {name}: law {law_pt(sh):.4f}  at R {rule3a(sh):.3f}  at 4R {rule3a(sh, big):.3f}  R->inf {rule3a(sh, inf):.3f}")
