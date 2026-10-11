"""S1 control and positive-arm limits: mean over draws at n=8k (<1 GB). Not committed."""
import json, sys, time, warnings
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
import numpy as np
from tests.studies import policy_point_mtp_properties as p, canonical_policy_point_mtp as s
n, draws = int(sys.argv[1]), int(sys.argv[2])
sd = {"x1.25": p.EFFICIENCY_SD["x1_25"], "piecewise": p.EFFICIENCY_SD["piecewise"], "halve below 3": p.EFFICIENCY_SD["halve"]}
arms = (("halve below 3", "density_correct", False), ("halve below 3", "density_correct", True),
        ("x1.25", "both_wrong", False), ("x1.25", "density_correct", False), ("piecewise", "density_correct", False))
est = {a: [] for a in arms}
t = time.time()
for d in range(draws):
    f = s.sample(n, 20261051 + d)
    for lab, cfg, drop in arms:
        with p._inverse_dropped(drop):
            r = s.fit(f, configuration=cfg, chosen=p._pair(lab))
        est[(lab, cfg, drop)].append(r[f"ate_policy[{lab} vs natural course]"].psi)
    print("draw", d, time.time() - t, flush=True)
for (lab, cfg, drop), v in est.items():
    name = f"ate_policy[{lab} vs natural course]"
    bias = np.mean(v) - s.TRUTH[name]
    scale = sd[lab] / np.sqrt(2000)
    mc = np.std(v, ddof=1) / np.sqrt(len(v)) / scale
    print(json.dumps({"arm": [lab, cfg, drop], "standardized_bias_at_2000": bias / scale, "mc_se": mc}), flush=True)
