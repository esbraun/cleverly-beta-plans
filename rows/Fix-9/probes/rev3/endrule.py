"""End-bin rule: second secant (rev 3 draft) against the nearest secant (self-consistent end bins)."""
import json, sys, glob, numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import rread, laws
TR = json.load(open("truth2.json"))
out = {}
# 1. random Dirichlet stress case of W3a
rng = np.random.default_rng(5)
e = np.sort(np.concatenate([[0, 10], rng.uniform(0, 10, 14)])); B = e.size - 1
occ = np.ones(B, bool); occ[[4, 9]] = False
p = rng.dirichlet(np.ones(B), size=6); p[0, 2] = 1e-12; p[1, 12] = 0.0; p /= p.sum(1, keepdims=True)
for end in ("second", "nearest"):
    K = rread.knots(p, e, occ, end=end); bm = rread.bin_masses(K)
    act = K["act"]
    rel = np.abs(np.log(np.where(act, bm, 1) / np.where(act, p, 1)))
    out[f"dirichlet_{end}"] = dict(max_abs_log_binmass_move=float(rel.max()), passes=int(K["passes"]))
# 2. cached learned fits on law G at 2,000 (v4 grid)
def rerr(law, P, e, a, w1, w2, end):
    occ = np.histogram(a, e)[0] > 0
    rt = laws.r0(law, a, w1, w2)
    rn = laws.ratio_from(law, lambda v: rread.rpoly(P, e, v, occ, end=end), a)
    return float(np.sqrt(np.mean((rn - rt) ** 2)) / TR[law][1])
for pat in sys.argv[1:]:
    res = {"second": [], "nearest": []}
    for f in sorted(glob.glob(f"cache/{pat}")):
        law = f.split("/")[-1].split("_")[1]
        z = np.load(f)
        for end in res:
            res[end].append(rerr(law, z["p"], z["e"], z["a"], z["w1"], z["w2"], end))
    for end, v in res.items():
        v = np.array(v)
        if v.size:
            out[f"{pat}|{end}"] = dict(k=int(v.size), med=round(float(np.median(v)), 4), max=round(float(v.max()), 3),
                                        over1=int((v > 1).sum()), over05=int((v > 0.5).sum()))
print(json.dumps(out))
