import time

import numpy as np
from scipy.special import expit, logit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import DRTMLE
from tests import discrete_law_mar_multi as law
from tests.studies.mar_arm_indexed_laws import LawOutcome, LawResponse, LawTreatment, sample

G_BOUNDS = (0.01, 0.99)
M_BOUND = 0.01


def logistic_tilt(y, offset, covariates, weights, iterations=100):
    """Weighted logistic MLE of y on covariates with an offset and no intercept."""
    h = np.asarray(covariates, dtype=float).reshape(len(y), -1)
    eps = np.zeros(h.shape[1])
    for _ in range(iterations):
        p = expit(offset + h @ eps)
        score = h.T @ (weights * (y - p))
        info = (h * (weights * p * (1 - p))[:, None]).T @ h
        step = np.linalg.solve(info, score)
        eps = eps + step
        if np.max(np.abs(step)) < 1e-14:
            break
    return eps


def one_indicator(frame, label, *, mu, pi, rounds=60):
    """Steps 1-5 of Diaz and van der Laan (2017), pp. 18-20, for the indicator 1{A = label}."""
    w = np.rint(frame["W"].to_numpy(dtype=float)).astype(int)
    a = (frame["A"].to_numpy() == label).astype(float)
    delta = frame["Delta"].to_numpy(dtype=float)
    y = np.nan_to_num(frame["Y"].to_numpy(dtype=float))
    col = law.LABELS.index(label)
    q = mu[w, col].copy()  # Q(1, W), then Q*(1, W)
    g = law.G[w, col].copy()
    m = pi[w, col].copy()
    complete = (a == 1) & (delta == 1)
    at_arm = a == 1

    def reductions(q, g, m):
        gb = np.clip(g, *G_BOUNDS)
        mb = np.clip(m, M_BOUND, 1.0)
        x = q.reshape(-1, 1)
        gamma_a = LogisticRegression(C=1e6, max_iter=2000).fit(x, a).predict_proba(x)[:, 1]
        gamma_m = (
            LogisticRegression(C=1e6, max_iter=2000)
            .fit(x[at_arm], delta[at_arm])
            .predict_proba(x)[:, 1]
        )
        r_a = LinearRegression().fit(x, (a - gb) / gb).predict(x)
        r_m = LinearRegression().fit(x[at_arm], ((delta - mb) / (gb * mb))[at_arm]).predict(x)
        joint = (g * m).reshape(-1, 1)
        e = LinearRegression().fit(joint[complete], (y - q)[complete]).predict(joint)
        return gamma_a, gamma_m, r_a, r_m, e

    red = reductions(q, g, m)
    moved = {"Y": 0.0, "M": 0.0, "A": 0.0}
    for _ in range(rounds):
        gamma_a, gamma_m, r_a, r_m, e = red
        gb = np.clip(g, *G_BOUNDS)
        mb = np.clip(m, M_BOUND, 1.0)
        w2 = r_a / (np.clip(gamma_a, *G_BOUNDS) * np.clip(gamma_m, M_BOUND, 1.0))
        w2 = w2 + r_m / np.clip(gamma_m, M_BOUND, 1.0)
        h = np.column_stack([1 / (gb * mb), w2])
        eps_y = logistic_tilt(y, logit(q), h, complete.astype(float))
        q = expit(logit(q) + h @ eps_y)
        z = e / (gb * mb)
        eps_m = logistic_tilt(delta, logit(m), z, at_arm.astype(float))
        m = expit(logit(m) + z * eps_m[0])
        z_a = e / gb
        eps_a = logistic_tilt(a, logit(g), z_a, np.ones_like(a))
        g = expit(logit(g) + z_a * eps_a[0])
        moved["Y"] += float(np.abs(eps_y).sum())
        moved["M"] += float(np.abs(eps_m).sum())
        moved["A"] += float(np.abs(eps_a).sum())
        red = reductions(q, g, m)
        if max(np.abs(eps_y).max(), abs(eps_m[0]), abs(eps_a[0])) < 1e-13:
            break
    psi = float(np.mean(q))
    gamma_a, gamma_m, r_a, r_m, e = red
    gb = np.clip(g, *G_BOUNDS)
    mb = np.clip(m, M_BOUND, 1.0)
    w2 = r_a / (np.clip(gamma_a, *G_BOUNDS) * np.clip(gamma_m, M_BOUND, 1.0))
    w2 = w2 + r_m / np.clip(gamma_m, M_BOUND, 1.0)
    d_star = a * delta / (gb * mb) * (y - q) + q - psi
    d_a = e / gb * (a - gb)
    d_m = a * e / (gb * mb) * (delta - mb)
    d_y = a * delta * w2 * (y - q)
    return psi, d_star - d_a - d_m - d_y, moved


def fit(frame, *, mu, pi):
    est = DRTMLE(
        randomized=True,
        cross_fit=False,
        outcome_learner=LawOutcome(law.LAW, mu=mu),
        treatment_learner=LawTreatment(law.LAW),
        missingness_learner=LawResponse(law.LAW, pi=pi),
        reduced_outcome_learner=LinearRegression(),
        reduced_treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
        estimands=("ey",),
        simultaneous=False,
        random_state=0,
        tol=1e-10,
        max_outer=40,
        g_bounds=G_BOUNDS,
        nuisance_bound=M_BOUND,
    )
    return est.fit(frame, outcome="Y", treatment="A", covariates=["W"], delta="Delta").single()


frame = sample(law.LAW, 600, 11)
for tag, mu, pi in (("outcome", law.WRONG_Q, law.PI), ("observation", law.Q, (law.PI + law.WRONG_PI) / 2)):
    t = time.perf_counter()
    r = fit(frame, mu=mu, pi=pi)
    print(tag, "fit", time.perf_counter() - t, r.repeats[0].fluctuations["mean"].reduction.exit_reason)
    for label in law.LABELS:
        psi, curve, moved = one_indicator(frame, label, mu=mu, pi=pi)
        est = r.estimates[f"ey[{label}]"]
        print(
            f"  {label}: gap {abs(est.psi - psi):.3e} curve {np.max(np.abs(np.asarray(est.influence_curve) - curve)):.3e} moved {moved}"
        )
t = time.perf_counter()
one_indicator(frame, "low", mu=law.WRONG_Q, pi=law.PI)
print("ref", time.perf_counter() - t)
