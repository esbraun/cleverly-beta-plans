"""Compare limit rules for the end of a binary arm mean, common to rare (X326 plan section 2).

Run in a cleverly-tmle checkout: PYTHONPATH=src python variants.py SECONDS JOBS INTERCEPT N OUT.csv
Two covariates, in-sample logistic nuisances. Each row is one end at one strength; a column is the
one-sided coverage of a rule at .95 or .975:
shipped    the estimate's logit rule read at the moved end
normal     the end, plus or minus z standard errors of the end
transport  the estimate's own multiples of its standard error, carried to the end
mover      the estimate's own interval joined with a symmetric one for the bias term
moverlog   the same, with the interval of the bias term formed on the log scale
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
from cleverly.inference.cluster import influence_variance
from cleverly.sensitivity import omitted_variable as ov
from cleverly.sensitivity._limits import bound_limits
from scipy.special import expit
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression

SECONDS, JOBS, C, N = float(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
STRENGTHS = (0.0305, 0.1054, 0.2739, 0.4629, 0.7071)
RULES = ("shipped", "normal", "transport", "mover", "moverlog")


def law(w1, w2):
    g = expit(0.5 * w1 - 0.3 * w2)
    return g, expit(C + 0.8 + 0.5 * w1 + 0.4 * w2), expit(C + 0.5 * w1 + 0.4 * w2)


def truth():
    x, w = np.polynomial.hermite_e.hermegauss(80)
    w = w / w.sum()
    u, v = np.meshgrid(x, x, indexing="ij")
    o = np.outer(w, w).ravel()
    g, q1, q0 = law(u.ravel(), v.ravel())
    s2 = o @ (g * q1 * (1 - q1) + (1 - g) * q0 * (1 - q0))
    return {
        "ey1": (o @ q1, np.sqrt(s2 * (o @ (1 / g)))),
        "ey0": (o @ q0, np.sqrt(s2 * (o @ (1 / (1 - g))))),
    }


TRUTH = truth()


def one(seed):
    rng = np.random.default_rng([3263, seed, N, int(100 * C) + 10_000])
    w = rng.normal(size=(N, 2))
    g, q1, q0 = law(w[:, 0], w[:, 1])
    a = rng.binomial(1, g)
    y = rng.binomial(1, np.where(a == 1, q1, q0)).astype(float)
    frame = pd.DataFrame(w, columns=["W1", "W2"]).assign(A=a.astype(float), Y=y)
    learner = LogisticRegression(C=np.inf, max_iter=2000)
    result = (
        TMLE(
            outcome_learner=learner,
            treatment_learner=learner,
            cross_fit=False,
            simultaneous=False,
            estimands=("ey1", "ey0"),
            random_state=0,
        )
        .fit(frame, outcome="Y", treatment="A")
        .single()
    )
    events = min(y[a == 1].sum(), y[a == 0].sum())
    rows = []
    for name, (psi, scale) in TRUTH.items():
        estimate, elements = result[name], ov.sensitivity_elements(result, name)
        own, unit = np.asarray(estimate.influence_curve), np.asarray(elements.psi_max_bias)
        lever = estimate.leverage
        factor = 1.0 if lever is None or not lever.scales_variance else lever.multiplier
        se_own, se_unit = (np.sqrt(influence_variance(c, None) * factor) for c in (own, unit))
        for s in STRENGTHS:
            for side in (-1, 1):
                end, target = estimate.psi + side * s * elements.max_bias, psi + side * s * scale
                curve = own + side * s * unit
                se = np.sqrt(influence_variance(curve, None) * factor)
                c = (se_own**2 + s**2 * se_unit**2 - se**2) / 2
                row = {"estimand": name, "strength": s, "end": side, "events": events}
                row |= {"supported": estimate.support.label == "supported"}
                row |= {"error": end - target, "se": se}
                for level in (0.95, 0.975):
                    z = norm.ppf(level)
                    options = {"level": level, "sided": "one"}
                    ref = bound_limits(estimate, psi=estimate.psi, std_error=se_own, **options)
                    d = ref.lower_half_width if side < 0 else ref.upper_half_width
                    ref = bound_limits(estimate, psi=end, std_error=se, **options)
                    old = ref.lower_half_width if side < 0 else ref.upper_half_width
                    b = s * elements.max_bias
                    # Both ends move outward when the bias term is larger, so both read its upper side.
                    logs = b * np.expm1(z * s * se_unit / b)
                    lengths = {"shipped": old, "normal": z * se, "transport": d / se_own * se}
                    for rule, q in (("mover", z * s * se_unit), ("moverlog", logs)):
                        cross = c / (s * se_own * se_unit) * d * q
                        lengths[rule] = np.sqrt(max(0.0, d**2 + q**2 - 2 * cross))
                    for rule, length in lengths.items():
                        row[f"{rule}_{level}"] = side * (target - end) <= length
                        row[f"length_{rule}_{level}"] = length / (z * se)
                rows.append(row)
    return rows


if __name__ == "__main__":
    start, seed, rows = time.time(), 0, []
    with Pool(JOBS) as pool:
        while time.time() - start < SECONDS:
            for found in pool.imap_unordered(one, range(seed, seed + 40), chunksize=5):
                rows += found
            seed += 40
    frame = pd.DataFrame(rows)
    out = frame.groupby(["estimand", "strength", "end"]).mean().round(4)
    spread = frame.groupby(["estimand", "strength", "end"]).error.std()
    out.insert(0, "se_ratio", (out.se / spread).round(4))
    out.insert(0, "bias_sd", (out.error / spread).round(4))
    out = out.drop(columns=["error", "se"]).reset_index()
    means = out.estimand.map({name: round(float(value[0]), 4) for name, value in TRUTH.items()})
    out.insert(0, "mean", means)
    out.insert(0, "draws", seed)
    out.insert(0, "n", N)
    out.to_csv(sys.argv[5], index=False, lineterminator="\n")
