"""Rev 4 sizing (review 3 B-1: H2 fits with an empty (A, W, V=2) cell, P = 0.0016, count as misses). Otherwise as rev 3 sizing (findings B1, B3, B4, A6, A10): exact binomial pass probabilities of every gated
clause of plan rev 3 section 5.2, with each cell's withheld share from every arm its estimand
reads (heldout_design.out, empty_cell_prob.out), the leverage pair from the design smoke
(lev_smoke.py parquets), the designed chance of a red row at the predicted readings, and the
audit's worst-case shift (A6).  Usage: python rev3_sizing.py <scratch dir with lev_*.parquet>"""
import sys, numpy as np, pandas as pd
from scipy import stats
from scipy.stats import binom

def two(p, R=2000, w=0.0):
    """P(lower leg, withheld-as-miss over R, >= .92 and upper leg, shown-only over S, <= .98)."""
    tot = 0.0
    S = np.arange(R + 1); pS = binom.pmf(S, R, 1 - w); keep = pS > 1e-13
    ks = np.arange(R + 1); lo = np.where(ks > 0, stats.beta.ppf(.005, np.maximum(ks, 1), R - ks + 1), 0.)
    cmin = ks[lo >= .92].min()
    for s, ps in zip(S[keep], pS[keep]):
        C = np.arange(s + 1); hi = np.where(C < s, stats.beta.ppf(.995, C + 1, np.maximum(s - C, 1)), 1.)
        tot += ps * binom.pmf(C, s, p)[(C >= cmin) & (hi <= .98)].sum()
    return tot

def one_lo(p, R):
    ks = np.arange(R + 1); lo = np.where(ks > 0, stats.beta.ppf(.005, np.maximum(ks, 1), R - ks + 1), 0.)
    return binom.pmf(ks, R, p)[lo >= .92].sum()

def one_hi_below(p, R, cut):
    ks = np.arange(R + 1); hi = np.where(ks < R, stats.beta.ppf(.995, ks + 1, np.maximum(R - ks, 1)), 1.)
    return binom.pmf(ks, R, p)[hi < cut].sum()

# gated two-sided coverage cells at R = 2000: name -> (withheld share, predicted shown coverage or None)
CELLS = {
    "boundary_mean":          (1.2e-4, .9547),
    "boundary_mean_n8000":    (0.0, None),
    "logit_msm_v2_a":         (1.2e-4, .9533),   # rev 3 rule: normal reference on a binomial-outcome target
    "identity_msm_v2_w":      (0.0, .9540),
    "rare_ey0":               (1.8e-4, .9560),
    "student_ey1":            (0.0, .9535),
    "student_ate":            (0.0, .9480),
    "lognormal06_ey1":        (0.0, .9435),
    "ho_sparse_treat_ey1":    (1.9e-4, None),
    "ho_sparse_treat_ate":    (1.9e-4, None),
    "ho_hurdle_ey1":          (1.6e-3, None),
    "ho_hurdle_ate":          (1.6e-3, None),
    "ho_logit_msm_a":         (0.0, None),
    "ho_logit_msm_w":         (0.0, None),
}
print("per-cell pass probability at perfect calibration (shown coverage 0.95) and at the predicted reading")
prod_cal = prod_pred = 1.0
for k, (w, pred) in CELLS.items():
    pc = two(.95, w=w); pp = two(pred, w=w) if pred else pc
    prod_cal *= pc; prod_pred *= pp
    print(f"  {k:22s} w={w:.1e}  cal {pc:.5f}  predicted {('%.4f' % pred) if pred else ' n/a  '} -> {pp:.5f}")
print(f"14 two-sided cells: product at calibration {prod_cal:.4f}; at predicted readings {prod_pred:.4f}")
print("dropped by rev 3 (reported): rare_ate at w=.0157 would pass %.4f; composite/MAR/identity_a are no-harm cells" % two(.9556, w=.0157))
print("logit_msm_v2_a under the rev 2 rule (capped t, 0.970): %.4f; under rev 3 (normal, 0.9533): %.4f" % (two(.970, w=1.2e-4), two(.9533, w=1.2e-4)))

# leverage pair from the smoke
D = sys.argv[1]
z = stats.norm.ppf(.975)
lev = {}
for arm in ("cf", "in"):
    d = pd.read_parquet(f"{D}/lev_{arm}.parquet"); g = d[d.name == "ey[1][V=2]"]
    e, se, t = g.est.values, g.se.values, g.truth.values
    x = np.clip(e, 1e-12, 1 - 1e-12); le, lt = np.log(x / (1 - x)), np.log(t / (1 - t)); lse = se / (x * (1 - x))
    cov_lg = (np.abs(le - lt) <= z * lse).mean(); cov_id = (np.abs(e - t) <= z * se).mean()
    ratio = se.mean() / e.std(ddof=1)
    k = stats.kurtosis(e) + 3
    rng = np.random.default_rng(3); bs = []
    for _ in range(2000):
        j = rng.integers(0, len(e), len(e)); bs.append(se[j].mean() / e[j].std(ddof=1))
    lev[arm] = dict(R=len(e), ratio=ratio, lo90=np.quantile(bs, .05), hi90=np.quantile(bs, .95), kurt=k,
                    cvse=se.std() / se.mean(), cov_lg=cov_lg, cov_id=cov_id, bias_sd=(e - t).mean() / e.std(ddof=1))
    print(f"leverage smoke {arm}: R={len(e)} SE ratio {ratio:.3f} (bootstrap 90% {lev[arm]['lo90']:.3f}-{lev[arm]['hi90']:.3f}),"
          f" est kurtosis {k:.2f}, bias/SD {lev[arm]['bias_sd']:.3f}, coverage range-logit {cov_lg:.4f} identity {cov_id:.4f}")
def sd_ratio(R, k, cv): return np.sqrt((k - 1) / (4 * R) + cv ** 2 / R)
c = lev["cf"]; sd4 = sd_ratio(4000, c["kurt"], c["cvse"])
se_leg = lambda r: stats.norm.sf((.93 + 2.576 * sd4 - r) / sd4)
print(f"leverage_crossfit SE leg (99%% lower >= .93, R=4000): at smoke ratio {se_leg(c['ratio']):.4f}; at its 90%% lower limit {se_leg(c['lo90']):.4f}")
cov_pass = two(min(c["cov_lg"], .9999), R=4000, w=1.2e-4); cov_cal = two(.95, R=4000, w=1.2e-4)
print(f"leverage_crossfit coverage at R=4000: calibration {cov_cal:.5f}; at smoke reading {c['cov_lg']:.4f}: {cov_pass:.4f}")
ci = lev["in"]; sd1 = sd_ratio(1000, ci["kurt"], ci["cvse"])
ctl = lambda r: stats.norm.cdf((.93 - 2.576 * sd1 - r) / sd1)
print(f"leverage_in_sample_control power (99%% upper < .93, R=1000): at smoke ratio {ctl(ci['ratio']):.4f}; at its 90%% upper limit {ctl(ci['hi90']):.4f}")

nh = one_lo(.95, 2000)
gain_b, gain_s = 0.987, 0.999
family_cal = prod_cal * cov_cal * se_leg(c["ratio"]) * gain_b * gain_s * nh * nh
family_pred = prod_pred * cov_pass * se_leg(c["ratio"]) * gain_b * gain_s * nh * nh
print(f"non-H1 one-sided cells: {nh:.4f} each; paired gains {gain_b} and >{gain_s}")
print(f"FAMILY pass probability at calibration (withholding included): {family_cal:.4f}")
print(f"FAMILY at predicted readings (designed chance of no red row): {family_pred:.4f}; chance of a red row {1 - family_pred:.4f}")
print("must-fail controls: witness (0/218 predicted) 1.0; nonh1_slow_g_control 1.0 (0.789 registered, R=1000);"
      f" leverage_in_sample_control {ctl(ci['ratio']):.4f}")
for R in (1600, 2400):
    print(f"  R={R}: one cell at calibration {two(.95, R=R):.5f}")

# A6: audit worst-case shift
g = lambda nu: 2 * stats.norm.cdf(stats.t.ppf(.975, nu)) - 1 - .95
print("A6: coverage gain of t over z for a normal statistic: nu=5 %.4f, 10 %.4f, 30 %.4f, 100 %.4f, 250 %.4f" % tuple(g(v) for v in (5, 10, 30, 100, 250)))
for Ra in (20, 50, 100):
    U = 1 - .005 ** (1 / Ra)
    print(f"  refits {Ra}: 99% upper share of unseen low-df fits {U:.3f}; bound with min observed df 250: {g(250) + U * g(5):.4f}; with min df 100: {g(100) + U * g(5):.4f}")
print("A10: (t/z - 1) * nu at nu = 250, 50, 20:", [round((stats.t.ppf(.975, v) / z - 1) * v, 3) for v in (250, 50, 20)])

# Rev 3 decision after the smoke: the leverage pair cannot discriminate (cross-fitted SE ratio
# 0.940, in-sample 0.915; control power 0.03), and an SE-ratio leg is out of Fix-3's scope, so
# both arms are reported.  Family without them:
nh_pred = one_lo(.964, 2000) * one_lo(.968, 2000)   # law L committed readings
fam_cal2 = prod_cal * gain_b * 0.9996 * nh * nh
fam_pred2 = prod_pred * gain_b * 0.9996 * nh_pred
print(f"FINAL (leverage pair reported): family at calibration {fam_cal2:.4f}; at predicted readings {fam_pred2:.4f};"
      f" designed chance of a red row {1 - fam_pred2:.4f} (lognormal06_ey1 alone {1 - two(.9435):.4f})")
