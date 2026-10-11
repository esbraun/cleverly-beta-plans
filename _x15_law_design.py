"""X15 study law design: truths by quadrature and the both-wrong control's population bias."""

import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from numpy.polynomial.legendre import leggauss
from scipy.optimize import minimize
from scipy.special import expit


def grid(nh=200, nl=60):
    x, w = hermegauss(nh)
    w = w / w.sum()
    u, v = leggauss(nl)
    v = v / v.sum()
    W1, W3 = np.meshgrid(x, u, indexing="ij")
    P = np.outer(w, v)
    rows = []
    for w2 in (0.0, 1.0):
        rows.append((W1.ravel(), np.full(W1.size, w2), W3.ravel(), 0.5 * P.ravel()))
    return [np.concatenate(c) for c in zip(*rows)]


def q0(a, w1, w2, w3):
    return expit(-0.5 + 0.8 * a + 0.9 * w1 - 0.6 * w1**2 + 0.5 * w2 + 0.8 * a * w2 + 0.7 * a * w3)


def g0(w2, low=0.25, high=0.70):
    return np.where(w2 == 1.0, high, low)


def population_logit(design, y, weight):
    def loss(beta):
        eta = design @ beta
        return -np.sum(weight * (y * eta - np.logaddexp(0, eta)))

    def grad(beta):
        eta = design @ beta
        return -design.T @ (weight * (y - expit(eta)))

    res = minimize(loss, np.zeros(design.shape[1]), jac=grad, method="BFGS", options={"gtol": 1e-12, "maxiter": 10000})
    return res.x


def control_bias(low, high):
    w1, w2, w3, p = grid()
    truth = np.sum(p * (q0(1, w1, w2, w3) - q0(0, w1, w2, w3)))
    g = g0(w2, low, high)
    rows_a, rows_p, rows_y = [], [], []
    designs = []
    weights = []
    ys = []
    for a in (0.0, 1.0):
        pa = np.where(a == 1.0, g, 1 - g)
        qa = q0(a, w1, w2, w3)
        X = np.column_stack([np.ones_like(w1), np.full_like(w1, a), w1, w2, w3])
        # Y=1 rows and Y=0 rows with weights
        designs += [X, X]
        weights += [p * pa * qa, p * pa * (1 - qa)]
        ys += [np.ones_like(w1), np.zeros_like(w1)]
    beta = population_logit(np.vstack(designs), np.concatenate(ys), np.concatenate(weights))
    X1 = np.column_stack([np.ones_like(w1), np.ones_like(w1), w1, w2, w3])
    X0 = np.column_stack([np.ones_like(w1), np.zeros_like(w1), w1, w2, w3])
    psi_wrong = np.sum(p * (expit(X1 @ beta) - expit(X0 @ beta)))
    # efficiency SD of the ATE at the true law (known-g model and full model agree for ATE)
    q1, q00 = q0(1, w1, w2, w3), q0(0, w1, w2, w3)
    var = np.sum(p * (q1 * (1 - q1) / g + q00 * (1 - q00) / (1 - g) + (q1 - q00 - truth) ** 2))
    # known-g TMLE with the wrong Q: variance of D*(Q_inf, g0)
    qw1, qw0 = expit(X1 @ beta), expit(X0 @ beta)
    # E[(A/g (Y - Qw1) - (1-A)/(1-g)(Y - Qw0) + Qw1 - Qw0 - psi)^2]
    e_resid1 = q1 * (1 - q1) + (q1 - qw1) ** 2
    e_resid0 = q00 * (1 - q00) + (q00 - qw0) ** 2
    blip = qw1 - qw0 - truth  # psi of known-g TMLE is the truth
    cross1 = (q1 - qw1)
    cross0 = (q00 - qw0)
    var_wrong = np.sum(p * (e_resid1 / g + e_resid0 / (1 - g) + blip**2 + 2 * blip * (cross1 - cross0)))
    return truth, psi_wrong, psi_wrong - truth, np.sqrt(var), np.sqrt(var_wrong)


for low, high in ((0.25, 0.70), (0.2, 0.8)):
    truth, psi, bias, sd, sdw = control_bias(low, high)
    n = 2000
    margin = 0.25 * sdw / np.sqrt(n)
    print(f"g=({low},{high}) truth={truth:.6f} psi_wrong={psi:.6f} bias={bias:.6f} eff_sd={sd:.4f} "
          f"knownQwrong_sd={sdw:.4f} margin(0.25*sd/sqrt n)={margin:.5f} ratio={abs(bias)/margin:.2f}")
