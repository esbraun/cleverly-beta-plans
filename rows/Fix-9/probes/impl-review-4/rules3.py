"""Ratio RMSE of the classifier route (generic logistic, n = 2,000, 5 folds) per rule:
shipped (+-inf without a declaration), parent (fold observed range), lower (the fold's observed
minimum only, +inf above), omit (no steps).  T_und is law T with no declared support."""
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np
import cleverly.interventions.policy as pm
from tests.unit import test_classifier_policy_steps as t
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits
from cleverly.data import CausalData
from cleverly.interventions.policy import PolicySet
from cleverly.learners.crossfit import make_folds

REAL = pm._policy_steps
def make(kind):
    def build(b, frame, n, bounds, observed):
        if bounds is not None or kind == "shipped":
            return REAL(b, frame, n, bounds, observed)
        nat = np.asarray(observed, dtype=float)
        def steps(dose, rows, fold, train):
            seen = nat[train]
            hi = seen.max() if kind == "parent" else np.inf
            return REAL(b, frame, n, (np.full(n, seen.min()), np.full(n, hi)), observed)(dose, rows, fold, train)
        return steps
    return build

draws = int(sys.argv[1])
for case in ("G", "T_und", "S", "C", "Gcap"):
    lawname = "T" if case == "T_und" else fits.law_of(case)
    pol = fits.policy("T" if case == "T_und" else case)
    out = {k: [] for k in ("shipped", "parent", "lower", "omit")}
    worst = {k: 0.0 for k in out}
    for d in range(draws):
        n = 2000
        frame = law.draw(lawname, n, 777000 + d)
        w1, w2, a, _ = law.columns(frame)
        if case == "Gcap":
            g = lambda v: law.pdf("G", v, w1, w2)
            r0 = g(a - 1.0) / g(a) * (a <= fits.CAP_G) + (a > fits.CAP_G - 1.0)
        else:
            r0 = law.r0(lawname, a, w1, w2)
        data = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_kind="continuous")
        for k in out:
            pm._policy_steps = make("shipped" if k == "omit" else k)
            try:
                rn = PolicySet.evaluate_by_classifier((pol,), data, t.OmitLogit() if k == "omit" else t.Logit(), make_folds(n, 5, random_state=0)).ratio[:, 0]
            finally:
                pm._policy_steps = REAL
            e = (rn - r0)
            out[k].append(float(np.sqrt(np.mean(e ** 2))))
            worst[k] = max(worst[k], float(np.max(np.abs(e))))
    print(case, "  ".join(f"{k} med {np.median(v):.4f} mean {np.mean(v):.4f} worst|e| {worst[k]:.2f}" for k, v in out.items()), flush=True)
