"""X8 remediation: both-wrong limits for the logit MSM (1, a) without W, on L1."""
import numpy as np
from scipy.special import expit, logit

from tests.unit import test_stratified_alternating_design as d

law = d.law
A, W, V, Y, PROBS, FIRST, CELL = d.A, d.W, d.V, d.Y, d.PROBS, d.FIRST, d.CELL
G, Q1, Q0 = d.G, d.Q1, d.Q0


def projection(q1, q0, mass):
    cells = mass[FIRST]
    k = cells.size
    target = np.concatenate([q0[FIRST], q1[FIRST]])
    design = np.column_stack([np.ones(2 * k), np.r_[np.zeros(k), np.ones(k)]])
    weights = np.r_[cells, cells]
    beta = np.zeros(2)
    for _ in range(100):
        m = expit(design @ beta)
        first = m * (1 - m)
        residual = target - m
        score = design.T @ (weights * first * residual)
        curvature = first**2 - residual * first * (1 - 2 * m)
        jac = (design * (weights * curvature)[:, None]).T @ design
        beta = beta + np.linalg.solve(jac, score)
    return beta


def covariate(beta, arm, share, inside):
    m = expit(beta[0] + beta[1] * arm)
    phi = np.column_stack([np.ones_like(W), np.full_like(W, arm)])
    return phi * (m * (1 - m) / share * inside)[:, None]


def limit(p1, p0, g, s):
    inside = (s == V).astype(float)
    mass = np.where(s == V, CELL, 0.0)
    beta = projection(p1, p0, mass)
    for _ in range(200):
        h1, h0 = covariate(beta, 1.0, g, inside), covariate(beta, 0.0, 1.0 - g, inside)
        cov = np.where((A == 1.0)[:, None], h1, h0)
        eps = d._fluctuate(np.where(A == 1.0, p1, p0), cov, np.ones_like(Y))
        s1, s0 = expit(logit(p1) + h1 @ eps), expit(logit(p0) + h0 @ eps)
        new = projection(s1, s0, mass)
        moved = np.max(np.abs(new - beta))
        beta = new
        if moved < 1e-12:
            break
    return beta


constant = np.full_like(W, float(np.sum(PROBS * Y)))
share = np.full_like(W, float(np.sum(PROBS * A)))
for s in law.STRATA:
    mass = np.where(s == V, CELL, 0.0)
    truth = projection(Q1, Q0, mass)
    wrong = limit(constant, constant, share, s)
    right_g = limit(constant, constant, G, s)
    right_q = limit(Q1, Q0, share, s)
    print(s, "truth", truth, "both_wrong", wrong, "g right", right_g, "Q right", right_q)
