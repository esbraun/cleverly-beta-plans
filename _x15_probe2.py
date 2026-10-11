import warnings

import numpy as np
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

warnings.simplefilter("ignore")
from cleverly.datasets import make_longitudinal  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402

frame, truth = make_longitudinal(n=4000, seed=3)
w1, w2, a1, l2 = frame["W1"].to_numpy(), frame["W2"].to_numpy(), frame["A1"].to_numpy(), frame["L2"].to_numpy()
g1 = expit(0.3 * w1 - 0.4 * w2)
g2 = expit(0.5 * l2 + 0.6 * a1 - 0.2 * w2)
c1 = expit(2.2 + 0.3 * w1 - 0.3 * a1)
c2 = expit(2.4 + 0.2 * l2)
frame = frame.assign(p1_1=g1, p1_0=1 - g1, p2_1=g2, p2_0=1 - g2, r1=c1, r2=c2)
COLUMNS = {
    "outcome": "Y",
    "treatment": ["A1", "A2"],
    "baseline": ["W1", "W2"],
    "time_varying": [[], ["L2"]],
    "censoring": ["C1", "C2"],
}


def est(**extra):
    base = dict(n_folds=1, random_state=3, outcome_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000),
                censoring_learner=LogisticRegression(max_iter=1000), simultaneous=False)
    base.update(extra)
    return LTMLE({"always": 1, "never": 0}, **base)


known_t = {"A1": {0: "p1_0", 1: "p1_1"}, "A2": {0: "p2_0", 1: "p2_1"}}
known_c = {"C1": "r1", "C2": "r2"}
for label, kw in [
    ("estimated", {}),
    ("known_t", {"treatment_probabilities": known_t}),
    ("known_tc", {"treatment_probabilities": known_t, "censoring_probabilities": known_c}),
    ("array_tc", {"treatment_probabilities": np.column_stack([g1, g2]), "censoring_probabilities": np.column_stack([c1, c2])}),
]:
    r = est().fit(frame, **COLUMNS, **kw)
    print(label, {k: (round(e.psi, 4), round(e.std_error, 4)) for k, e in r.items()})
print("truth", {k: round(v, 4) for k, v in truth.items() if "always" in k or "never" in k})
r = est(n_folds=3).fit(frame, **COLUMNS, treatment_probabilities=known_t, censoring_probabilities=known_c)
print("cv", {k: round(e.psi, 4) for k, e in r.items()})
try:
    est(g_bounds=(0.3, 1.0)).fit(frame, **COLUMNS, treatment_probabilities=known_t)
except Exception as e:
    print(type(e).__name__, e)
r = est(n_bootstrap=5).fit(frame, **COLUMNS, treatment_probabilities=known_t, censoring_probabilities=known_c)
print("boot ok", r.bootstrap is not None if hasattr(r, "bootstrap") else "n/a")
print(r.diagnostics.nuisance_models().omissions if hasattr(r.diagnostics, "nuisance_models") else "")
