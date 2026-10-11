"""S2 red-cell diagnosis: is the categorical inefficiency the node regressions? Not committed."""
import sys, warnings, json
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
import numpy as np
N = int(sys.argv[1])
from joblib import Parallel, delayed

def one(seed, saturated):
    import warnings; warnings.simplefilter("ignore")
    from cleverly.longitudinal import LTMLE
    from tests import discrete_law_longitudinal as binary_law
    from tests import discrete_law_longitudinal_multivalue as multivalue
    from tests.studies import longitudinal_mtp_common as common, longitudinal_mtp_properties as p, canonical_longitudinal_mtp as s
    f = common.CATEGORICAL_LAW.sample(N, seed)
    if not saturated:
        r = p.categorical_fit(f)
    else:
        r = LTMLE(s.regimens(s.CATEGORICAL), reference="natural", outcome_learner=binary_law.CellMeans(),
                  pseudo_learner=binary_law.CellMeans(), treatment_learner=multivalue.CellProbabilities(),
                  n_folds=1, g_bounds=s.G_BOUNDS, simultaneous=False, max_iter=100, tol=1e-10, random_state=0
                  ).fit(f, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]])
    e = r[p.CATEGORICAL_NAME]
    return float(e.psi), float(e.std_error)

from tests.studies import longitudinal_mtp_properties as p
bound = p.EFFICIENCY_SD["categorical_mtp"] / np.sqrt(N)
out = {}
for saturated in (True,):
    rows = Parallel(n_jobs=6)(delayed(one)(20261401 + k, saturated) for k in range(300))
    est = np.array([r[0] for r in rows]); se = np.array([r[1] for r in rows])
    out["saturated" if saturated else "declared"] = {"empirical_over_bound": float(est.std(ddof=1) / bound), "reported_over_bound": float(se.mean() / bound)}
print(json.dumps(out, indent=1))
