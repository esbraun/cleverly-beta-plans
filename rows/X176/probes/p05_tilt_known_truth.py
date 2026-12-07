"""X176 probe p05: missingness_tilt and tipping_gamma on a law that IS the documented tilt.

Law: W1, W2 ~ N(0,1); A ~ Bern(expit(0.4 W1)); R ~ Bern(expit(1 + 0.5 W2 - 0.3 A)) (1 = observed);
Y | R=1, A, W ~ Bern(Q) with logit Q = -0.3 + 0.8 A + 0.6 W1 - 0.4 W2; Y | R=0, A, W ~
Bern(expit(logit Q + G)) with G = 1. So p(y | R=0, a, w) is p(y | R=1, a, w) tilted by exp(G y),
the Scharfstein-Rotnitzky-Robins tilt the docs state, and the observed data satisfy MAR models
with correctly specified logistic regressions. Truth of E[Y(a)] = E_W[pi_a Q_a + (1 - pi_a)
expit(logit Q_a + G)]. At gamma = G the tilted ATE should cover the truth at about 0.95 (binary,
two arms, n >= 1000 is the registered scope). At gamma = 0 it must equal the reported estimate.
Usage: python p05_tilt_known_truth.py N REPS [G]
"""
import sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly

warnings.simplefilter("ignore")
n, reps = int(sys.argv[1]), int(sys.argv[2])
G = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
ex = lambda x: 1 / (1 + np.exp(-x))


def law(m, rng):
    w = rng.standard_normal((m, 2))
    a = rng.binomial(1, ex(0.4 * w[:, 0]))
    return w, a


def truth():
    rng = np.random.default_rng(10**7)
    w, _ = law(2_000_000, rng)
    out = {}
    for arm in (0, 1):
        q = ex(-0.3 + 0.8 * arm + 0.6 * w[:, 0] - 0.4 * w[:, 1])
        pi = ex(1 + 0.5 * w[:, 1] - 0.3 * arm)
        out[arm] = np.mean(pi * q + (1 - pi) * ex(np.log(q / (1 - q)) + G))
    return out[1] - out[0]


T = truth()
hits, ests, zero_ok, tips = 0, [], 0, []
for r in range(reps):
    rng = np.random.default_rng(r)
    w, a = law(n, rng)
    q = ex(-0.3 + 0.8 * a + 0.6 * w[:, 0] - 0.4 * w[:, 1])
    obs = rng.binomial(1, ex(1 + 0.5 * w[:, 1] - 0.3 * a))
    y = np.where(obs == 1, rng.binomial(1, q), rng.binomial(1, ex(np.log(q / (1 - q)) + G))).astype(float)
    y[obs == 0] = np.nan
    df = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "R": obs, "Y": y})
    res = cleverly.CausalStudy(df, design=cleverly.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"), missingness="R")).estimate(
        cleverly.ATE(), outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
        missingness_learner=LogisticRegression(), random_state=r)
    f = res.sensitivity.missingness(gamma=(0.0, G), estimands=["ate"]).to_frame()
    f = f.to_pandas() if hasattr(f, "to_pandas") else f
    z = f[f.gamma == 0.0].iloc[0]
    g = f[f.gamma == G].iloc[0]
    zero_ok += bool(np.isclose(z.psi, res["ate"].psi, rtol=0, atol=1e-10))
    ests.append(g.psi)
    hits += bool(g.ci_lower <= T <= g.ci_upper)
    if r < 5:
        tips.append((res.sensitivity.tipping_gamma(estimand="ate"), res.sensitivity.tipping_gamma(estimand="ate", use_ci=True)))
    if r == 0:
        print(f.to_string())
ests = np.array(ests)
print(f"truth ATE(G={G}) = {T:.4f}; mean tilted = {ests.mean():.4f}; bias/MCSE = {(ests.mean() - T) / (ests.std(ddof=1) / np.sqrt(reps)) if reps > 1 else float('nan'):.2f}; "
      f"coverage = {hits}/{reps}; gamma=0 equals reported in {zero_ok}/{reps}; tipping (point, ci) first reps: {tips}")
