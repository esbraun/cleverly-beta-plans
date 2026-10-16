# Run from the cleverly-tmle clone: .venv/bin/python -I -c "import sys; sys.path[:0]=['.','src']; exec(open('../cleverly-beta-plans/reviews/x58/x58b/<script>').read())"
"""X58b plan probe: three-arm and weighted per-arm OAT stacks on quadrature grids.

Reports the stacked against the shipped SD for every three-arm estimand, the weighted
binary law (W1-step weight), and the share of each term.
"""

import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from numpy.polynomial.legendre import leggauss
from scipy.special import expit, logit

from cleverly.estimators._oat_stack import ArmDesign, StackProblem, corrected_curves
from cleverly.learners import ParametricMechanism, ParametricOutcome
from tests.studies import oat_per_arm_laws as laws
from tests.studies.oat_parametric_quadrature import _solve_fluctuation

ALPHA = 0.9995


def nodes3(n):
    p, w = hermegauss(n)
    w = w / w.sum()
    mesh = np.meshgrid(p, p, p, indexing="ij")
    cov = np.column_stack([m.ravel() for m in mesh])
    mass = (w[:, None, None] * w[None, :, None] * w[None, None, :]).ravel()
    return cov, mass


def half_line_nodes(n_leg, n_her):
    x, wx = leggauss(n_leg)
    half = 4.5
    pos = half * (x + 1.0)
    w1 = np.concatenate([-pos[::-1], pos])
    m1 = np.concatenate([wx[::-1], wx]) * half * np.exp(-0.5 * w1**2) / np.sqrt(2 * np.pi)
    p, w = hermegauss(n_her)
    w = w / w.sum()
    a, b, c = np.meshgrid(w1, p, p, indexing="ij")
    cov = np.column_stack([a.ravel(), b.ravel(), c.ravel()])
    mass = (m1[:, None, None] * w[None, :, None] * w[None, None, :]).ravel()
    return cov, mass / mass.sum()


def population(law, cov, mass, weight=None, bounds=laws.G_BOUNDS):
    k = law.k
    g = law.mechanism(cov[:, 0], cov[:, 2])
    parts = []
    for a in range(k):
        q = law.outcome_probability(a, cov[:, 0], cov[:, 1])
        for y in (0, 1):
            cell = mass * g[:, a] * (q if y else 1 - q)
            parts.append((cov, np.full(mass.size, a), np.full(mass.size, float(y)), cell))
    W = np.concatenate([p[0] for p in parts])
    A = np.concatenate([p[1] for p in parts])
    Y = np.concatenate([p[2] for p in parts])
    M = np.concatenate([p[3] for p in parts])
    M = M / M.sum()
    w = np.ones_like(M) if weight is None else weight(W[:, 0])
    w = w / (M @ w)  # mean one under P
    tilt = M * w

    def block(arm_code):
        if k == 2:
            return arm_code[:, None].astype(float)
        return np.column_stack([(arm_code == j).astype(float) for j in range(1, k)])

    om = ParametricOutcome("arm_interactions", arm_columns=k - 1)
    om.fit(np.column_stack([block(A), W]), Y, sample_weight=tilt)
    beta = om.coef_
    tmpl = ParametricMechanism(3)
    designs, gammas, eps, psis = [], [], [], []
    for a in range(k):
        xa = om.design_matrix(np.column_stack([block(np.full(A.size, a)), W]))
        q = expit(xa @ beta)
        ind = (A == a).astype(float)
        mech = ParametricMechanism(3).fit(q[:, None], ind, sample_weight=tilt)
        gg = mech.predict(q[:, None])
        clever = 1 / np.clip(gg, *bounds)
        level = logit(np.clip(q, 1 - ALPHA, ALPHA))
        e = _solve_fluctuation(ind, Y, level, clever, tilt / tilt.sum(), ALPHA)
        targ = np.clip(expit(level + e * clever), 1 - ALPHA, ALPHA)
        designs.append(ArmDesign(xa, ind, tmpl.design_matrix, tmpl.derivative, bounds))
        gammas.append(mech.coef_)
        eps.append(e)
        psis.append(float(tilt @ targ / tilt.sum()))
    prob = StackProblem(om.design_matrix(np.column_stack([block(A), W])), Y, designs, ALPHA, mass=tilt)
    theta = prob.pack(beta, gammas, eps, psis)
    sol = corrected_curves(prob, theta)
    stacked = sol.curves * w[:, None]  # weighted curve: w_i * (-A_w^{-1} U_i)
    targeted = prob.targeted(theta)
    shipped = np.empty_like(stacked)
    for j, d in enumerate(designs):
        gamma = theta[prob.slices[f"gamma[{j}]"]]
        qq = expit(d.features @ beta)
        cl = 1 / np.clip(expit(d.basis(qq) @ gamma), *d.bounds)
        shipped[:, j] = w * (d.indicator * cl * (Y - targeted[:, j]) + targeted[:, j] - psis[j])
    psi_obs = float(tilt @ Y / tilt.sum())
    obs = w * (Y - psi_obs)
    return M, np.array(psis), psi_obs, stacked, shipped, obs, eps


def sd(M, c):
    return float(np.sqrt(M @ c**2))


def report(name, M, psis, psi_obs, stacked, shipped, obs, eps):
    k = stacked.shape[1]
    print(name, "eps", np.round(eps, 4), "psi", np.round(psis, 4), "psi_obs", round(psi_obs, 4))
    rows = {}
    for a in range(k):
        rows[f"ey[{a}]"] = (stacked[:, a], shipped[:, a])
    for a in range(1, k):
        rows[f"ate[{a} vs 0]"] = (stacked[:, a] - stacked[:, 0], shipped[:, a] - shipped[:, 0])
        rr = lambda c: c[:, a] / psis[a] - c[:, 0] / psis[0]
        rows[f"logrr[{a} vs 0]"] = (rr(stacked), rr(shipped))
    rows["par[0]"] = (obs - stacked[:, 0], obs - shipped[:, 0])
    paf = lambda c: -c[:, 0] / psi_obs + psis[0] * obs / psi_obs**2
    rows["paf[0]"] = (paf(stacked), paf(shipped))
    for key, (s, h) in rows.items():
        print(f"  {key}: stacked {sd(M, s):.4f} shipped {sd(M, h):.4f} ratio {sd(M, h) / sd(M, s):.3f}")
    corr = np.corrcoef(np.sqrt(M)[:, None] * stacked, rowvar=False)
    print("  arm-curve correlation (stacked):", np.round(corr[np.triu_indices(k, 1)], 3))


for n in (20, 26):
    cov, mass = nodes3(n)
    out = population(laws.THREE_ARM_ACTIVE, cov, mass)
    report(f"three_arm_active nodes={n}", *out)

cov, mass = half_line_nodes(60, 20)
out = population(laws.BINARY_ACTIVE, cov, mass, weight=laws.weight)
report("binary_active weighted (W1 step) leg=60", *out)
cov, mass = half_line_nodes(80, 24)
out = population(laws.BINARY_ACTIVE, cov, mass, weight=laws.weight)
report("binary_active weighted (W1 step) leg=80", *out)
out = population(laws.BINARY_ACTIVE, cov, mass)
report("binary_active unweighted on the same grid", *out)
