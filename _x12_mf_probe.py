import sys, warnings
sys.path[:0] = ["src", "."]
import numpy as np, pandas as pd
from cleverly.utils.parallel import map_parallel
from tests.diagnostics.longitudinal_mtp_overfit_design import run as d
from tests.studies import longitudinal_mtp_common as common
from tests.studies import longitudinal_mtp_properties as p

def one(k):
    warnings.simplefilter("ignore")
    common.OVERFIT_ENSEMBLE["max_features"] = float(sys.argv[1]) if "." in sys.argv[1] else int(sys.argv[1])
    frame = common.sample_continuous(p.OVERFIT_N, d._seed(k), noise=True)
    a = p.continuous_fit(frame, "overfit_crossfit", n_folds=5)[p.UP]
    b = p.continuous_fit(frame, "overfit_control", n_folds=1)[p.UP]
    return float(a.psi), float(a.std_error), float(b.psi), float(b.std_error)

if __name__ == "__main__":
    r = np.array(map_parallel(one, list(range(400)), n_jobs=4))
    t = float(p.TRUTH[p.CONTINUOUS][p.UP]); z = 1.959963984540054
    c1 = np.abs(r[:,0]-t) <= z*r[:,1]; c2 = np.abs(r[:,2]-t) <= z*r[:,3]
    print("max_features", sys.argv[1], "pos", r[:,1].mean()/r[:,0].std(ddof=1), "ctrl", r[:,3].mean()/r[:,2].std(ddof=1), "gain", (c1.astype(float)-c2).mean(), "ctrl bias", r[:,2].mean()-t)
