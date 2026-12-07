"""X176 probe p08: binary marginal bounds against the population sharp bound, and E-value path agreement.

Law: W1, W2 ~ N(0,1); A ~ Bern(expit(0.6 W1)); Y ~ Bern(expit(-0.4 + 0.9 A + 0.7 W1 - 0.5 W2)).
Population sharp arm bounds (Dorn-Guo-Kallus binary closed form, also validation-methods.md):
upper E[Y(1)] = E[A mu1 + (1-A) min(G mu1, 1 - (1 - mu1)/G)], lower with max(mu1/G, 1 - G(1 - mu1));
arm 0 symmetric; ATE ends are the componentwise differences. Truth by Monte Carlo over 4M rows.
Also: evalue() on an ATE fit (derived RR) vs on an RR fit of the same data (reported RR).
Usage: python p08_binary_truth_and_paths.py N REPS
"""
import sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.sensitivity import evalue

warnings.simplefilter("ignore")
n, reps = int(sys.argv[1]), int(sys.argv[2])
ex = lambda x: 1 / (1 + np.exp(-x))
G = (1.0, 1.5, 2.0, 3.0)


def truth():
    rng = np.random.default_rng(99)
    w = rng.standard_normal((4_000_000, 2))
    e = ex(0.6 * w[:, 0])
    out = {}
    for g in G:
        m1 = ex(-0.4 + 0.9 + 0.7 * w[:, 0] - 0.5 * w[:, 1])
        m0 = ex(-0.4 + 0.7 * w[:, 0] - 0.5 * w[:, 1])
        up = lambda m: np.minimum(g * m, 1 - (1 - m) / g)
        lo = lambda m: np.maximum(m / g, 1 - g * (1 - m))
        u1 = np.mean(e * m1 + (1 - e) * up(m1)); l1 = np.mean(e * m1 + (1 - e) * lo(m1))
        u0 = np.mean((1 - e) * m0 + e * up(m0)); l0 = np.mean((1 - e) * m0 + e * lo(m0))
        out[g] = (l1 - u0, u1 - l0)
    return out


T = truth()
rows, cover, paths = [], {g: 0 for g in G}, []
for r in range(reps):
    rng = np.random.default_rng(r)
    w = rng.standard_normal((n, 2))
    a = rng.binomial(1, ex(0.6 * w[:, 0]))
    y = rng.binomial(1, ex(-0.4 + 0.9 * a + 0.7 * w[:, 0] - 0.5 * w[:, 1])).astype(float)
    df = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": y})
    study = cleverly.CausalStudy(df, design=cleverly.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2")))
    kw = dict(outcome_learner=LogisticRegression(C=1e6), treatment_learner=LogisticRegression(C=1e6), random_state=r)
    res = study.estimate(cleverly.ATE(), **kw)
    b = res.sensitivity.marginal_bounds(gamma=G)
    for g, row in zip(G, b.rows):
        rows.append((g, row.lower, row.upper))
        cover[g] += row.lower_limit <= T[g][0] and T[g][1] <= row.upper_limit
    if r < 3:
        rr = study.estimate(cleverly.RiskRatio(), **kw)
        e1, e2 = evalue(res), evalue(rr)
        paths.append((round(e1.risk_ratio, 6), round(e2.risk_ratio, 6), e1.approximate, e2.approximate, round(e1.point, 4), round(e2.point, 4)))
out = pd.DataFrame(rows, columns=["gamma", "lower", "upper"])
agg = out.groupby("gamma").agg(["mean", "std"])
for g in G:
    m = agg.loc[g]
    zl = (m[("lower", "mean")] - T[g][0]) / (m[("lower", "std")] / np.sqrt(reps)) if reps > 1 else np.nan
    zu = (m[("upper", "mean")] - T[g][1]) / (m[("upper", "std")] / np.sqrt(reps)) if reps > 1 else np.nan
    print(f"G={g}: truth [{T[g][0]:.4f}, {T[g][1]:.4f}] mean est [{m[('lower','mean')]:.4f}, {m[('upper','mean')]:.4f}] z=({zl:.2f}, {zu:.2f}) set-interval covers truth set {cover[g]}/{reps}")
print("evalue (ATE-derived RR, reported RR, approx flags, E-values):", paths)
