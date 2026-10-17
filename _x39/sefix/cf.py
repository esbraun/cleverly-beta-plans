"""Cross-fitted arms on the S2 band law (seeds of the band pilot): cleverly LTMLE and SDR with
n_folds = 5 (and SDR in sample), plans low and high; the package SE and the fold-honest SE
sigma^2 = sum_v (n_v / n) var_v(D) of the stitched curve.

Usage: python cf.py START STOP OUT
"""
import glob
import json
import math
import sys
import time
import warnings

import numpy as np

sys.path[:0] = ["/home/claude/x39-head-wt/src", "/home/claude/x39-head-wt"]
from tests import discrete_law_longitudinal_horizon as law_  # noqa: E402
from tests import long_horizon_design as D  # noqa: E402
from tests.studies import long_horizon_common as common  # noqa: E402

config, plans, n = D.band_config("S2")
recs = []
for f in sorted(glob.glob("/home/claude/cleverly-beta-plans/_x39/banddiag/fit_S2_64000_*.jsonl")):
    recs += [json.loads(x) for x in open(f)]
seeds = {r["replicate"]: r["seed"] for r in recs}
PL = ("low", "high")
NAMES = ["ey_regimen[low]", "ey_regimen[high]", "ate_regimen[high vs low]"]
truth = {"ey_regimen[low]": law_.truth(5, 3, "low", config.law), "ey_regimen[high]": law_.truth(5, 3, "high", config.law)}
truth["ate_regimen[high vs low]"] = truth["ey_regimen[high]"] - truth["ey_regimen[low]"]
ARMS = (("LTMLE", 5), ("SDR", 5), ("SDR", 1))


def main(start, stop, out):
    with open(out, "a") as fh:
        for r in range(start, stop):
            drawn = law_.draw(5, 3, n, int(seeds[r]), config.law)
            rec = dict(replicate=r, seed=int(seeds[r]), truth=[truth[x] for x in NAMES], arms={})
            for est, folds in ARMS:
                t0 = time.process_time()
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    res = common.fit(drawn, 5, 3, PL, estimator=est, n_folds=folds, random_state=r)
                cpu = time.process_time() - t0
                assign = np.asarray(res.folds.assignment)
                row = dict(cpu=cpu, psi=[], se=[], se_fold=[])
                for nm in NAMES:
                    e = res[nm]
                    ic = np.asarray(e.influence_curve, dtype=float)
                    v = 0.0
                    for k in np.unique(assign):
                        sel = assign == k
                        v += sel.mean() * np.var(ic[sel], ddof=1)
                    row["psi"].append(float(e.psi))
                    row["se"].append(float(e.std_error))
                    row["se_fold"].append(math.sqrt(v / n))
                rec["arms"][f"{est}_{folds}"] = row
            fh.write(json.dumps(rec) + "\n")
            fh.flush()


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
