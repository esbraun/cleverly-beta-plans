"""X163 probe 07: regimen MSM: doc example, truth projection, OLS-through-means comparison, refusals, smoke."""
import sys, warnings
import numpy as np
from joblib import Parallel, delayed

treated_points = {"never": 0, "early": 1, "always": 2}
def duration(plan, horizon, covariates):
    n = len(covariates)
    return np.column_stack([np.ones(n), np.full(n, treated_points[plan])])

def fit(seed, n=2000, n_folds=10, regs=None, design=duration, kind="known"):
    warnings.simplefilter("ignore")
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from cleverly import CausalStudy, LongitudinalTreatment, MSMProjection
    from cleverly.datasets import make_longitudinal
    from cleverly.msm import MSM
    frame, truth = make_longitudinal(n=n, seed=seed)
    st = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"), baseline=("W1", "W2"),
                     time_varying=((), ("L2",)), censoring=("C1", "C2")))
    line = MSM(design=design, terms=("intercept", "time points treated"), design_kind=kind)
    return st.estimate(MSMProjection(line, regimens=regs or {"never": 0, "early": (1, 0), "always": 1}),
        outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000),
        random_state=seed if seed != 11 else 0, **({"cross_fit": False} if n_folds == 1 else {"n_folds": n_folds})), truth

def true_line():
    from cleverly.datasets import make_longitudinal
    _, t = make_longitudinal(n=10, seed=0)
    y = np.array([t["ey_regimen[never]"], t["ey_regimen[early]"], t["ey_regimen[always]"]]); X = np.column_stack([np.ones(3), [0, 1, 2]])
    return np.linalg.lstsq(X, y, rcond=None)[0]

def rep(seed, n_folds):
    r, _ = fit(seed, n_folds=n_folds)
    c = r.coefficients(); b = true_line()
    return [(row.psi - b[i], row.ci_lower <= b[i] <= row.ci_upper, row.std_err) for i, row in enumerate(c.itertuples())], c.support.tolist()

if __name__ == "__main__":
    b = true_line(); print("true projection", b)
    r, truth = fit(11)
    print(r.coefficients()[["estimand", "psi", "ci_lower", "ci_upper", "support"]].to_string())
    print("keys", list(r.keys()))
    for bad, kw in (("no design_kind", dict(kind=None)),):
        try: fit(11, kind=None); print("REFUSAL MISSING", bad)
        except Exception as e: print(bad, type(e).__name__, str(e)[:200])
    try:
        from cleverly.msm import MSM
        from cleverly import MSMProjection
        MSM.linear(); print("MSM.linear constructs")
    except Exception as e: print("MSM.linear", type(e).__name__, str(e)[:200])
    def dup(plan, horizon, cov):
        n = len(cov); return np.column_stack([np.ones(n), np.ones(n)])
    try: fit(11, design=dup); print("REFUSAL MISSING collinear design")
    except Exception as e: print("collinear", type(e).__name__, str(e)[:200])
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    for nf in (1, 10):
        if not reps: break
        out = Parallel(n_jobs=4)(delayed(rep)(s, nf) for s in range(100, 100 + reps))
        for i in range(2):
            bias = np.array([o[0][i][0] for o in out]); cov = np.mean([o[0][i][1] for o in out]); se = np.mean([o[0][i][2] for o in out])
            print(f"n_folds={nf} coef {i}: bias {bias.mean():+.4f} MCSE {bias.std(ddof=1)/np.sqrt(len(bias)):.4f} sd {bias.std(ddof=1):.4f} meanSE {se:.4f} cov {cov:.3f} label {out[0][1][i]}")
