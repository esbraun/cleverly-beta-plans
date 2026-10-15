# Run from the cleverly-tmle clone: .venv/bin/python -I -c "import sys; sys.path[:0]=['.','src']; exec(open('../cleverly-beta-plans/reviews/x58/x58b/<script>').read())"
"""X58b plan probe: joint coverage of the stacked band, the shipped-curve band and pointwise."""
import numpy as np
exec(open('../cleverly-beta-plans/reviews/x58/x58b/x58b_k3.py').read().split("for n in (20, 26):")[0])

def curves_of(arms, psis, psi_obs, obs, ref):
    k = arms.shape[1]
    out = {f"ey[{a}]": arms[:, a] for a in range(k)}
    for a in range(k):
        if a != ref:
            out[f"ate[{a} vs {ref}]"] = arms[:, a] - arms[:, ref]
    return out

def joint(M, true_curves, used_curves, rng, draws=1_000_000):
    names = list(true_curves)
    T = np.column_stack([true_curves[n] for n in names]) * np.sqrt(M)[:, None]
    U = np.column_stack([used_curves[n] for n in names]) * np.sqrt(M)[:, None]
    St, Su = T.T @ T, U.T @ U
    sdt, sdu = np.sqrt(np.diag(St)), np.sqrt(np.diag(Su))
    z_used = rng.multivariate_normal(np.zeros(len(names)), Su / np.outer(sdu, sdu), size=draws)
    c = np.quantile(np.abs(z_used).max(axis=1), 0.95)
    z = rng.multivariate_normal(np.zeros(len(names)), St, size=draws)
    covered_band = np.mean(np.all(np.abs(z) <= c * sdu, axis=1))
    covered_point = np.mean(np.all(np.abs(z) <= 1.959964 * sdu, axis=1))
    return c, covered_band, covered_point

rng = np.random.default_rng(1)
cov, mass = nodes3(20)
M, psis, psi_obs, stacked, shipped, obs, eps = population(laws.THREE_ARM_ACTIVE, cov, mass)
for ref in (0, 1):
    s = curves_of(stacked, psis, psi_obs, obs, ref); h = curves_of(shipped, psis, psi_obs, obs, ref)
    print("ref", ref, "par sd stacked", round(sd(M, obs - stacked[:, ref]), 4), "shipped", round(sd(M, obs - shipped[:, ref]), 4), "ratio", round(sd(M, obs - shipped[:, ref]) / sd(M, obs - stacked[:, ref]), 3))
    for label, used in (("stacked", s), ("shipped", h)):
        c, band, point = joint(M, s, used, rng)
        print(f"  {label}: critical {c:.4f} joint coverage band {band:.4f} pointwise {point:.4f}")
