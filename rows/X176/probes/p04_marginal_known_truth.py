"""X176 probe p04: marginal_bounds against the closed-form sharp bound on a Gaussian law.

Law: W1..W3 ~ N(0,1), A ~ Bern(expit(0.5 W1 - 0.25 W2)), Y = 1.0 A + W1 + 0.5 W2 + N(0, 1),
no unmeasured confounding in the data. Under the marginal sensitivity model with parameter
Gamma, Y(1) | A=0, W can have any density ratio w in [1/G, G] with mean one against
Y(1) | A=1, W ~ N(m1(W), 1), so the sharp upper bound of E[Y(1) | A=0, W] is m1(W) + k(G) with
k(G) = (1 - 1/G) q + (G - 1/G) E(Z - q)_+, q = Phi^-1(G / (1 + G)), Z ~ N(0,1). Hence
ATE upper = ATE + k(G) (P(A=0) + P(A=1)) = ATE + k(G), lower = ATE - k(G), exactly.
Learners are correctly specified (linear), so the bounds should match within their SE.
Usage: python p04_marginal_known_truth.py N REPS
"""
import sys, warnings
import numpy as np, pandas as pd
from scipy.stats import norm
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly

warnings.simplefilter("ignore")
n, reps = int(sys.argv[1]), int(sys.argv[2])
gammas = (1.0, 1.5, 2.0, 3.0)


def k(g):
    q = norm.ppf(g / (1 + g))
    return (1 - 1 / g) * q + (g - 1 / g) * (norm.pdf(q) - q * norm.sf(q))


rows = []
for r in range(reps):
    rng = np.random.default_rng(r)
    w = rng.standard_normal((n, 3))
    a = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * w[:, 0] - 0.25 * w[:, 1]))))
    y = a + w[:, 0] + 0.5 * w[:, 1] + rng.standard_normal(n)
    df = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "W3": w[:, 2], "A": a, "Y": y})
    res = cleverly.CausalStudy(df, design=cleverly.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))).estimate(
        cleverly.ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(),
        q_bounds=(float(y.min()) - 1, float(y.max()) + 1), random_state=r)
    b = res.sensitivity.marginal_bounds(gamma=gammas)
    f = b.to_frame()
    for g, row in zip(gammas, b.rows):
        rows.append({"rep": r, "gamma": g, "lower": row.lower, "upper": row.upper,
                     "truth_lower": 1 - k(g), "truth_upper": 1 + k(g)})
    if r == 0:
        print(f.to_string())
out = pd.DataFrame(rows)
agg = out.groupby("gamma").agg(lower=("lower", "mean"), lower_sd=("lower", "std"), upper=("upper", "mean"),
                               upper_sd=("upper", "std"), truth_lower=("truth_lower", "first"), truth_upper=("truth_upper", "first"))
agg["z_lower"] = (agg.lower - agg.truth_lower) / (agg.lower_sd / np.sqrt(reps))
agg["z_upper"] = (agg.upper - agg.truth_upper) / (agg.upper_sd / np.sqrt(reps))
print(agg.round(4).to_string())
