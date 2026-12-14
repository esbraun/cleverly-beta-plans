"""X179 p10: coverage gaps from the findings review (C2, C4, C7 on other families).

- censored_pit on a continuous-time survival fit (the repo's law CS helper): default bins vs 7
  bins (P20 scope gating), and that learners() refuses the fit with the route to nuisance_models.
- learners() on a longitudinal fit's non-TMLE baseline (ipw) and plan_only refusal parity.
- CTMLE and DRTMLE point fits: default checks run, plan equals run.
- Path agreement: n_jobs=1 against n_jobs=2 readings for calibration/overfit_gap/swaps.
- C7: argument names of learners(), inverse_weight_calibration(), censored_pit().
Run from the cleverly-tmle checkout: python -I p10_families.py
"""

import inspect, os, sys, warnings
sys.path.insert(0, os.getcwd())
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.learners import GLM

ALT = {"glm": GLM()}
lr = LogisticRegression(max_iter=1000)

if False:
  pass
# --- continuous-time survival: censored_pit and learners() refusal
try:
    from tests.unit.test_learner_assessment_families import _cs_fit
    from cleverly.survival.diagnostics import censored_pit
    cs = _cs_fit(n=2000)
    for bins in (10, 7):
        out = censored_pit(cs, bins=bins)
        for reading in (out if isinstance(out, (list, tuple)) else getattr(out, "readings", [out])):
            print(f"censored_pit bins={bins}: {type(reading).__name__} p={getattr(reading, 'p_value', None)} "
                  f"passed={getattr(reading, 'passed', None)} reason={str(getattr(reading, 'reason', ''))[:160]}")
    try:
        cs.diagnostics.learners(plan_only=True)
        print("CS learners(): not refused")
    except Exception as e:
        print(f"CS learners(): {type(e).__name__}: {str(e)[:220]}")
except Exception as e:
    print(f"CS block: {type(e).__name__}: {str(e)[:300]}")

# --- point CTMLE and DRTMLE
rng = np.random.default_rng(9)
n = 1500
w = rng.standard_normal((n, 3))
a = (rng.uniform(size=n) < 1 / (1 + np.exp(-0.5 * w[:, 0]))).astype(int)
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(-0.2 + 0.5 * a + 0.5 * w[:, 1])))).astype(float)
f = pd.DataFrame(w, columns=["W1", "W2", "W3"]).assign(A=a, Y=y)
s = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2", "W3"]))
for method in ("collaborative_tmle", "drtmle"):
    try:
        from sklearn.linear_model import LinearRegression
        from cleverly.methods import DRTMLEMethod
        m = DRTMLEMethod(reduced_outcome_learner=LinearRegression(), reduced_treatment_learner=lr, reduced_mechanism_residual_learner=LinearRegression()) if method == "drtmle" else method
        r = s.estimate(ATE(), method=m, outcome_learner=lr, treatment_learner=lr, random_state=1)
        plan = {c.name: c.refits for c in r.diagnostics.learners(plan_only=True, alternatives=ALT).checks}
        rep = r.diagnostics.learners(alternatives=ALT, random_state=0)
        print(f"{method}: plan {plan}; run " + "; ".join(f"{c.name}={c.status}/{c.flagged}/{c.refits}" for c in rep.checks))
    except Exception as e:
        print(f"{method}: {type(e).__name__}: {str(e)[:250]}")

# --- path agreement n_jobs
r1 = s.estimate(ATE(), outcome_learner=lr, treatment_learner=lr, random_state=1)
r2 = s.estimate(ATE(), outcome_learner=lr, treatment_learner=lr, random_state=1, n_jobs=2)
a1 = r1.diagnostics.learners(checks=("calibration", "overfit_gap", "swaps"), alternatives=ALT, random_state=0)
a2 = r2.diagnostics.learners(checks=("calibration", "overfit_gap", "swaps"), alternatives=ALT, random_state=0)
diff = {c.name: max((abs(c.values[k] - d.values[k]) for k in c.values if np.isfinite(c.values[k])), default=0.0)
        for c, d in zip(a1.checks, a2.checks)}
print(f"n_jobs 1 vs 2: psi diff {abs(float(r1.estimates[next(iter(r1.estimates))].psi) - float(r2.estimates[next(iter(r2.estimates))].psi))}; max |diff| per check {diff}")

# --- C7 signatures
for name, fn in (("learners", type(r1.diagnostics).learners),
                 ("inverse_weight_calibration", cleverly.validation.inverse_weight_calibration)):
    print(f"sig {name}{inspect.signature(fn)}")
try:
    from cleverly.survival.diagnostics import censored_pit
    print(f"sig censored_pit{inspect.signature(censored_pit)}")
except Exception as e:
    print("censored_pit import", e)
