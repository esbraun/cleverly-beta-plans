"""R5: family-wise error rate of step-down max-T under the global null, in the measured
envelope (n = 4,000, binary outcome, LogisticRegression nuisances, in sample, three binary
candidates confounded by W), and a witness configuration that the support key cannot tell
apart from it (both nuisances LogisticRegression(C=1e-4)).

Usage: python p03_fwer.py [R]   (default 200; k=3 MC limit printed)
"""
import sys
import warnings
from multiprocessing import Pool

import numpy as np
from sklearn.linear_model import LogisticRegression

R = int(sys.argv[1]) if len(sys.argv) > 1 else 200


def one(args):
    rep, cfg = args
    warnings.filterwarnings("ignore")
    from cleverly.estimators import TMLE
    from cleverly.exposure_ranking import rank_exposures
    from _common import exposures_frame
    f = exposures_frame(n=4000, m=3, seed=10_000 + rep, effects=[0, 0, 0])
    f["Y"] = (f["Y"] > 0).astype(int)
    C = 1e-4 if cfg == "witness" else 1.0
    est = TMLE(outcome_learner=LogisticRegression(C=C, max_iter=2000),
               treatment_learner=LogisticRegression(C=C, max_iter=2000),
               cross_fit=False, random_state=rep)
    out = {}
    for adj in ("max_t", "bh"):
        r = rank_exposures(f, outcome="Y", candidates=["X0", "X1", "X2"], covariates=["W1", "W2"],
                           estimator=est, adjustment=adj, multiplier_seed=rep, keep_fits=False)
        out[adj] = (min(e.adjusted_pvalue for e in r), r.adjustment_support.label)
    raw = min(e.estimate.pvalue for e in r)
    return out["max_t"][0] < 0.05, out["bh"][0] < 0.05, raw < 0.05, out["max_t"][1]


if __name__ == "__main__":
    lim = 3 * np.sqrt(0.05 * 0.95 / R)
    with Pool(3) as pool:
        for cfg in ("measured", "witness"):
            res = pool.map(one, [(r, cfg) for r in range(R)])
            a = np.array([x[:3] for x in res], float)
            labels = sorted({x[3] for x in res})
            print(f"{cfg}: R={R} FWER max-T {a[:,0].mean():.3f}  BH {a[:,1].mean():.3f}  "
                  f"unadjusted {a[:,2].mean():.3f}  (0.05 +- {lim:.3f})  max-T label {labels}")
