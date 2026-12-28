"""Finding 2.  A weighted clustered fit whose estimates the rule withholds, on either checkout.
python clusters.py  (run in the checkout to read)"""
import sys, warnings; sys.path[:0] = ["src", "."]; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.dummy import DummyRegressor
from cleverly.longitudinal import LTMLE
from cleverly.inference.influence import influence_variance
from tests.discrete_law_hazard_time_varying import CellProbabilities
def groups(seed, n):
    rng = np.random.default_rng([344, seed]); s = rng.choice(3, n, p=[.99, .006, .004])
    a = (rng.random(n) < np.array([.6, .065, .05])[s]).astype(int)
    w = np.where(s == 2, 2 + rng.integers(4, size=n), s).astype(float)
    return pd.DataFrame({"W": w, "A": a, "Y": 4. * a * (s == 1) + rng.standard_normal(n)})
def fit(t, bound, **cols):
    return LTMLE({"never": (0,), "always": (1,)}, reference="never", g_bounds=(bound, 1.), n_folds=1, outcome_learner=DummyRegressor(),
        pseudo_learner=DummyRegressor(), treatment_learner=CellProbabilities(), simultaneous=False, random_state=1).fit(
        t, outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]], **cols)
if __name__ == "__main__":
    t = groups(4, 6000); t["id"] = np.arange(6000) // 100
    for weight in (1., 5.):
        for bound in (.1, .7):   # .7 clips every row of the largest group: main withholds here too
            t["v"] = np.where(t.id == 1, weight, 1.)
            r = fit(t, bound, id="id", **({"weights": "v"} if weight != 1 else {}))
            for e in r.estimates.values():
                se = np.sqrt(influence_variance(e.influence_curve, r.data.cluster, r.data.weights if weight != 1 else None))
                lo, hi = e.plugin_interval
                print(f"v={weight:g} b={bound} {e.name[:34]:34s} {e.inference:28s} se {e.plugin_std_error:.9f} mass-se {se:.9f} half {(hi-lo)/2:.6f} mult {(hi-lo)/2/e.plugin_std_error:.4f} df {e.reference_df} ratio {getattr(e,'bound_ratio',None)} reach {getattr(e,'omission_reach',None)}")
