# Rev 2 pilot for rows/Fix-8/plan.md. Run from /home/user/cleverly-tmle with its .venv python and one BLAS thread;
# arguments are read from sys.argv as the first lines of the script show.
# It writes per-draw CSVs under /tmp/claude-0/fix8-plan; create that directory first.
# Part C LC3: W1 a confounder the outcome regression omits; three instruments Z1-Z3 first in the ordering.
import warnings, sys, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import CTMLE
R = int(sys.argv[1]); seed0 = int(sys.argv[2]); gz = float(sys.argv[3]); gw = float(sys.argv[4])
def expit(x): return 1/(1+np.exp(-x))
COV = ["W1", "Z1", "Z2", "Z3"]
def draw(n, rng):
    W1, Z1, Z2, Z3 = (rng.normal(size=n) for _ in range(4))
    A = rng.binomial(1, expit(gz*(Z1 + Z2 + Z3) + gw*W1))
    Y = rng.binomial(1, expit(-0.3 + 0.5*A + 1.0*W1))
    return pd.DataFrame(dict(W1=W1, Z1=Z1, Z2=Z2, Z3=Z3, A=A, Y=Y))
# truth by Gauss-Hermite over W1
x, w = np.polynomial.hermite_e.hermegauss(80); w = w/w.sum()
TRUTH = float(np.sum(w*(expit(0.2 + x) - expit(-0.3 + x))))
def lr(): return LogisticRegression(C=1e6, max_iter=2000)
def qwrong():  # outcome regression on A and the instruments, W1 left out; X = [A, W1, Z1, Z2, Z3]
    return make_pipeline(ColumnTransformer([("k", "passthrough", [0, 2, 3, 4])]), lr())
def fit(fr, strategy, patience):
    opts = {"ordering": ["Z1", "Z2", "Z3", "W1"]} if strategy == "ordered" else {}
    return CTMLE(strategy=strategy, outcome_learner=qwrong(), treatment_learner=lr(), cross_fit=False,
                 selection_folds=5, selection_inner_folds=2, penalty=False, estimands=("ate",), ctmle_estimand="ate",
                 simultaneous=False, max_iter=100, tol=1e-10, random_state=0, patience=patience, **opts
                 ).fit(fr, outcome="Y", treatment="A", covariates=COV).single()
rows = []
for rep in range(R):
    fr = draw(2000, np.random.default_rng(seed0 + rep))
    for strategy, pat in (("ordered", 2), ("ordered", None), ("greedy", 2), ("greedy", None)):
        res = fit(fr, strategy, pat)
        e = res.estimates["ate"]; sel = res.ctmle_selection
        rows.append(dict(strategy=strategy, pat=pat or 0, psi=float(e.psi),
                         stopped=getattr(sel, "stopped_at", None), chosen="W1" in tuple(sel.selected_covariates)))
d = pd.DataFrame(rows); d.to_csv(f"/tmp/claude-0/fix8-plan/lc3_{gz}_{gw}_{seed0}.csv", index=False)
print("truth", TRUTH)
