"""Gate pass probabilities for the plan's study, from the fresh-law pilot."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, read as r
from scipy import stats
from scipy.special import stdtrit
def cov_pass(n, t, lo):
    k = np.arange(n + 1); a = stats.beta.ppf(.005, k, n - k + 1); a[0] = 0
    return stats.binom.pmf(k, n, t)[a >= lo].sum()
rng = np.random.default_rng(1); R = dict(site=40000, site24=20000, within14=20000, thin=20000, weights=20000)
for law, big in R.items():
    g, _ = r.load(f"/tmp/x313f/fresh-{law}-*")
    for (key, name), rows in g.items():
        E = np.array([x["err"] for x in rows]); z = [r.rules(x) for x in rows]; n = len(E); c = np.array([a[1]["c"] for a in z]); line = [f"{law} {name}"]
        for rule in ("U+dall", "shipped", "base"):
            v = np.array([a[0][rule][0] for a in z]); d = np.array([a[0][rule][1] for a in z]); crit = np.where(np.isinf(d), r.Z, stdtrit(np.where(np.isinf(d), 1, np.maximum(d, 1)), .975)); w = crit * np.sqrt(v); hit = np.abs(E) <= w
            idx = rng.integers(0, n, (2000, n)); ratio = np.sqrt(v[idx].mean(1) / E[idx].var(1)); s = np.log(ratio).std() * np.sqrt(n / big); m = np.log(np.sqrt(v.mean() / E.var())); q = 2.5758 * s
            p = max(stats.norm.cdf((np.log(1.07) - q - m) / s) - stats.norm.cdf((np.log(.93) + q - m) / s), 0)
            line.append(f"{rule}: cov {hit.mean():.3f} SE/SD {np.exp(m):.3f}+-{ratio.std():.3f} P(SE gate at {big}) {p:.4f} P(cov lower>=.935) {cov_pass(big, hit.mean(), .935):.4f}")
            if law.startswith("site") and rule != "base":
                b0 = np.sqrt([a[0]["base"][0] for a in z]); lo, hi = (c >= 1.7) & (c < 2), (c >= 2) & (c < 2.3)
                line.append(f"   width/base just below 2: {np.median((w / b0)[lo]) / r.Z:.2f} (n {lo.sum()}), just above: {np.median((w / b0)[hi]) / r.Z:.2f} (n {hi.sum()}); coverage c<2 {hit[c < 2].mean():.3f}, c in [2,3) {hit[(c >= 2) & (c < 3)].mean():.3f}; share c<2 {np.mean(c < 2):.3f}")
        print("\n  ".join(line))
