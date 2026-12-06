"""P09: Monte Carlo smoke (plan C2, T10) on the registered T1-like configuration.

Law: n = 2000, W1..W4 ~ N(0,1), U ~ N(0,1) unmeasured; logit g = 0.4 W1 - 0.3 W2 + 0.5 U;
Y = A + W1 + 0.5 W2 - 0.25 W3 + N(0,1) (U does not touch Y, so the ATE fit is unconfounded).
Fit: TMLE, LinearRegression / LogisticRegression, 5 folds, q_bounds = (-15, 15), seed = rep.
Per replicate: placebo t (default 20), subset rho, noise shift, NCO on a valid control
(W1 + N(0,1)) and on a confounded control (W1 + U + N(0,1)), and a mutated placebo that keeps
30% of rows' recorded treatment (stale-row leak, deliberate mutation control).
Alarm rule (plan C2): size above its Monte Carlo bound; a mutation control that is not detected.
Output: one JSON line per replicate to argv[1].
"""
import sys, json, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
import importlib; rmod = importlib.import_module("cleverly.validation.refute")
from cleverly.validation import refute

out = open(sys.argv[1], "a")
start, stop = int(sys.argv[2]), int(sys.argv[3])
orig_perm = rmod._permuted_treatment
def stale(data, rng):
    new = orig_perm(data, rng)
    keep = rng.random(new.size) < 0.3
    new[keep] = np.asarray(data.treatment, dtype=float)[keep]
    return new
for rep in range(start, stop):
    rng = np.random.default_rng(10_000 + rep)
    n = 2000
    W = rng.normal(size=(n, 4)); U = rng.normal(size=n)
    A = rng.binomial(1, 1 / (1 + np.exp(-(0.4 * W[:, 0] - 0.3 * W[:, 1] + 0.5 * U))))
    Y = A + W[:, 0] + 0.5 * W[:, 1] - 0.25 * W[:, 2] + rng.normal(size=n)
    df = pd.DataFrame(W, columns=["W1", "W2", "W3", "W4"]); df["A"] = A; df["Y"] = Y
    valid = W[:, 0] + rng.normal(size=n)
    confounded = W[:, 0] + U + rng.normal(size=n)
    fit = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4"))).estimate(
        ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=5, q_bounds=(-15.0, 15.0), random_state=rep)
    r = refute(fit, random_state=rep)
    nv = refute(fit, tests=("negative_control_outcome",), negative_control_outcome=valid, random_state=rep)["negative_control_outcome"]
    nc = refute(fit, tests=("negative_control_outcome",), negative_control_outcome=confounded, random_state=rep)["negative_control_outcome"]
    rmod._permuted_treatment = stale
    try:
        ms = refute(fit, tests=("placebo",), random_state=rep)["placebo"]
    finally:
        rmod._permuted_treatment = orig_perm
    pl, sb, nz = r["placebo"], r["subset"], r["random_common_cause"]
    out.write(json.dumps(dict(rep=rep, ate=fit["ate"].psi, se=fit["ate"].std_error,
        placebo_t=pl.statistic, placebo_p=pl.statistic_pvalue, placebo_passed=pl.passed, placebo_rung=pl.rung,
        subset_rho=sb.statistic, subset_p=sb.statistic_pvalue, noise_shift=nz.statistic,
        nco_valid_z=nv.statistic, nco_valid_p=nv.statistic_pvalue, nco_valid_passed=nv.passed,
        nco_conf_z=nc.statistic, nco_conf_p=nc.statistic_pvalue, nco_conf_passed=nc.passed,
        stale_t=ms.statistic, stale_p=ms.statistic_pvalue, stale_passed=ms.passed)) + "\n")
    out.flush()
