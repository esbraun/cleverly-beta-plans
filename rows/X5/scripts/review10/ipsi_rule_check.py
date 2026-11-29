"""Review 10: the operating characteristic of plan rev 8.2's IPSI calibration R rule (5.4).

The rule: from each row's stage-1 reading (4,000 draws a law, bootstrap SD sqrt(c_i / 4000)),
tau_hat^2 = max(0, mean_i (r_i - 1)^2 - mean_i s_i^2); R is the smallest multiple of 400, at least
4,000, at which the 22-row SE-leg pass, with each row's true ratio drawn N(1, tau_hat^2), is at
least 0.95 at each row's max(0.572, c_i); a need above 12,000 refuses the declaration.

For fixed true row ratios t_i (scenarios below) this script simulates the stage-1 readings, applies
the rule, and reports P(rule refuses), the median R, and, at the R chosen, the true 22-row SE-leg
pass (product of each row's pass at its own t_i) and the chance that the run reads no row a defect suspect on
the SE leg, averaged over the R the rule picks. By 5.1 at these R a row whose interval reaches below
0.93 is a defect suspect, and one whose interval lies wholly above 1 with its lower end at or below
1.07 reads conservative (an accepted reading); a lower end above 1.07 is a defect suspect. Rows are
independent and c_i is known (both favour the rule). Usage: ipsi_rule_check.py"""
import numpy as np
from scipy.stats import norm

Z99 = norm.ppf(0.995)
X, W = np.polynomial.hermite_e.hermegauss(80)
W = W / W.sum()
RS = np.arange(4000, 40001, 400)
ROWS = 22
RP = 4000


def row_pass(r, R, c):
    s = np.sqrt(c / R)
    return norm.cdf((1.07 - r) / s - Z99) - norm.cdf((0.93 - r) / s + Z99)


def p_suspect(t, R, c):
    s = np.sqrt(c / R)
    return norm.cdf((0.93 - t) / s + Z99) + norm.sf((1.07 - t) / s + Z99)


TAU = np.linspace(0, 0.04, 321)
_cache = {}


def table(c):
    """Rule R for each tau on TAU (uniform c across rows), 10**9 when none <= 40,000."""
    if c not in _cache:
        rp = row_pass(1 + TAU[:, None, None] * X[None, None, :], RS[None, :, None], c)
        fam = np.sum(W * rp, axis=2) ** ROWS
        ok = fam >= 0.95
        _cache[c] = np.where(ok.any(1), RS[np.argmax(ok, 1)], 10**9)
    return _cache[c]


def scenario(name, t, c, sims=20000, seed=1):
    rng = np.random.default_rng(seed)
    t = np.asarray(t, float)
    cc = max(0.572, c)
    tab = table(cc)
    s = np.sqrt(c / RP)
    r = t + rng.standard_normal((sims, ROWS)) * s
    tau2 = np.maximum(0, np.mean((r - 1) ** 2, axis=1) - s ** 2)
    idx = np.clip(np.searchsorted(TAU, np.sqrt(tau2)), 0, len(TAU) - 1)
    Rs = tab[idx]
    refuse = Rs > 12000
    ok = Rs[~refuse]
    if len(ok):
        u, k = np.unique(ok, return_counts=True)
        nos = sum(kk * np.prod(1 - p_suspect(t, uu, cc)) for uu, kk in zip(u, k)) / len(ok)
        band = sum(kk * np.prod(row_pass(t, uu, cc)) for uu, kk in zip(u, k)) / len(ok)
        Rmed = int(np.median(ok))
    else:
        nos = band = float("nan"); Rmed = None
    # what a fixed R = 8,000 would give the same family
    nos8 = np.prod(1 - p_suspect(t, 8000, cc))
    print(f"{name:50s} P(refuse) {refuse.mean():.3f}  median R {Rmed}  | if not refused: "
          f"band pass {band:.3f}, no suspect {nos:.3f}  | at R = 8,000: no suspect {nos8:.3f}")


ones = np.ones(ROWS)
print("rule R at tau_hat = 0: c 0.572 ->", table(0.572)[0], "; c 0.73 ->", table(0.73)[0],
      "; c 1.0 ->", table(1.0)[0])
for cv in (0.572, 0.73, 1.0):
    print(f"largest tau_hat with R <= 12,000 at c = {cv}: {TAU[table(cv) <= 12000].max():.4f}")
for cv in (0.572, 0.73, 1.0):
    print(f"-- every row's c = {cv}")
    scenario("all rows at 1.00", ones, cv)
    scenario("all rows at 0.985 (common offset)", ones * 0.985, cv)
    scenario("all rows at 0.98 (common offset)", ones * 0.98, cv)
    scenario("all rows at 1.02 (common conservative offset)", ones * 1.02, cv)
    scenario("all rows at 1.03 (common conservative offset)", ones * 1.03, cv)
    t = ones.copy(); t[:4] = 1.04
    scenario("4 rows at 1.04, rest 1.00", t, cv)
    t = ones.copy(); t[:6] = 1.05
    scenario("6 rows at 1.05, rest 1.00", t, cv)
    t = ones.copy(); t[0] = 1.075
    scenario("1 row at 1.075, rest 1.00", t, cv)
    t = ones.copy(); t[0] = 0.95
    scenario("1 row at 0.95, rest 1.00", t, cv)
    t = ones.copy(); t[0] = 0.93
    scenario("1 row at 0.93, rest 1.00", t, cv)
