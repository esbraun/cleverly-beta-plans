"""Rounded copies of a score; calibrated replicate weights; a saved refit fit; LTMLE refits."""
import tempfile, os
import cleverly
from common import *  # noqa
from cleverly.data.replicates import ReplicateDesign as RD
import scores
rng = np.random.default_rng(100); n = 1200; s = rng.uniform(size=n)
cols = pd.DataFrame(scores._jk1(np.arange(n) % 40), columns=[f"r{j}" for j in range(40)])
for label, z in (("3 decimals", s.round(3)), ("4 decimals", s.round(4)), ("6 decimals", s.round(6)), ("7 decimals", s.round(7)), ("float32", s.astype("float32").astype(float))):
    for scale in ("difference", "log_ratio"):
        r = scores.assess(pd.concat([scores.frame(s, z=z), cols], axis=1), scale, weights="wt", replicates=RD(tuple(cols), "JK1"))
        print(label, scale, describe(r["risk_difference[S - Z]"]))
fr, rep = design(units(), "JK1")
for sd in (0.0, 0.05, 0.2):
    g = fr.copy(); noise = np.exp(sd * np.random.default_rng(1).normal(size=(len(g), 40)))
    c = [f"r{j}" for j in range(40)]; g[c] = g[c].to_numpy() * noise
    print("row noise in the multipliers", sd, describe(named(point(g, rep), "V")))
f2, r2 = design(units((6, 9, 12, 15)), "JK1"); f2["Z"] = (~f2["psu"].isin((0, 3, 6, 9, 12, 15))).astype(float)
res = point(f2, r2, msm=MSM.linear(modifiers=("V", "Z", "X")), estimands=["msm"], replicate_variance="refit")
k = [next(q for q in res.estimates if q.endswith(e)) for e in (":Z]", ":V]")]
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "a.pkl"); res.save(p); back = cleverly.load(p)
for q in (res, back): print("refit", describe(q.contrast(lambda t: t[1] - t[0], k)))
