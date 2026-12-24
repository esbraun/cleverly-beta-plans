"""X326 pilot: one-sided coverage of the plain omitted-variable limits, as shipped and repaired.

Run in a cleverly-tmle checkout: PYTHONPATH=src python pilot.py SECONDS OUT.parquet N P FOLDS
FOLDS is a comma list, 0 for in sample. A trailing ADAPTIVE swaps in the nonlinear law and the
cross-validated spline learners of plan section 5 (N(0, 1) indices sin and cos of W0). pilot.csv holds the summary of the runs of 2026-12-24 at
cleverly-tmle 856bc1a3. Column prefixes: c = shipped limit, w = normal limit at the same standard
error, m = the repair of plan section 2. l and u are the lower and upper ends.
"""

import os
import sys
import time
import warnings

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
warnings.filterwarnings("ignore")
from multiprocessing import Pool

import numpy as np
import pandas as pd
from cleverly.estimators import TMLE
from cleverly.exceptions import CapabilityError
from cleverly.inference.cluster import influence_variance
from cleverly.sensitivity import omitted_variable as ov
from cleverly.sensitivity._limits import bound_limits
from scipy import stats
from scipy.special import expit
from sklearn.linear_model import (
    LinearRegression,
    LogisticRegression,
    LogisticRegressionCV,
    RidgeCV,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer

SECONDS, OUT, N, P = float(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
FOLDS = [int(item) for item in sys.argv[5].split(",")]
ADAPTIVE = sys.argv[6:] == ["ADAPTIVE"]
G0 = -0.4
B = np.r_[0.4, -0.3, 0.2, np.zeros(P)][:P]
C = np.r_[0.5, -0.4, 0.0, 0.3, np.zeros(P)][:P]
STRENGTHS = ((0.03, 0.03), (0.3, 0.2), (0.5, 0.3), (0.5, 0.5))
LEVELS = {0.95: stats.norm.ppf(0.95), 0.975: stats.norm.ppf(0.975)}
FAMILIES = ("gaussian", "binomial")


def mean(family, a, eta):
    return expit(-0.5 + 0.8 * a + eta) if family == "binomial" else 1 + 1.0 * a + eta


def indices(w):
    """The propensity and outcome indices of each row."""
    if ADAPTIVE:
        return (
            0.5 * np.sin(1.5 * w[:, 0]) - 0.3 * w[:, 1],
            0.6 * np.cos(1.5 * w[:, 0]) + 0.4 * w[:, 1],
        )
    return w @ B, w @ C


def truth(family, nodes=80):
    """Each parameter and its maximal bias at unit strength, by quadrature on two normals."""
    x, w = np.polynomial.hermite_e.hermegauss(nodes)
    w = w / w.sum()
    u, v = np.meshgrid(x, x, indexing="ij")
    omega, z = np.outer(w, w).ravel(), np.vstack([u.ravel(), v.ravel()])
    if ADAPTIVE:
        z = np.vstack(indices(z.T))
    else:
        z = np.linalg.cholesky(np.array([[B @ B, B @ C], [B @ C, C @ C]])) @ z
    g, q1, q0 = expit(G0 + z[0]), mean(family, 1, z[1]), mean(family, 0, z[1])
    p = omega @ g
    s2 = 1.0 if family == "gaussian" else omega @ (g * q1 * (1 - q1) + (1 - g) * q0 * (1 - q0))
    psi = {
        "ate": omega @ (q1 - q0),
        "att": omega @ (g * (q1 - q0)) / p,
        "atc": omega @ ((1 - g) * (q1 - q0)) / (1 - p),
        "ey1": omega @ q1,
        "ey0": omega @ q0,
    }
    nu2 = {
        "ate": omega @ (1 / g + 1 / (1 - g)),
        "att": (p + omega @ (g**2 / (1 - g))) / p**2,
        "atc": ((1 - p) + omega @ ((1 - g) ** 2 / g)) / (1 - p) ** 2,
        "ey1": omega @ (1 / g),
        "ey0": omega @ (1 / (1 - g)),
    }
    return {name: (psi[name], np.sqrt(s2 * nu2[name])) for name in psi}


TRUTH = {family: truth(family) for family in FAMILIES}


def fit(family, folds, seed):
    rng = np.random.default_rng([3262, seed, N, P])
    w = rng.normal(size=(N, P))
    treat, out = indices(w)
    a = rng.binomial(1, expit(G0 + treat)).astype(float)
    m = mean(family, a, out)
    y = m + rng.normal(size=N) if family == "gaussian" else rng.binomial(1, m).astype(float)
    frame = pd.DataFrame(w, columns=[f"W{i}" for i in range(P)]).assign(A=a, Y=y)
    options = {"cross_fit": False} if folds == 0 else {"cross_fit": True, "n_folds": folds}
    if family == "gaussian":
        options["q_bounds"] = (-40.0, 45.0)

    def logistic():
        if ADAPTIVE:
            grid = np.logspace(-2, 3, 8)
            penalized = LogisticRegressionCV(Cs=grid, cv=5, max_iter=1000, scoring="neg_log_loss")
            return make_pipeline(SplineTransformer(n_knots=5, knots="quantile"), penalized)
        return LogisticRegression(C=np.inf, max_iter=2000)

    def linear():
        if ADAPTIVE:
            ridge = RidgeCV(alphas=np.logspace(-3, 2, 8), cv=5)
            return make_pipeline(SplineTransformer(n_knots=5, knots="quantile"), ridge)
        return LinearRegression()

    result = (
        TMLE(
            outcome_learner=linear() if family == "gaussian" else logistic(),
            treatment_learner=logistic(),
            simultaneous=False,
            estimands=("ate", "att", "atc", "ey1", "ey0"),
            random_state=0,
            **options,
        )
        .fit(frame, outcome="Y", treatment="A")
        .single()
    )
    # The root mean squared errors of the ATE's representer and of the outcome regression.
    nuisance = result.repeats[0].nuisance
    g, ghat = expit(G0 + treat), nuisance.propensity.values[:, 1]
    q = nuisance.outcome.observed * (85.0 if family == "gaussian" else 1.0)
    q = q - (40.0 if family == "gaussian" else 0.0)
    alpha = np.where(a == 1, 1 / ghat - 1 / g, 1 / (1 - ghat) - 1 / (1 - g))
    return result, np.sqrt(np.mean(alpha**2)), np.sqrt(np.mean((q - m) ** 2))


def one(key):
    family, folds, seed = key
    result, error_alpha, error_q = fit(family, folds, seed)
    rows = []
    for name, (psi, scale) in TRUTH[family].items():
        try:
            elements, estimate = ov.sensitivity_elements(result, name), result[name]
        except CapabilityError:  # a nonpositive nu^2
            rows.append(dict(family=family, folds=folds, n=N, p=P, seed=seed, estimand=name))
            continue
        lever = estimate.leverage
        factor = 1.0 if lever is None or not lever.scales_variance else lever.multiplier
        own = np.asarray(estimate.influence_curve)
        for cf_y, cf_d in STRENGTHS:
            s = np.sqrt(cf_y * cf_d / (1 - cf_d))
            low, high = psi - s * scale, psi + s * scale
            bias = s * np.asarray(elements.psi_max_bias)
            v_own, v_bias = influence_variance(own, None), influence_variance(bias, None)
            cov = (influence_variance(own + bias, None) - v_own - v_bias) / 2
            r = cov / np.sqrt(v_own * v_bias)
            se_low = np.sqrt((v_own + v_bias - 2 * cov) * factor)
            se_high = np.sqrt((v_own + v_bias + 2 * cov) * factor)
            row = dict(family=family, folds=folds, n=N, p=P, seed=seed, estimand=name)
            row.update(strength=round(s, 4), status=estimate.support.label)
            row.update(error_alpha=error_alpha, error_q=error_q)
            for level, z in LEVELS.items():
                b = ov.omitted_variable_bounds(result, name, cf_y=cf_y, cf_d=cf_d, level=level)
                read = bound_limits(
                    estimate,
                    level=level,
                    sided="one",
                    psi=estimate.psi,
                    std_error=np.sqrt(v_own * factor),
                    influence_curve=own,
                )
                down, up = estimate.psi - read.lower, read.upper - estimate.psi
                q = z * np.sqrt(v_bias * factor)
                m_low = b.lower - np.sqrt(max(0.0, down**2 + q**2 - 2 * r * down * q))
                m_high = b.upper + np.sqrt(max(0.0, up**2 + q**2 + 2 * r * up * q))
                row[f"cl{level}"], row[f"cu{level}"] = b.ci_lower <= low, b.ci_upper >= high
                row[f"wl{level}"] = b.lower - z * se_low <= low
                row[f"wu{level}"] = b.upper + z * se_high >= high
                row[f"ml{level}"], row[f"mu{level}"] = m_low <= low, m_high >= high
            row.update(error_l=b.lower - low, error_u=b.upper - high, se_l=se_low, se_u=se_high)
            rows.append(row)
    return rows


if __name__ == "__main__":
    start, seed, rows = time.time(), int(os.environ.get("FIRST_SEED", "0")), []
    with Pool(4) as pool:
        # Whole seeds in small batches, so every cell has the same draws and the clock is read.
        while time.time() - start < SECONDS:
            batch = [(f, k, s) for s in range(seed, seed + 8) for f in FAMILIES for k in FOLDS]
            for found in pool.imap_unordered(one, batch):
                rows += found
            seed += 8
    frame = pd.DataFrame(rows)
    frame.to_parquet(OUT)
    print(N, P, FOLDS, seed, "draws", frame["status"].value_counts().to_dict())
