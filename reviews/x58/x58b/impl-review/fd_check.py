"""Independent FD check of the cross-fitted V-fold stack (X58b1 implementation review).

1. Seed search: pick a sample with no row near any kink (g_bounds, alpha, outer re-shrink,
   basis clip) at any fold's fits.
2. Jacobian: analytic A_n against a Richardson central FD of P_n U, block-relative gaps.
3. Curve: -A_FD^{-1} U_i against corrected_curves.
4. Empirical influence: refit the *estimator* with weight 1 +/- d on row i and compare
   n * dpsi/dd with the reported influence curve (independent of the stack code).
"""
import sys, warnings, time
import numpy as np
from scipy.special import expit, logit
from cleverly.estimators import CTMLE
from cleverly.estimators._oat_stack import fitted_stack, corrected_curves
from cleverly.learners import ParametricMechanism, ParametricOutcome
from tests.studies import oat_per_arm_laws as laws

COV = ["W1", "W2", "W3"]

def fit(frame, weights=None, seed=0):
    est = CTMLE(strategy="oat", outcome_learner=ParametricOutcome(), treatment_learner=ParametricMechanism(),
                cross_fit=True, n_folds=5, simultaneous=False, estimands=("ey0", "ey1", "ate"),
                g_bounds=laws.G_BOUNDS, max_iter=200, tol=1e-12, random_state=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        kw = {} if weights is None else {"weights": "wt"}
        if weights is not None:
            frame = frame.assign(wt=weights)
        return est.fit(frame, outcome="Y", treatment="A", covariates=COV, **kw).single()

def margins(stack):
    p, th = stack.problem, stack.theta
    out = []
    for j, arm in enumerate(p.arms):
        lo, hi = arm.bounds
        for k in range(p.n_folds):
            s = p._arm_state(th, j, k)
            held = p.held[k] > 0
            lg = logit(np.clip(s.mechanism, 1e-300, 1 - 1e-16))
            m_g = np.min(np.abs(np.r_[lg[held] - logit(lo), lg[held] - logit(hi)]))
            lq = logit(s.q)
            m_a = np.min(np.abs(np.r_[lq[held] - logit(1 - p.alpha), lq[held] - logit(p.alpha)]))
            raw = s.level + th[p.slices[f"eps[{j}]"]][0] * s.clever
            m_o = np.min(np.abs(np.r_[raw[held] - logit(1 - p.alpha), raw[held] - logit(p.alpha)]))
            m_b = np.min(np.abs(np.r_[lq - logit(1e-6), lq - logit(1 - 1e-6)]))
            out.append((m_g, m_a, m_o, m_b))
    return np.min(np.array(out), axis=0)

def central(p, th, step):
    num = np.zeros((p.dimension, p.dimension))
    for c in range(th.size):
        h = step * max(1.0, abs(th[c]))
        up, dn = th.copy(), th.copy(); up[c] += h; dn[c] -= h
        num[:, c] = p.mass @ (p.rows(up) - p.rows(dn)) / (2 * h)
    return num

def rich(p, th, step):
    return (4 * central(p, th, step / 2) - central(p, th, step)) / 3

def main():
    best = None
    for seed in range(int(sys.argv[1]) if len(sys.argv) > 1 else 8):
        frame = laws.BINARY_ACTIVE.sample(1500, 100 + seed)[0]
        r = fit(frame)
        m = margins(fitted_stack(r))
        print(f"sample seed {100+seed}: min logit margins g={m[0]:.3g} alpha={m[1]:.3g} outer={m[2]:.3g} basis={m[3]:.3g}", flush=True)
        score = min(m)
        if best is None or score > best[0]:
            best = (score, seed, frame, r)
    score, seed, frame, r = best
    print(f"chosen sample seed {100+seed}, min margin {score:.3g}")
    st = fitted_stack(r)
    p, th = st.problem, st.theta
    A = p.blocks(th).jacobian
    for step in (1e-4, 1e-5, 1e-6):
        N = rich(p, th, step)
        worst, worst_name, structural = 0.0, None, 0.0
        for rn, rs in p.slices.items():
            for cn, cs in p.slices.items():
                size = float(np.max(np.abs(N[rs, cs])))
                if np.all(A[rs, cs] == 0.0):
                    structural = max(structural, size)
                elif size > 1e-8:
                    gap = float(np.max(np.abs(A[rs, cs] - N[rs, cs]))) / size
                    if gap > worst:
                        worst, worst_name = gap, (rn, cn)
        print(f"step {step:g}: max block-relative gap {worst:.3g} at {worst_name}; max FD on analytic zero {structural:.3g}")
        rows = p.rows(th)
        psi = [p.slices[f"psi[{j}]"].start for j in range(2)]
        fdcurve = -np.linalg.solve(N, rows.T).T[:, psi]
        cur = corrected_curves(p, th).curves
        print(f"   curve from FD Jacobian vs stacked curve: max abs {np.max(np.abs(fdcurve - cur)):.3g} (max |curve| {np.max(np.abs(cur)):.3g})")
    # empirical influence by reweighting the estimator itself
    n = len(frame)
    rng = np.random.default_rng(5)
    picks = rng.choice(n, 8, replace=False)
    d = 1e-2
    base_assign = np.asarray(r.nuisance.folds.assignment)
    print("row  name  IF_reported  IF_reweight  rel_gap")
    worst = 0.0
    for i in picks:
        w = np.ones(n); w[i] = 1 + d
        up = fit(frame, w)
        w[i] = 1 - d
        dn = fit(frame, w)
        assert np.array_equal(np.asarray(up.nuisance.folds.assignment), base_assign)
        for name in ("ey0", "ey1", "ate"):
            emp = n * (up[name].psi - dn[name].psi) / (2 * d)
            rep = r[name].influence_curve[i]
            gap = abs(emp - rep) / max(abs(rep), 1e-3)
            worst = max(worst, gap)
            print(f"{i:5d} {name:4s} {rep: .6f} {emp: .6f} {gap:.2e}")
    print(f"worst relative gap (reweighting) {worst:.3g}")
    # control: the shipped (uncorrected) curve fails the same check
    sh = st.shipped
    gaps = []
    for i in picks:
        w = np.ones(n); w[i] = 1 + d; up = fit(frame, w); w[i] = 1 - d; dn = fit(frame, w)
        emp = n * (up["ate"].psi - dn["ate"].psi) / (2 * d)
        gaps.append(abs(emp - (sh[i, 1] - sh[i, 0])))
    print(f"control: shipped ate curve vs reweighting, max abs gap {max(gaps):.3g}")

if __name__ == "__main__":
    t = time.time(); main(); print(f"{time.time()-t:.0f}s")
