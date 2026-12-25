"""X328: the regret of an estimated optimal rule as the covariates grow, in standard errors.

Run in a cleverly-tmle checkout and venv: PYTHONPATH=. python optimal_drift.py OUT.csv SECONDS JOBS N P
The fit is cell S7 of `learned-rule-ovb-limits` (known treatment mechanism, 10 folds, cv evaluation,
the RM30 law), with P - 2 noise covariates. The outcome learner is main terms and every product of
A with a covariate, unpenalized logistic, correctly specified: 2 P + 1 columns. PAIRS=1 in the environment gives it every
pairwise product of the design instead, as the study's own learner has. The target is the
value of the TRUE optimal rule. `drift` is the error of `ey_optimal_rule` less the sample mean of
its exact influence curve; `covered_*` read the package's limit at each strength against
theta -/+ S sigma nu_sup, the target of the upper end (S7's own truth). `updrift_*` is the drift of
that end, with its estimated scale. It takes out the estimate's influence curve, not the end's.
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
from cleverly.interventions import LearnedRule
from cleverly.sensitivity import omitted_variable as ov
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, PolynomialFeatures

from tests.studies import _learned_rule_law as base
from tests.studies import _learned_rule_ovb_limits_law as rules

OUT, SECONDS, JOBS = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
N, P = int(sys.argv[4]), int(sys.argv[5])
PAIRS = os.environ.get("PAIRS") == "1"
LAW, NAME = "non_exceptional", "ey_optimal_rule[learned rule]"
TRUTH = rules.optimal_truth(LAW)
STRENGTHS = {"default": (0.03, 0.03), "measured": (0.3, 0.2)}


def products(x):
    """The design (A first, then W) with the products of A and each covariate."""
    x = np.asarray(x, dtype=float)
    return np.column_stack([x, x[:, :1] * x[:, 1:]])


def one(seed):
    frame = base.draw(LAW, N, 328_200_000 + seed)
    noise = np.random.default_rng([3284, seed, N, P]).normal(size=(N, P - 2))
    names = [f"X{i}" for i in range(P - 2)]
    frame = pd.concat([frame, pd.DataFrame(noise, columns=names)], axis=1)
    w1, w2 = frame["W1"].to_numpy(), frame["W2"].to_numpy()
    a, y = frame["A"].to_numpy(), frame["Y"].to_numpy()
    g = base.g0(w1, w2)
    columns = PolynomialFeatures(2, interaction_only=True, include_bias=False) if PAIRS else FunctionTransformer(products)
    learner = make_pipeline(
        columns,
        LogisticRegression(C=np.inf, solver="newton-cholesky", max_iter=200),
    )
    result = (
        TMLE(learned_rule=LearnedRule(), n_folds=10, cv_evaluation=True, g_bounds="auto",
             estimands=["ey_optimal_rule"], outcome_learner=learner, random_state=seed)
        .fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", *names],
             treatment_probabilities=np.column_stack([1 - g, g]))
        .single()
    )
    best = (base.blip(LAW, w1) > 0).astype(float)
    q = base.qbar0(best, w1, w2, LAW)
    inside = np.where(best == 1, g, 1 - g)
    phi = (a == best) / inside * (y - q) + q - TRUTH.value
    estimate = result[NAME]
    row = dict(pairs=PAIRS, n=N, p=P, seed=seed, drift=estimate.psi - TRUTH.value - phi.mean(),
               sd=phi.std() / np.sqrt(N), status=estimate.support.label,
               ci_covers=float(estimate.ci[0] <= TRUTH.value <= estimate.ci[1]))
    for label, (cf_y, cf_d) in STRENGTHS.items():
        shift = np.sqrt(cf_y * cf_d / (1 - cf_d) * TRUTH.sigma2 * TRUTH.nu2_sup)
        for level in (0.95, 0.975):
            b = ov.omitted_variable_bounds(result, NAME, cf_y=cf_y, cf_d=cf_d, level=level)
            row[f"updrift_{label}"] = b.upper - TRUTH.value - shift - phi.mean()
            try:
                row[f"covered_upper_{label}_{level}"] = float(b.ci_upper >= TRUTH.value + shift)
            except CapabilityError:
                row[f"covered_upper_{label}_{level}"] = np.nan
            row[f"licensed_{label}_{level}"] = getattr(b.limit_reading, "licensed", None)
    return row


if __name__ == "__main__":
    start, seed, rows = time.time(), int(os.environ.get("FIRST_SEED", "0")), []
    with Pool(JOBS) as pool:
        while time.time() - start < SECONDS:
            rows += pool.map(one, range(seed, seed + JOBS))
            seed += JOBS
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print("optimal", N, P, "draws", seed, "seconds", round(time.time() - start))
