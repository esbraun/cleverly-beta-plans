"""A dose with a declared atom at 0 (a quarter of rows) and a continuous part 1 + Exp(1 + W/2)
on [1, inf), under a policy that holds the atom and shifts the continuous part up by 0.5.  The
continuous ratio is exp(0.5 rate) on x >= 1.5 and 0 on [1, 1.5).  Ratio RMSE on continuous rows
and the mean fitted ratio on [1, 1.5), for the source tree on PYTHONPATH."""
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from cleverly.data import CausalData
from cleverly.interventions import ModifiedPolicy, Piece
from cleverly.interventions.policy import PolicySet
from cleverly.learners.crossfit import make_folds
from tests.unit.test_classifier_policy_steps import Logit
def one(b, h): return np.ones_like(np.asarray(b, float))
def plus(a, h): return np.asarray(a, float) + 0.5
def minus(b, h): return np.asarray(b, float) - 0.5
pol = ModifiedPolicy("up off the atom", pieces=(Piece(-np.inf, 0.0, closed="right"), Piece(0.0, np.inf, plus, minus, one, closed="right")), policy_kind="known")
errs, low = [], []
for d in range(5):
    rng = np.random.default_rng(d); n = 2000
    w = rng.uniform(0, 1, n); rate = 1 + 0.5 * w
    a = 1.0 + rng.exponential(1 / rate)
    a = np.where(rng.random(n) < 0.25, 0.0, a)
    frame = pd.DataFrame({"W": w, "A": a, "Y": rng.normal(a + w)})
    data = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=["W"], treatment_kind="continuous").with_dose_declarations(dose_atoms=(0.0,))
    rn = PolicySet.evaluate_by_classifier((pol,), data, Logit(), make_folds(n, 5, random_state=0)).ratio[:, 0]
    cont = a > 0
    r0 = np.where(a >= 1.5, np.exp(0.5 * rate), 0.0)
    errs.append(float(np.sqrt(np.mean((rn[cont] - r0[cont]) ** 2))))
    low.append(float(np.mean(rn[cont & (a < 1.5)])))
print("RMSE on continuous rows", np.round(errs, 4), "mean fitted on [1, 1.5) (truth 0)", np.round(low, 3))
