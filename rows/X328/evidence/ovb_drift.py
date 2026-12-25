"""X328: the bias of the omitted-variable ends as the covariates grow, in standard errors.

Run in a cleverly-tmle venv: python ovb_drift.py OUT.csv SECONDS JOBS FIT OVERLAP N P
PAIRS=1 in the environment gives the outcome learner every pairwise product of its columns, as the
studies' own learner has. FIT is `rule` (a rule learned in 10 folds, cv evaluation: the `learned_rule` row) or `regime`
(an in-sample stochastic regime: the `regime` row). OVERLAP is `moderate` or `weak`.

Law: W ~ N(0, I_p), logit g = -.4 + c (.4 W1 - .3 W2 + .2 W3) with c = 1 or 2, logit Q = -.5 + .8 A
+ .5 W1 - .4 W2 + .3 W4. The other covariates are noise that the main-terms logistic nuisances
fit. The blip never changes sign, so the learned rule treats everyone and its value is E Q(1, W).
The exception is PAIRS=1 at n = 2,000 with 10 covariates: the learned rule leaves about 1.5% untreated,
and the drift of that fit holds its regret (plan-review.md, finding 4).
SIGNAL=2 in the environment drops W3 and W4 from both models, so that the law fits in the 2 covariates
of the studies' cells and one law can be read at the cell and at the cap.
The truths are quadratures. `drift` is the error of an end less the sample mean of its exact
influence curve, so the first-order noise cancels and few draws give the bias.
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
from cleverly.interventions import LearnedRule, Static, Stochastic
from cleverly.sensitivity import omitted_variable as ov
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

OUT, SECONDS, JOBS, FIT, OVERLAP = (
    sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5],
)
PAIRS = os.environ.get("PAIRS") == "1"
N, P = int(sys.argv[6]), int(sys.argv[7])
SCALE = {"moderate": 1.0, "weak": 2.0}[OVERLAP]
B = SCALE * np.array([0.4, -0.3, 0.2, 0.0])
C = np.array([0.5, -0.4, 0.0, 0.3])
SIGNAL = int(os.environ.get("SIGNAL", "4"))
assert P >= SIGNAL, "the law needs its signal covariates"
B, C = B * (np.arange(4) < SIGNAL), C * (np.arange(4) < SIGNAL)
STRENGTHS = ((0.03, 0.03), (0.3, 0.2))
# Parameter: its weights on the arms (0, 1).
TARGETS = {
    "rule": {"ey_learned_rule[learned rule]": (0.0, 1.0)},
    "regime": {"ey_regime[coin]": (0.3, 0.7), "ate_regime[coin vs always]": (0.3, -0.3)},
}[FIT]


def risk(a, eta):
    return expit(-0.5 + 0.8 * a + eta)


def truths(nodes=100):
    x, w = np.polynomial.hermite_e.hermegauss(nodes)
    w = w / w.sum()
    u, v = np.meshgrid(x, x, indexing="ij")
    omega = np.outer(w, w).ravel()
    z = np.linalg.cholesky(np.array([[B @ B, B @ C], [B @ C, C @ C]])) @ np.vstack(
        [u.ravel(), v.ravel()]
    )
    g, q0, q1 = expit(-0.4 + z[0]), risk(0, z[1]), risk(1, z[1])
    s2 = omega @ (g * q1 * (1 - q1) + (1 - g) * q0 * (1 - q0))
    return {
        k: (omega @ (a * q0 + b * q1), s2, omega @ (a**2 / (1 - g) + b**2 / g))
        for k, (a, b) in TARGETS.items()
    }


TRUTH = truths()


def one(seed):
    rng = np.random.default_rng([3281, seed, N, P, int(SCALE)])
    w = rng.normal(size=(N, P))
    treat, eta = w[:, :4] @ B[:P], w[:, :4] @ C[:P]
    g = expit(-0.4 + treat)
    a = rng.binomial(1, g).astype(float)
    q = risk(a, eta)
    y = rng.binomial(1, q).astype(float)
    frame = pd.DataFrame(w, columns=[f"W{i}" for i in range(P)]).assign(A=a, Y=y)

    def logistic():
        return LogisticRegression(C=np.inf, solver="newton-cholesky", max_iter=200)

    outcome = logistic()
    if PAIRS:
        outcome = make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False), outcome)
    if FIT == "rule":
        options = dict(learned_rule=LearnedRule(), n_folds=10, cv_evaluation=True)
    else:
        coin = Stochastic(lambda x: np.tile([0.3, 0.7], (len(x), 1)), name="coin", density_kind="known")
        options = dict(
            interventions=[Static(1, name="always"), Static(0, name="never"), coin],
            cross_fit=False,
        )
    result = (
        TMLE(outcome_learner=outcome, treatment_learner=logistic(), simultaneous=False,
             random_state=seed, **options)
        .fit(frame, outcome="Y", treatment="A")
        .single()
    )
    rows = []
    for name, (w0, w1) in TARGETS.items():
        psi, s2, nu2 = TRUTH[name]
        weight = np.where(a == 1, w1, w0)
        inverse = weight / np.where(a == 1, g, 1 - g)
        phi = inverse * (y - q) + w0 * risk(0, eta) + w1 * risk(1, eta) - psi
        moment = 2 * (w0**2 / (1 - g) + w1**2 / g) - inverse**2
        scale = np.sqrt(s2 * nu2)
        phi_b = (nu2 * ((y - q) ** 2 - s2) + s2 * (moment - nu2)) / (2 * scale)
        rows.append(dict(estimand=name, strength=0.0, end="point",
                         drift=result[name].psi - psi - phi.mean(), sd=phi.std() / np.sqrt(N)))
        for cf_y, cf_d in STRENGTHS:
            s = np.sqrt(cf_y * cf_d / (1 - cf_d))
            for level in (0.95, 0.975):
                b = ov.omitted_variable_bounds(result, name, cf_y=cf_y, cf_d=cf_d, level=level)
                try:
                    limits = b.ci_lower, b.ci_upper
                except CapabilityError:  # a refused limit has no coverage
                    limits = np.nan, np.nan
                for side, end in ((-1, "lower"), (1, "upper")):
                    curve, target = phi + side * s * phi_b, psi + side * s * scale
                    point = getattr(b, end)
                    limit = limits[0] if side < 0 else limits[1]
                    rows.append(dict(
                        estimand=name, strength=round(s, 4), end=end, level=level,
                        drift=point - target - curve.mean(), sd=curve.std() / np.sqrt(N),
                        covered=np.nan if np.isnan(limit) else float(side * (limit - target) >= 0),
                        se_limit=abs(limit - point), licensed=getattr(b.limit_reading, "licensed", None),
                        status=result[name].support.label,
                    ))
    return [dict(fit=FIT, pairs=PAIRS, overlap=OVERLAP, signal=SIGNAL, n=N, p=P, seed=seed) | r for r in rows]


if __name__ == "__main__":
    start, seed, rows = time.time(), int(os.environ.get("FIRST_SEED", "0")), []
    with Pool(JOBS) as pool:
        while time.time() - start < SECONDS:
            for found in pool.imap_unordered(one, range(seed, seed + JOBS)):
                rows += found
            seed += JOBS
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print(FIT, OVERLAP, N, P, "draws", seed, "seconds", round(time.time() - start))
