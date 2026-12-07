"""X151-F1 rev 3: mutation-control witnesses for the chosen rule (V3a, inflation <= 1.07, Ktest,
floor(K + 0.5)), and the exact power of each witness at the registered R."""
import sys, zlib, numpy as np
from scipy import stats
from cand3 import one, TREF

RULES = {  # name: (variance key, count key, inflation condition)
    "chosen": ("V3a", "Ktest_css", True),
    "raw J": ("V3a", "raw", True),
    "sum w": ("V3a", "Kmass_css", True),
    "total mass": ("V3a", "K0_css", True),
    "V0": ("V0", "Ktest_css", True),
    "no inflation": ("V3a", "Ktest_css", False),
}
WIT = [("equal100", "ctk6", 0.0, 9), ("equal100", "ctk6", 0.1, 9), ("equal40", "ctk4", 0.1, 9),
       ("equal20", "ctk4", 0.1, 9), ("seven", "ctb", 0.25, 9), ("fewlarge", "ctb", 0.25, 9),
       ("fewlarge", "mean", 0.2, 9), ("seven", "mean", 0.25, 9), ("giant0.3", "ctb", 0.25, 9),
       ("equal100", "w10", 0.05, 9), ("giant0.5", "mean", 0.0, 4), ("giant0.5", "mean", 0.2, 4)]


def cpu(x, n): return stats.beta.ppf(0.995, x + 1, n - x) if x < n else 1.0


def power_cov(p, n):
    """P(exact 99% CP upper bound < 0.935) with X ~ Bin(n, p)."""
    xs = np.arange(n + 1); ok = np.array([cpu(x, n) < 0.935 for x in xs])
    return float(stats.binom.pmf(xs[ok], n, p).sum())


def power_ratio(r, n):
    """P(99% SE-ratio interval wholly outside [0.93, 1.07]) at true ratio r, SD r sqrt(0.55/n)."""
    sd = r * np.sqrt(0.55 / n); z = stats.norm.ppf(0.995)
    return float(stats.norm.sf((1.07 - r) / sd + z) + stats.norm.cdf((0.93 - r) / sd - z))


def reading(res, floor, V, K, cond):
    est = np.array([r["est"] for r in res]); se = np.sqrt(np.array([r[V] for r in res]))
    k = np.array([r["counts"][K] if not isinstance(r["counts"][K], dict) else r["counts"][K][V] for r in res])
    kr = np.floor(k + 0.5); sup = kr >= floor
    if cond: sup &= np.array([r["infl"] for r in res]) <= 1.07
    df = np.where(kr < TREF, np.maximum(k - 2, 1e-9), np.inf)
    crit = np.where(np.isfinite(df), stats.t.ppf(0.975, np.where(np.isfinite(df), df, 1)), stats.norm.ppf(0.975))
    cov = np.abs(est) <= crit * se
    n = int(sup.sum())
    ratio = np.sqrt(np.mean(se[sup] ** 2)) / est[sup].std() if n > 50 else np.nan
    return sup.mean(), (cov[sup].mean() if n else np.nan), ratio


if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    REG = (1000, 2000, 4000)
    for (d, law, rho, floor) in WIT:
        res = [one(d, law, rho, (zlib.crc32(f"m3{d}{law}{rho}".encode()) * 10000 + i) % 2**32) for i in range(R)]
        res = [r for r in res if r is not None]
        print(f"== {d} {law} rho={rho} floor={floor} (n={len(res)})")
        for name, (V, K, cond) in RULES.items():
            sh, cv, ra = reading(res, floor, V, K, cond)
            pw = "" if name == "chosen" or sh < 0.5 else " ".join(
                f"R{Rr}: cov {power_cov(cv, int(sh * Rr)):.2f} ratio {power_ratio(ra, int(sh * Rr)):.2f}" for Rr in REG)
            print(f"   {name:13s} sup {sh:.2f} cov {cv:.3f} ratio {ra:.3f}  {pw}")
