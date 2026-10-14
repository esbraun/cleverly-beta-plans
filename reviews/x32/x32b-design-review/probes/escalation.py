"""P(the IPSI n-escalation rule fires) when every primary cell is exactly unbiased.

Rule (plan 5.4): escalate if the 80% upper bound of |standardized bias| of any primary cell of
pilot P4 (400 replicates) exceeds 0.10.  The standardized bias of a cell is its mean error over
its empirical SD, so its pilot noise is N(0, 1/400); cells are correlated through the shared
draws, with the correlation of their efficient influence curves (Kim EIF on the X32a law).
Upper bound = |b| + z_{0.8} / sqrt(400).  Also: the same with the bound replaced by the point
estimate (X32a's P4 reading) and with a pooled per-scenario mean."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-claude/fcb0e0b2-2b05-54d9-a2f7-87aa224bfcaa/scratchpad/x32b-review")
import numpy as np
from scipy.stats import norm
import ipsi_law_check as K
from tests.studies import ltmle_repeated_law as L
P = L.with_latent(L.BINARY.paths); w = P["p"].to_numpy()
curves = {}
for d in (0.5, 1.0, 2.0):
    for h in (1, 2, 3):
        psi, phi, _ = K.eif(P, w, d, h); curves[(d, h)] = phi - psi
labels = [curves[k] for k in curves] + [curves[(d, h)] - curves[(1.0, h)] for d in (0.5, 2.0) for h in (1, 2, 3)]
S = np.array(labels); C = (S * w) @ S.T; sd = np.sqrt(np.diag(C)); R = C / np.outer(sd, sd)
R0 = 400; z = norm.ppf(0.8); se = 1 / np.sqrt(R0)
rng = np.random.default_rng(1)
Lc = np.linalg.cholesky(R + 1e-12 * np.eye(len(R)))
for scen, name in ((1, "one scenario (15 cells)"), (2, "two independent scenarios (30 cells)")):
    for truebias in (0.0, 0.03):
        draws = []
        for _ in range(scen):
            draws.append(truebias + se * (rng.standard_normal((200_000, len(R))) @ Lc.T))
        b = np.concatenate(draws, axis=1)
        fire = np.mean(np.max(np.abs(b) + z * se, axis=1) > 0.10)
        fire_pt = np.mean(np.max(np.abs(b), axis=1) > 0.10)
        print(f"{name}, true bias {truebias}: P(fire, 80% bound) = {fire:.3f}; P(fire, point estimate) = {fire_pt:.3f}")
# what threshold on the bound would fire with prob 0.05 at zero bias, one scenario / two
for scen in (1, 2):
    b = np.concatenate([se * (rng.standard_normal((200_000, len(R))) @ Lc.T) for _ in range(scen)], axis=1)
    print(f"scenarios={scen}: 95th pct of max(|b|+0.84 se) at zero bias = {np.quantile(np.max(np.abs(b), axis=1) + z*se, 0.95):.3f}")
