"""X17 red-row diagnosis (single process, small).

For BINARY_ACTIVE, in sample, R replicates at n in (1500, 6000):
  - per-arm fit, estimated A x W GLM outcome (the study subject): reported SE vs empirical SD of ate;
  - per-arm fit, oracle outcome (Qbar pinned to the truth, design fixed in advance): same;
  - the reported per-arm curve plus the first-order generated-design term
        c' IF_beta,  c = E[(1 - g0 / G) dQbar/dbeta]  (per arm, ate = arm1 - arm0)
    with g0 the true mechanism and IF_beta the logistic-MLE influence function;
  - ordinary TMLE with the known treatment mechanism g0 (X15), the regular control.
"""

import sys
import time
import warnings

import numpy as np

warnings.simplefilter("ignore")
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17")
import cleverly  # noqa: E402

assert "beta-x17" in cleverly.__file__
from cleverly.estimators import CTMLE, TMLE  # noqa: E402
from tests.studies import oat_per_arm_laws as laws  # noqa: E402

LAW = laws.BINARY_ACTIVE
TRUTH = LAW.truth()["ate"]
R = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def per_arm(frame, outcome_learner):
    return (
        CTMLE(
            strategy="oat",
            outcome_learner=outcome_learner,
            treatment_learner=laws.cubic_logit_learner(),
            cross_fit=False,
            simultaneous=False,
            estimands=("ey0", "ey1", "ate"),
            g_bounds=laws.G_BOUNDS,
            max_iter=100,
            tol=1e-10,
            random_state=0,
        )
        .fit(frame, outcome="Y", treatment="A")
        .single()
    )


def corrected_se(result, frame):
    """The reported curve plus c' IF_beta for the interaction GLM, ate = arm 1 - arm 0."""
    data = result.data
    n = data.n
    design = laws.arm_interactions(data.treatment_design(), indicators=1)
    x = np.column_stack([np.ones(n), design])
    y = np.asarray(data.outcome, dtype=float)
    q_obs = np.asarray(result.nuisance.outcome.observed)
    info = (x * (q_obs * (1 - q_obs))[:, None]).T @ x / n
    if_beta = np.linalg.solve(info, (x * (y - q_obs)[:, None]).T).T  # n x p
    g0 = LAW.mechanism(frame["W1"].to_numpy(), frame["W3"].to_numpy())
    g = result.nuisance.propensity.bounded(result.config.g_bounds)
    total = np.zeros(n)
    for j, arm in enumerate(data.arm_codes):
        xa = np.column_stack(
            [np.ones(n), laws.arm_interactions(data.counterfactual_design(arm), indicators=1)]
        )
        qa = np.asarray(result.nuisance.outcome.arms[arm])
        gradient = xa * (qa * (1 - qa))[:, None]
        c = np.mean(gradient * (1.0 - g0[:, j] / g[:, j])[:, None], axis=0)
        sign = 1.0 if j == 1 else -1.0
        total = total + sign * (if_beta @ c)
    curve = np.asarray(result["ate"].influence_curve) + total
    return float(np.sqrt(np.var(curve, ddof=1) / n))


def known_g(frame):
    g0 = LAW.mechanism(frame["W1"].to_numpy(), frame["W3"].to_numpy())
    frame = frame.assign(p0=g0[:, 0], p1=g0[:, 1])
    return (
        TMLE(
            outcome_learner=laws.interaction_outcome(2),
            cross_fit=False,
            simultaneous=False,
            estimands=("ate",),
            g_bounds=(1e-6, 1 - 1e-6),
            random_state=0,
        )
        .fit(frame, outcome="Y", treatment="A", treatment_probabilities={0.0: "p0", 1.0: "p1"})
        .single()
    )


for n in (1500, 6000):
    t = time.time()
    rows = {k: [] for k in ("est", "se", "oracle_est", "oracle_se", "corr_se", "known_est", "known_se")}
    for r in range(R):
        frame, _ = LAW.sample(n, 900_000 + r)
        fit = per_arm(frame, laws.interaction_outcome(2))
        rows["est"].append(fit["ate"].psi)
        rows["se"].append(fit["ate"].std_error)
        rows["corr_se"].append(corrected_se(fit, frame))
        oracle = per_arm(frame, laws.OracleOutcome(LAW.name))
        rows["oracle_est"].append(oracle["ate"].psi)
        rows["oracle_se"].append(oracle["ate"].std_error)
        known = known_g(frame)
        rows["known_est"].append(known["ate"].psi)
        rows["known_se"].append(known["ate"].std_error)
    a = {k: np.asarray(v) for k, v in rows.items()}
    sd = np.std(a["est"], ddof=1)

    def cover(est, se):
        return float(np.mean(np.abs(est - TRUTH) <= 1.959964 * se))

    print(f"n={n} R={R} ({time.time() - t:.0f}s)")
    print(f"  per-arm estimated Q : sd {sd:.5f} mean se {a['se'].mean():.5f} ratio {a['se'].mean() / sd:.3f} cover {cover(a['est'], a['se']):.3f}")
    print(f"  + generated-design term: ratio {a['corr_se'].mean() / sd:.3f} cover {cover(a['est'], a['corr_se']):.3f}")
    osd = np.std(a["oracle_est"], ddof=1)
    print(f"  per-arm oracle Q   : sd {osd:.5f} mean se {a['oracle_se'].mean():.5f} ratio {a['oracle_se'].mean() / osd:.3f} cover {cover(a['oracle_est'], a['oracle_se']):.3f}")
    ksd = np.std(a["known_est"], ddof=1)
    print(f"  TMLE known g0      : sd {ksd:.5f} mean se {a['known_se'].mean():.5f} ratio {a['known_se'].mean() / ksd:.3f} cover {cover(a['known_est'], a['known_se']):.3f}")
    print(f"  sqrt(n)*sd: per-arm {sd * np.sqrt(n):.4f}; law per-arm curve SD 0.9493; EIF SD 1.4513", flush=True)
