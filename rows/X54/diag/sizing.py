"""X54 plan rev 1, section 5: exact pass probabilities used to size the study cells.

Run: python rows/X54/diag/sizing.py  (numpy and scipy only; under a minute).
"""
import numpy as np
from scipy import stats

CONF = 0.99
TAIL = (1 - CONF) / 2


def cp_lower(k, n):
    return np.where(k > 0, stats.beta.ppf(TAIL, k, n - k + 1), 0.0)


def cp_upper(k, n):
    return np.where(k < n, stats.beta.ppf(1 - TAIL, k + 1, n - k), 1.0)


def lower_leg_pass(coverage, withheld, R, floor=0.92):
    """P(99% CP lower end of shown-and-covered / R >= floor); withheld and lost fits are misses."""
    k = np.arange(R + 1)
    p = coverage * (1 - withheld)
    return float(stats.binom.pmf(k, R, p)[cp_lower(k, R) >= floor].sum())


def two_leg_pass(coverage, withheld, R, low=0.92, high=0.98):
    """Lower leg as above and shown-only 99% upper end <= high (Fix-3's rule)."""
    floor_k = np.arange(R + 1)[cp_lower(np.arange(R + 1), R) >= low].min()
    total = 0.0
    shown = np.arange(R + 1)
    w = stats.binom.pmf(shown, R, 1 - withheld)
    for s, ws in zip(shown[w > 1e-12], w[w > 1e-12]):
        c = np.arange(s + 1)
        m = stats.binom.pmf(c, s, coverage)
        total += ws * m[(c >= floor_k) & (cp_upper(c, s) <= high)].sum()
    return float(total)


def variance_ratio_pass(k_df, kurt, R, band=(0.93**2, 1.07**2), sims=4000, seed=1):
    """P(99% interval of mean(se^2)/var(psi) inside band) at a calibrated variance estimator.

    psi ~ t-like: normal numerator; se^2 = sigma^2 * chi2_k/k inflated by cluster-total kurtosis
    (relative variance 2/k + kurt/J approximated through an effective df).  Percentile interval
    from the delta method: log ratio SE^2 = relvar(se^2)/R + (2 + 0)/R.
    """
    rng = np.random.default_rng(seed)
    k_eff = 1.0 / (1.0 / k_df + kurt / 2.0)  # 2/k_eff = 2/k + kurt
    z = stats.norm.ppf(1 - TAIL)
    ok = 0
    for _ in range(sims):
        psi = rng.standard_normal(R)
        s2 = rng.chisquare(k_eff, R) / k_eff
        ratio = s2.mean() / psi.var(ddof=1)
        se_log = np.sqrt(s2.var(ddof=1) / s2.mean() ** 2 / R + 2.0 / (R - 1))
        lo, hi = ratio * np.exp(-z * se_log), ratio * np.exp(z * se_log)
        ok += band[0] <= lo and hi <= band[1]
    return ok / sims


def jensen(k):
    from scipy.special import gammaln
    return float(np.sqrt(2.0 / k) * np.exp(gammaln((k + 1) / 2) - gammaln(k / 2)))


if __name__ == "__main__":
    print("Lower leg (withheld and lost as misses), floor 0.92, conditional coverage 0.95")
    for R in (4000, 6000, 8000):
        row = [f"{lower_leg_pass(0.95, w, R):.3f}" for w in (0.0, 0.005, 0.01, 0.015, 0.02)]
        print(f"  R={R}: w=0,0.5%,1%,1.5%,2% ->", row)
    print("Lower leg at conditional coverage 0.94, w=0 and 0.5%")
    for R in (4000, 6000, 8000):
        print(f"  R={R}:", f"{lower_leg_pass(0.94, 0.0, R):.3f}", f"{lower_leg_pass(0.94, 0.005, R):.3f}")
    print("Two-leg (Fix-3) at coverage 0.95, w=0:", {R: round(two_leg_pass(0.95, 0.0, R), 3) for R in (2400, 4000)})
    print("Jensen factor E sqrt(chi2_k/k):", {k: round(jensen(k), 4) for k in (2, 3, 5, 7, 15, 25)})
    print("Variance-ratio band [0.8649, 1.1449] pass probability, calibrated, R=4000")
    for k in (5, 15, 25):
        for kurt in (0.0, 0.5):
            print(f"  k={k} excess-kurtosis-term={kurt}:", variance_ratio_pass(k, kurt, 4000, sims=1500))


def family_floor_table():
    """The few-cluster positive gate with withheld and lost fits as misses (floor 0.90)."""
    print("Floor gate: 99% CP lower end of (shown and covered)/R >= 0.90")
    for R in (4000, 6000):
        for cov in (0.95, 0.94, 0.93):
            row = [f"{lower_leg_pass(cov, w, R, floor=0.90):.3f}" for w in (0.0, 0.01, 0.025, 0.04, 0.05)]
            print(f"  R={R} conditional coverage {cov}: w=0,1%,2.5%,4%,5% ->", row)


def control_power(paired=0.76, sd_unit=0.20, R=4000, ceiling=0.80):
    """Approximate power of the paired IID/cluster clause: P(99% upper end < ceiling)."""
    from scipy import stats as st
    se = sd_unit / np.sqrt(R)
    z = st.norm.ppf(1 - TAIL)
    return float(st.norm.cdf((ceiling - z * se - paired) / se))


if __name__ == "__main__":
    family_floor_table()
    print("paired-ratio clause pass at 0.76 / 0.78, R=4000:", round(control_power(0.76), 3), round(control_power(0.78), 3))
