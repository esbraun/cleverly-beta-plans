"""Calibration feasibility at 4,000-draw pilots when the true SE ratios are X32a's realized
pilot ratios (SDR arms C1, C3, C6), not exactly 1.  Same model as calibration_pilot.py."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-claude/fcb0e0b2-2b05-54d9-a2f7-87aa224bfcaa/scratchpad/x32b-confirm/scripts")
import numpy as np
import rev2_rules as R
P = R.P
T3 = ["never_t3", "always_t3", "rule_t3", "always_vs_never_t3", "rule_vs_never_t3"]
ratios = P.CALIBRATION_PILOT_RATIOS
def arm(name, labels):
    return np.array([ratios[f"{l}__{name}"] for l in labels])
c1_labels = R.SDR_PRIMARY
truth = [arm("estimated_mechanisms", c1_labels), arm("crossfit_glm", T3), arm("continuous_gaussian", T3)]
arms = [R.sdr_correlations(c1_labels), R.sdr_correlations(T3), R.sdr_correlations(T3)]
GRID = tuple(range(4000, 50001, 4000)) + (50000,)
def run(r0, scale=1.0, sims=500, seed=5):
    rng = np.random.default_rng(seed)
    sr = 1 / (2 * (r0 - 1))
    chols = [np.linalg.cholesky(c ** 2 + 1e-12 * np.eye(len(c))) for c in arms]
    need = []
    for _ in range(sims):
        groups = [P.PilotGroup(1 + scale * (t - 1) + np.sqrt(sr) * ch @ rng.standard_normal(len(c)), sr * c ** 2)
                  for t, ch, c in zip(truth, chols, arms)]
        tau = P.heterogeneity_bound(groups)
        hit = np.inf
        for r in GRID:
            if P.calibration_family_pass_probability(r, groups, tau) >= R.SIZED_PASS:
                hit = r; break
        need.append(hit)
    need = np.array(need)
    return np.mean(np.isinf(need)), np.median(need), np.mean(need <= 12000)
for scale in (0.5, 1.0):
    for r0 in (4000,):
        p, med, le12 = run(r0, scale)
        print(f"true ratios = 1 + {scale} x (X32a pilot - 1), pilot {r0}: P(R > 50,000) = {p:.3f}; median R {med}; P(R <= 12,000) = {le12:.3f}")
