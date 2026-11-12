# Rev 2.1 pilot for rows/Fix-8/plan.md. Run from /home/user/cleverly-tmle with its .venv python and one BLAS thread.
# Usage: late_confounder_diagnosis.py select | late_confounder_diagnosis.py limit <n> <seed>
# Part C diagnosis: is the greedy LC3 bias the limit of TMLE with g on W1 alone and Q omitting W1?
import warnings, sys, numpy as np, pandas as pd, collections
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import CTMLE, TMLE
mode = sys.argv[1]
def expit(x): return 1/(1+np.exp(-x))
COV = ["W1", "Z1", "Z2", "Z3"]
def draw(n, rng):
    W1, Z1, Z2, Z3 = (rng.normal(size=n) for _ in range(4))
    A = rng.binomial(1, expit(0.8*(Z1 + Z2 + Z3) + 0.6*W1))
    Y = rng.binomial(1, expit(-0.3 + 0.5*A + 1.0*W1))
    return pd.DataFrame(dict(W1=W1, Z1=Z1, Z2=Z2, Z3=Z3, A=A, Y=Y))
x, w = np.polynomial.hermite_e.hermegauss(80); w = w/w.sum()
TRUTH = float(np.sum(w*(expit(0.2 + x) - expit(-0.3 + x))))
def lr(): return LogisticRegression(C=1e6, max_iter=5000)
def sel(cols): return make_pipeline(ColumnTransformer([("k", "passthrough", cols)]), lr())
if mode == "select":
    c = collections.Counter(); psis = []
    for rep in range(40):
        fr = draw(2000, np.random.default_rng(1000 + rep))
        r = CTMLE(strategy="greedy", outcome_learner=sel([0, 2, 3, 4]), treatment_learner=lr(), cross_fit=False,
                  selection_folds=5, selection_inner_folds=2, penalty=False, estimands=("ate",), ctmle_estimand="ate",
                  simultaneous=False, max_iter=100, tol=1e-10, random_state=0).fit(fr, outcome="Y", treatment="A", covariates=COV).single()
        c[tuple(r.ctmle_selection.selected_covariates)] += 1
    print("greedy selected sets over 40 draws:", dict(c))
else:
    n = int(sys.argv[2]); fr = draw(n, np.random.default_rng(int(sys.argv[3])))
    for gname, g in (("g_W1_only", sel([0])), ("g_all", lr()), ("g_W1_Z1", sel([0, 1]))):
        r = TMLE(outcome_learner=sel([0, 2, 3, 4]), treatment_learner=g, cross_fit=False, simultaneous=False,
                 estimands=("ate",), max_iter=100, tol=1e-10, random_state=0).fit(fr, outcome="Y", treatment="A", covariates=COV).single()
        e = r.estimates["ate"]
        print(f"n={n} {gname}: psi={float(e.psi):.5f} bias={float(e.psi) - TRUTH:+.5f} bias/0.029={(float(e.psi) - TRUTH)/0.029:+.3f} se={float(e.std_error):.5f}")
