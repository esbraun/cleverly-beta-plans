"""Continuous-dose MSM (MSM.linear(doses=grid)): which estimand does the fit target, trapezoid sum or integral?
Oracle Q with the study's sieve hazard density; then a wrong Q with the same density (double robustness)."""
import warnings, json, sys, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies.dose_response import hazard_learner
import cleverly
from cleverly.msm import MSM
from common import law
class OracleQ(ClassifierMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None): self.classes_ = np.array([0.0, 1.0]); return self
    def predict_proba(self, X):
        X = np.asarray(X); p = 1/(1+np.exp(-(-0.5+0.6*np.sin(X[:,0])+0.5*X[:,1]-0.4*X[:,2])))
        return np.column_stack([1-p, p])
GRID = tuple(float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "0.5,1.5,2.5,3.5,4.5").split(","))
rng = np.random.default_rng(99); W1 = rng.normal(size=400000); W2 = rng.binomial(1, .4, 400000)
theta = lambda a: (1/(1+np.exp(-(-0.5+0.6*np.sin(a)+0.5*W1-0.4*W2)))).mean()
g = np.array(GRID); q = np.empty(g.size); q[0]=(g[1]-g[0])/2; q[-1]=(g[-1]-g[-2])/2; q[1:-1]=(g[2:]-g[:-2])/2
X = np.column_stack([np.ones_like(g), g]); t = np.array([theta(a) for a in g])
trap = np.linalg.solve(X.T @ (q[:,None]*X), X.T @ (q*t))
fine = np.linspace(g[0], g[-1], 4001); tf = np.array([theta(a) for a in fine]); qf = np.full(fine.size, fine[1]-fine[0]); qf[[0,-1]] /= 2
Xf = np.column_stack([np.ones_like(fine), fine]); integ = np.linalg.solve(Xf.T @ (qf[:,None]*Xf), Xf.T @ (qf*tf))
print("truth trapezoid", trap, "truth integral", integ)
def fit(f, ql, seed):
    study = cleverly.CausalStudy(f, design=cleverly.PointTreatment(outcome="Y", treatment="A", adjustment=["W1","W2"], treatment_kind="continuous"))
    return study.estimate(cleverly.MSMProjection(MSM.linear(doses=GRID)), outcome_learner=ql, treatment_learner=hazard_learner(2), random_state=seed, n_folds=5)
mode, reps, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
out = open(f"cmsm_{mode}_{n}_{len(GRID)}g{GRID[0]}.jsonl", "a")
for rep in range(reps):
    f = law(n, 5000+rep)
    try:
        r = fit(f, OracleQ() if mode == "oracle" else LogisticRegression(max_iter=5000), rep)
        row = {k: [r[k].psi, r[k].std_error, r[k].support.label] for k in ("msm[(intercept)]", "msm[a]")}
    except Exception as x:
        row = {"error": repr(x)[:300]}
    row["truth_trap"] = trap.tolist(); row["truth_int"] = integ.tolist()
    out.write(json.dumps(row)+"\n"); out.flush()
