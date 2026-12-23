"""Gate pass probabilities of the plan's study, for its rule and for each control, from the fresh-law pilot."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collections, numpy as np, read as r
from scipy import stats
from scipy.special import stdtrit
R = dict(site=40000, site24=40000, siteu=40000, within14=20000, thin=20000, weights=20000, fold15=20000, insample14=20000, site24k=40000)
def tail(n, t, bound, side):
    k = np.arange(n + 1)
    if side == "low": a = stats.beta.ppf(.005, k, n - k + 1); a[0] = 0; ok = a >= bound
    else: a = stats.beta.ppf(.995, k + 1, n - k); a[-1] = 1; ok = a <= bound
    return stats.binom.pmf(k, n, t)[ok].sum()
RULES = {"plan": "U+min", "exact df": "U+exact", "closed df": "U+closed", "reference df": "U", "min over arms": "U+minarm", "half df": None, "no factor": "base", "today": "shipped"}
def run(law):
    big = R[law]; g, err = r.load(f"/tmp/x313[fn]/fresh-{law}-*"); rng = np.random.default_rng(1); lines = []; joint = collections.defaultdict(float)
    for (key, name), rows in g.items():
        E = np.array([x["err"] for x in rows]); z = [r.rules(x) for x in rows]; n = len(E); c = np.array([a[1]["c"] for a in z]); idx = rng.integers(0, n, (1000, n)); b0 = np.sqrt([a[0]["base"][0] for a in z])
        for rule, k in RULES.items():
            v = np.array([a[0][k or "U+min"][0] for a in z]); d = np.array([a[0][k or "U+min"][1] for a in z]) * (1 if k else .5); w = np.where(np.isinf(d), r.Z, stdtrit(np.where(np.isinf(d), 1, np.maximum(d, 1)), .975)) * np.sqrt(v); h = np.abs(E) <= w
            m = np.log(np.sqrt(v.mean() / E.var())); s = np.log(np.sqrt(v[idx].mean(1) / E[idx].var(1))).std() * np.sqrt(n / big); q = 2.5758 * s
            se = max(stats.norm.cdf((np.log(1.07) - q - m) / s) - stats.norm.cdf((np.log(.93) + q - m) / s), 0); out = {"cov>=.935": tail(big, h.mean(), .935, "low"), "cov<=.98": tail(big, h.mean(), .98, "up"), "SE": se}
            extra = ""
            if law.startswith("site"):
                a, b = c < 2, (c >= 2) & (c < 3); lo, hi = (c >= 1.7) & (c < 2), (c >= 2) & (c < 2.3); x = np.log(w / b0); u, y = x[lo], x[hi]
                boot = np.array([np.median(rng.choice(u, len(u))) - np.median(rng.choice(y, len(y))) for _ in range(300)]); jm, js = np.median(u) - np.median(y), boot.std() * np.sqrt(n / big)
                out["below"] = tail(int(big * a.mean()), h[a].mean(), .935, "low"); out["above"] = tail(int(big * b.mean()), h[b].mean(), .935, "low"); out["jump"] = stats.norm.cdf((np.log(1.3) - 2.5758 * js - jm) / max(js, 1e-9))
                extra = f" | c<2 {a.mean():.3f} of fits, cov {h[a].mean():.3f}; [2,3) {b.mean():.3f}, {h[b].mean():.3f}; jump {np.exp(jm):.2f}"
            lines.append(f"{law:10s} {name:4s} {rule:14s} n {n} cov {h.mean():.4f} SE/SD {np.exp(m):.3f}{extra} | P " + " ".join(f"{k_} {p:.4f}" for k_, p in out.items()))
    return f"== {law}: errors {dict(err)}\n" + "\n".join(lines)
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p: print("\n".join(p.map(run, R, chunksize=1)))
