import sys, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from tests.conftest import OracleTreatment
from tests.studies import clustered_unequal_laws as L
warnings.simplefilter("ignore")
class Law:
    @staticmethod
    def propensity(x): return L.informative_propensity(x[:, 0], x[:, 1])
k, d, g = (float(v) for v in sys.argv[1:4])
t = L.informative_truth(d, g, k)
print("gap", t["ate"] - t["ate_cluster"])
for seed in (20261011, 1, 2, 3, 4):
    f = L.draw_informative(int(sys.argv[4]) if len(sys.argv) > 4 else 400, np.random.default_rng(seed), delta=d, gamma=g, effect_modifier=k)
    for w in (False, True):
        kw = {}
        if w:
            f = f.assign(w=1.0 / f["size"]); kw = {"weights": "w"}
        e = TMLE(outcome_learner=LogisticRegression(C=1e6, max_iter=1000), treatment_learner=OracleTreatment(Law()),
                 cross_fit=False, estimands=("ate",), simultaneous=False, random_state=0).fit(
            f, outcome="Y", treatment="A", covariates=["W1", "W2"], id="cluster", **kw).single()["ate"]
        print(seed, "w" if w else "-", round((e.psi - t["ate"]) / e.std_error, 2), round((e.psi - t["ate_cluster"]) / e.std_error, 2))
