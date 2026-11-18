"""Review-4's probe table under rule (a) (the shipped head): law T undeclared, Shift(1, cap=4.5),
seeds 9400 n + d + 100000; A ~ Exp(1 + W/2), Shift(0.5), seeds rng(d); 10 draws, n = 2,000,
generic logistic, 5 folds.  Columns: shipped (rule a), parent (both sides), open (support only),
declared, no steps."""
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import cleverly.interventions.policy as pm
from cleverly.data import CausalData
from cleverly.interventions import Shift, Support
from cleverly.interventions.policy import PolicySet
from cleverly.learners.crossfit import make_folds
from tests import mtp_density_tails_law as law
from tests.unit.test_classifier_policy_steps import Logit, OmitLogit
REAL = pm._policy_steps
def parent(b, frame, n, bounds, observed, atoms=()):
    if bounds is not None: return REAL(b, frame, n, bounds, observed, atoms)
    nat = np.asarray(observed, float)
    def steps(dose, rows, fold, train):
        s = nat[train]; return REAL(b, frame, n, (np.full(n, s.min()), np.full(n, s.max())), observed, atoms)(dose, rows, fold, train)
    return steps
def opened(b, frame, n, bounds, observed, atoms=()):
    if bounds is None: bounds = (np.full(n, -np.inf), np.full(n, np.inf))
    return REAL(b, frame, n, bounds, observed, atoms)
RULES = {"rule_a": REAL, "parent": parent, "open": opened}
def run(rule, data, pol, learner):
    pm._policy_steps = RULES.get(rule, REAL)
    try:
        return PolicySet.evaluate_by_classifier((pol,), data, learner, make_folds(data.n, 5, random_state=0)).ratio[:, 0]
    finally:
        pm._policy_steps = REAL
cols = ("rule_a", "parent", "open", "declared", "omit")
for case in ("T_und", "Exp"):
    err = {k: [] for k in cols}; edge = {k: [] for k in cols}
    for d in range(10):
        if case == "T_und":
            frame = law.draw("T", 2000, 9400 * 2000 + d + 100000); w1, w2, a, _ = law.columns(frame)
            r0 = law.r0("T", a, w1, w2); pol = Shift(1.0, cap=law.HIGH); cov = ["W1", "W2"]
            sup = Support(law.LOW, law.HIGH); near = a < law.LOW + 1.0
        else:
            rng = np.random.default_rng(d); w = rng.uniform(0, 1, 2000); rate = 1 + 0.5 * w
            a = rng.exponential(1 / rate); frame = pd.DataFrame({"W": w, "A": a, "Y": rng.normal(a + w)})
            r0 = np.where(a >= 0.5, np.exp(0.5 * rate), 0.0); pol = Shift(0.5, cap=None); cov = ["W"]
            sup = Support(0.0, np.inf); near = a < 0.5
        base = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=cov, treatment_kind="continuous")
        for k in cols:
            data = base.with_dose_declarations(sup) if k == "declared" else base
            rn = run(k, data, pol, OmitLogit() if k == "omit" else Logit())
            err[k].append(float(np.sqrt(np.mean((rn - r0) ** 2)))); edge[k].append(float(np.mean((rn - r0)[near])))
    print(case, "  ".join(f"{k} {np.median(err[k]):.4f} (edge bias {np.median(edge[k]):+.3f})" for k in cols), flush=True)
