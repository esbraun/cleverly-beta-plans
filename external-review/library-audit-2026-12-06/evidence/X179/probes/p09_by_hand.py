"""X179 p09: C2 by hand, C3 edges, C4 refusals for the learner checks.

C2: the propensity calibration slope recomputed by hand (Newton logistic regression of A on
logit(g) with one intercept per fold) against nuisance_models(); the history statistic S
recomputed from the same basis; a save/load round trip gives the same learners() readings.
C3: 1% treated, n = 60, a constant covariate. C4: a non-TMLE fit refuses with a redirection.
Run: python -I p09_by_hand.py
"""

import os, sys, tempfile, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly import CausalStudy, PointTreatment, ATE


def law(n, seed, treat_shift=0.0, const=False):
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((n, 2))
    a = (rng.uniform(size=n) < 1 / (1 + np.exp(-(treat_shift + 0.6 * w[:, 0])))).astype(int)
    y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(-0.2 + 0.5 * a + 0.5 * w[:, 1])))).astype(float)
    f = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": y})
    cols = ["W1", "W2"]
    if const:
        f["C"] = 1.0
        cols.append("C")
    return CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=cols)), f


lr = LogisticRegression(max_iter=1000)
s, f = law(3000, 11)
r = s.estimate(ATE(), outcome_learner=lr, treatment_learner=lr, random_state=1)

# --- C2: calibration slope by hand
nu = r.nuisance
g = np.asarray(nu.propensity.values, dtype=float)
g1 = g[:, 1] if g.ndim == 2 else g
folds = np.asarray(nu.folds)
if folds.ndim > 1 or folds.dtype == object:
    fid = np.zeros(len(f), dtype=int)
    for k, (_, test) in enumerate(nu.folds):
        fid[np.asarray(test)] = k
else:
    fid = folds.astype(int)
x = np.log(g1 / (1 - g1))
K = fid.max() + 1
D = np.column_stack([x] + [(fid == k).astype(float) for k in range(K)])
yv = f["A"].to_numpy(float)
beta = np.zeros(D.shape[1])
for _ in range(50):
    p = 1 / (1 + np.exp(-(D @ beta)))
    H = D.T @ (D * (p * (1 - p))[:, None])
    step = np.linalg.solve(H, D.T @ (yv - p))
    beta += step
    if np.max(np.abs(step)) < 1e-12:
        break
se = float(np.sqrt(np.linalg.inv(H)[0, 0]))
nm = r.diagnostics.nuisance_models()
reported = None
for m in getattr(nm, "models", ()) or ():
    if "propens" in str(getattr(m, "name", "")).lower() or getattr(m, "kind", "") == "probability" and "treat" in str(getattr(m, "role", "")).lower():
        reported = (m.metrics.get("calibration_slope"), m.metrics.get("calibration_slope_se"), getattr(m, "name", "?"))
print(f"C2 slope by hand {beta[0]:.10f} se {se:.10f}; reported {reported}")

# --- C2: save/load round trip
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "fit.cleverly")
    r.save(path)
    back = cleverly.load(path)
    a1 = r.diagnostics.learners(checks=("calibration", "overfit_gap"), random_state=0)
    a2 = back.diagnostics.learners(checks=("calibration", "overfit_gap"), random_state=0)
    same = all(x.values == y.values for x, y in zip(a1.checks, a2.checks))
    print(f"C2 save/load learners() readings identical: {same}")

# --- C3 edges
for label, kw in (("1% treated", dict(n=3000, seed=3, treat_shift=-4.6)), ("n=60", dict(n=60, seed=4)),
                  ("constant covariate", dict(n=800, seed=5, const=True))):
    try:
        s2, f2 = law(**kw)
        r2 = s2.estimate(ATE(), outcome_learner=lr, treatment_learner=lr, random_state=1)
        rep = r2.diagnostics.learners(alternatives={"glm": cleverly.learners.GLM()}, random_state=0)
        print(f"C3 {label} (treated {f2.A.mean():.3f}): " + "; ".join(f"{c.name}={c.status}/{c.flagged}" for c in rep.checks))
        for c in rep.checks:
            if "fail" in c.reading.lower() or c.status != "ran":
                print(f"   {c.name}: {c.reading[:220]}")
    except Exception as e:
        print(f"C3 {label}: {type(e).__name__}: {str(e)[:250]}")

# --- C4 non-TMLE refusal
for method in ("adaptive_iptw",):
    try:
        r3 = s.estimate(ATE(), method=method, outcome_learner=lr, treatment_learner=lr, random_state=1)
        out = r3.diagnostics.learners(plan_only=True)
        print(f"C4 {method}: NOT refused: {[c.name for c in out.checks]}")
    except Exception as e:
        print(f"C4 {method}: {type(e).__name__}: {str(e)[:300]}")
