import warnings; warnings.simplefilter("ignore")
import numpy as np
from tests.studies import few_cluster_floor_tmle as src
f = src.draw("equal10", 8, 5)
rng = np.random.default_rng(1)
f["A"] = np.concatenate([rng.permutation([1.0]*5 + [0.0]*5) for _ in range(8)])
f["g1"] = 0.5; f["g0"] = 0.5
for fit in ("tmle_fold_evaluated_known", "tmle_fold_evaluated_estimated"):
    try:
        r = src.point_result(fit, f, 8, estimands=("att", "atc", "ate"))
        print(fit, {k: v.inference for k, v in r.estimates.items()})
    except Exception as e: print(fit, "REFUSED", str(e)[:200])
