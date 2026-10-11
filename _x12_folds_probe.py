import sys, warnings
sys.path[:0] = ["src", "."]
import numpy as np, pandas as pd
from cleverly.utils.parallel import map_parallel
from tests.diagnostics.longitudinal_mtp_overfit_design import run as d
from tests.studies import longitudinal_mtp_common as common
from tests.studies import longitudinal_mtp_properties as p

def one(k):
    warnings.simplefilter("ignore")
    frame = common.sample_continuous(p.OVERFIT_N, d._seed(k), noise=True)
    e = p.continuous_fit(frame, "overfit_crossfit", n_folds=int(sys.argv[1]))[p.UP]
    return float(e.psi), float(e.std_error)

if __name__ == "__main__":
    rows = np.array(map_parallel(one, list(range(400)), n_jobs=4))
    base = pd.read_csv(d.HERE / "rows.csv.gz", float_precision="round_trip")
    t = float(p.TRUTH[p.CONTINUOUS][p.UP])
    print("folds", sys.argv[1], "se ratio", rows[:,1].mean()/rows[:,0].std(ddof=1),
          "five-fold", base.cross_fitted_std_error.mean()/base.cross_fitted_estimate.std(ddof=1),
          "cov", np.mean(np.abs(rows[:,0]-t) <= 1.96*rows[:,1]))
