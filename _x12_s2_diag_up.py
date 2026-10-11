"""S2 diagnosis: efficiency ratio of the up calibration fit at n = 2,000 and 8,000. Not committed."""
import sys, warnings, json
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
import numpy as np
from joblib import Parallel, delayed

def one(seed, n):
    import warnings; warnings.simplefilter("ignore")
    from tests.studies import longitudinal_mtp_common as c, longitudinal_mtp_properties as p
    e = p.continuous_fit(c.sample_continuous(n, seed), "both_correct")[p.UP]
    return float(e.psi), float(e.std_error)

from tests.studies import longitudinal_mtp_properties as p
out = {}
for n, reps in ((8000, int(sys.argv[1])),):
    rows = Parallel(n_jobs=6)(delayed(one)(20261501 + k, n) for k in range(reps))
    est = np.array([r[0] for r in rows]); se = np.array([r[1] for r in rows])
    bound = p.EFFICIENCY_SD["up"] / np.sqrt(n)
    out[n] = {"empirical_over_bound": float(est.std(ddof=1) / bound), "reported_over_bound": float(se.mean() / bound)}
print(json.dumps(out, indent=1))
