"""TMLE-level IC gap with an oracle hazard on the four laws.  argv: law n draws mode(shipped|v2|pc|pu)
v2: mass-preserving segment reading (rev 2 draft); pc: corrected segmented polygon; pu: uncorrected."""
import json, sys, time, warnings
import numpy as np
from sklearn.base import BaseEstimator
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws
mode = sys.argv[4]
if mode == "v2":
    import patch2; patch2.apply()
elif mode == "r3":
    import patch4; patch4.apply()
elif mode in ("pc", "pu"):
    import patch3; patch3.apply(mode[1])
import cleverly.learners.density as D
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
import law as L1


class Oracle(BaseEstimator):
    bin_design = "index"

    def __init__(self, edges=(), law="G"):
        self.edges = edges
        self.law = law

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0]); return self

    def predict_proba(self, X):
        d = np.asarray(X, float); e = np.asarray(self.edges, float)
        idx = np.rint(d[:, 2]).astype(int); c = laws.c_of(d[:, 0], d[:, 1])
        last = len(e) - 2
        lower = np.where(idx == 0, -np.inf, e[idx])
        upper = np.where(idx == last, np.inf, e[np.minimum(idx + 1, last + 1)])
        F = lambda x: laws.cdf(self.law, x, c)
        below, reached = F(lower), F(upper)
        surv = 1.0 - below
        h = np.divide(reached - below, surv, out=np.ones_like(below), where=surv > 1e-15)
        h = np.clip(h, 1e-12, 1 - 1e-12)
        return np.column_stack([1 - h, h])


TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
law, n, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
psi0, bound = TR[law]
for d in range(draws):
    t0 = time.time()
    frame = laws.draw(law, n, 3300 * n + d + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
    a = frame["A"].to_numpy(float)
    k = D.default_density_bins(n)
    tl = Oracle(tuple(D.bin_edges(a, k)), law)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = TMLE(policies=(Shift(laws.DELTA, cap=laws.HI if law == "T" else None),),
                   outcome_learner=L1.LinearOutcome(0), treatment_learner=tl, ratio="density",
                   density_bins=k, cross_fit=False, simultaneous=False, max_iter=100, tol=1e-10,
                   random_state=0).fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
    names = [s for s in res.names if s.startswith("ey_policy")] if hasattr(res, "names") else None
    est = res[names[0] if names else list(res.estimates.keys())[0]]
    ic = np.asarray(est.influence_curve)
    gap = float(np.std(ic - laws.eif(law, frame, psi0)) / bound)
    se = float(np.sqrt(est.variance))
    print(json.dumps(dict(law=law, n=n, draw=d, mode=mode, gap=round(gap, 5),
                          err_se=round((float(est.psi) - psi0) / se, 3),
                          se_ratio=round(se * np.sqrt(n) / bound, 4), sec=round(time.time() - t0, 2))), flush=True)
