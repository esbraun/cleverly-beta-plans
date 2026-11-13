"""Rev 2 sizing: pass probabilities of every gated clause (review finding 5).

Usage: python rev2_sizing.py <dir holding the rev 1 boundary parquet strat_in.parquet>
Rule of a two-sided coverage cell (review finding 3): the lower leg reads coverage with withheld
fits counted as misses, the upper leg reads shown-only coverage; both 99% Clopper-Pearson bounds
inside (0.92, 0.98). With withheld share w and shown coverage p, a replicate set is drawn as
S ~ Bin(R, 1 - w) shown fits and C ~ Bin(S, p) covered; the pass probability is computed by Monte
Carlo (40,000 sets; Monte Carlo SE at most 0.0025).
"""
import sys, numpy as np, pandas as pd
from scipy import stats
from scipy.special import expit
rng = np.random.default_rng(20261112)
def cp_lo(k, n, a=.01): return np.where(k > 0, stats.beta.ppf(a / 2, k, n - k + 1), 0.0)
def cp_hi(k, n, a=.01): return np.where(k < n, stats.beta.ppf(1 - a / 2, k + 1, n - k), 1.0)
def two_sided(p, R, w=0.0, sims=40000):
    S = rng.binomial(R, 1 - w, sims); C = rng.binomial(S, p)
    return float(np.mean((cp_lo(C, R) >= .92) & (cp_hi(C, S) <= .98)))
def lower_only(p, R, w=0.0, sims=40000):
    S = rng.binomial(R, 1 - w, sims); C = rng.binomial(S, p)
    return float(np.mean(cp_lo(C, R) >= .92))
def upper_below(p, n, thr, sims=40000):
    C = rng.binomial(n, p, sims); return float(np.mean(cp_hi(C, n) < thr))
def lower_below(p, n, thr, sims=40000):
    C = rng.binomial(n, p, sims); return float(np.mean(cp_lo(C, n) < thr))

print("perfect calibration, no withholding: R=2000", two_sided(.95, 2000), "R=4000", two_sided(.95, 4000))
# predicted readings (shown coverage, withheld share) from scale_compare.out and fresh_an.out
pred = {
    "boundary_mean (logit)": (.9547 / (1 - .0003), .0003, 2000),
    "boundary_mean_n8000 (logit, assumed)": (.95, 0.0, 2000),
    "logit_msm_v2_a (t cap 5)": (.9700, 0.0, 2000),
    "identity_msm_v2_a (t cap 5)": (.9440, 0.0, 2000),
    "identity_msm_v2_w (t cap 5)": (.9540, 0.0, 2000),
    "composite_high (logit)": (.9483, 0.0, 2000),
    "mar_multi_arm_ate (range-logit)": (.9450, 0.0, 2000),
    "leverage_crossfit (logit, assumed)": (.95, 0.0, 4000),
    "fresh_rare ey[1][V=2] (logit)": (.9726, .0157, 2000),
    "fresh_rare ey[0][V=2] (logit)": (.9560, 0.0, 2000),
    "fresh_rare ate[V=2] (range-logit)": (.9533, 0.0, 2000),
    "fresh_student ey[1][V=2] (t cap 5)": (.9535, 0.0, 2000),
    "fresh_student ate[V=2] (t cap 5)": (.9480, 0.0, 2000),
    "fresh_lognormal06 ey[1][V=2] (t cap 5)": (.9435, 0.0, 2000),
}
fam_perfect, fam_pred = 1.0, 1.0
for k, (p, w, R) in pred.items():
    pp = two_sided(.95, R, w); pr = two_sided(min(p, .9999), R, w)
    fam_perfect *= pp; fam_pred *= pr
    print(f"{k:42s} perfect {pp:.4f}  predicted p={p:.4f} w={w:.4f}: {pr:.4f}")
print("product of the coverage cells: perfect", round(fam_perfect, 4), "predicted", round(fam_pred, 4))

# boundary_mean paired gain over the identity normal interval, bootstrapped from rev 1 fits
D = sys.argv[1]
g = pd.read_parquet(f"{D}/strat_in.parquet"); g = g[g.name == "ey[1][V=2]"]
e, se, t = g.est.values, g.se.values, g.truth.values; z = stats.norm.ppf(.975)
x = np.clip(e, 1e-9, 1 - 1e-9); le = np.log(x / (1 - x)); lt = np.log(t / (1 - t)); lse = se / (x * (1 - x))
cl = (np.abs(le - lt) <= z * lse) & (e < .999); ci = np.abs(e - t) <= z * se
b0, c0 = int(np.sum(cl & ~ci)), int(np.sum(ci & ~cl))
print("discordant in the 3,000 rev 1 fits: logit only", b0, "identity only", c0)
wins = 0; B = 4000
for _ in range(B):
    i = rng.integers(0, len(g), 2000); b, c = int(np.sum((cl & ~ci)[i])), int(np.sum((ci & ~cl)[i]))
    # exact conditional test: lower 99.5% one-sided bound of b/(b+c) above 1/2
    wins += (b + c > 0) and stats.beta.ppf(.005, b, c + 1) > .5
print("paired gain clause power at R=2000:", wins / B)
print("normal_reference_control power (lower bound < 0.92) at p=.9247, R=2000:", lower_below(.9247, 2000, .92))
print("constant_cell_witness: P(upper < 0.5) at 0 of 215:", upper_below(0.0, 215, .5))
print("trigger_off_control at p=.782, n=1800 shown: P(lower < .92)", lower_below(.782, 1800, .92))
print("non_h1 positive one-sided at p=.95, R=2000:", lower_only(.95, 2000))
print("masking control at p=.80, R=1000: P(upper < .90)", upper_below(.80, 1000, .90))
# leverage SE-ratio one-sided leg: ratio sd about 1/sqrt(2R) times sqrt((kappa_est - 1)/2), kappa of the estimate ~3
for R in (2000, 4000):
    sd = np.sqrt(1 / (2 * R)); print(f"leverage SE leg one-sided (99% lower >= 0.93) at ratio 1, R={R}:",
                                      round(float(stats.norm.sf((0.93 + 2.576 * sd - 1) / sd)), 4))
