"""Gate pass probabilities of the plan's study, for its rule and for each control, from the fresh-law pilot."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collections, numpy as np, read as r
from scipy import stats
from scipy.special import stdtrit
R = {**dict.fromkeys(("site", "site24", "siteu"), 80000), **dict.fromkeys(("within14", "thin", "weights", "fold15", "insample14", "site24k"), 40000)}
def tail(n, t, bound, side):
    k = np.arange(n + 1)
    if side == "low": a = stats.beta.ppf(.005, k, n - k + 1); a[0] = 0; ok = a >= bound
    else: a = stats.beta.ppf(.995, k + 1, n - k); a[-1] = 1; ok = a <= bound
    # t is a reading, or (hits, fits): then the pilot's own error is added (Jeffreys predictive)
    if isinstance(t, tuple): return stats.betabinom.pmf(k, n, t[0] + .5, t[1] - t[0] + .5)[ok].sum()
    return stats.binom.pmf(k, n, t)[ok].sum()
RULES = {"plan": "R+min", "whole variance": "U+min", "exact df": "R+exact", "reference df": "R", "min over arms": "R+minarm", "half df": None, "no factor": "base", "today": "shipped"}
def run(law):
    big = R[law]; g, err = r.load(f"/tmp/x313[fn]/fresh-{law}-*"); rng = np.random.default_rng(1); lines = []; joint = collections.defaultdict(float)
    for (key, name), rows in g.items():
        E = np.array([x["err"] for x in rows]); z = [r.rules(x) for x in rows]; n = len(E); c = np.array([a[1]["c"] for a in z]); idx = rng.integers(0, n, (1000, n)); b0 = np.sqrt([a[0]["base"][0] for a in z])
        for rule, k in RULES.items():
            v = np.array([a[0][k or "R+min"][0] for a in z]); d = np.array([a[0][k or "R+min"][1] for a in z]) * (1 if k else .5); w = np.where(np.isinf(d), r.Z, stdtrit(np.where(np.isinf(d), 1, np.maximum(d, 1)), .975)) * np.sqrt(v); h = np.abs(E) <= w
            m = np.log(np.sqrt(v.mean() / E.var())); s = np.log(np.sqrt(v[idx].mean(1) / E[idx].var(1))).std() * np.sqrt(n / big); q = 2.5758 * s
            se = max(stats.norm.cdf((np.log(1.07) - q - m) / s) - stats.norm.cdf((np.log(.93) + q - m) / s), 0); out = {"cov>=.935": tail(big, h.mean(), .935, "low"), "cov<=.98": tail(big, h.mean(), .98, "up"), "SE": se}
            pred = {"cov>=.935": tail(big, (h.sum(), n), .935, "low"), "cov<=.98": tail(big, (h.sum(), n), .98, "up")}
            sp = np.sqrt(s ** 2 + s ** 2 * big / n); pred["SE"] = max(stats.norm.cdf((np.log(1.07) - q - m) / sp) - stats.norm.cdf((np.log(.93) + q - m) / sp), 0)
            extra = ""
            if law.startswith("site"):
                a, b = c < 2, (c >= 2) & (c < 3); lo, hi = (c >= 1.7) & (c < 2), (c >= 2) & (c < 2.3); x = np.log(w / b0); u, y = x[lo], x[hi]
                boot = np.array([np.median(rng.choice(u, len(u))) - np.median(rng.choice(y, len(y))) for _ in range(300)]); jm, js = np.median(u) - np.median(y), boot.std() * np.sqrt(n / big)
                out["below"] = tail(int(big * a.mean()), h[a].mean(), .935, "low"); out["above"] = tail(int(big * b.mean()), h[b].mean(), .935, "low"); out["jump"] = stats.norm.cdf((np.log(1.3) - 2.5758 * js - jm) / max(js, 1e-9))
                pred["below"] = tail(int(big * a.mean()), (h[a].sum(), a.sum()), .935, "low"); pred["above"] = tail(int(big * b.mean()), (h[b].sum(), b.sum()), .935, "low")
                pred["jump"] = stats.norm.cdf((np.log(1.3) - 2.5758 * js - jm) / np.sqrt(js ** 2 + boot.var()))
                one = c < 1.3; two = a & ~one
                extra = f" | c<1.3 {one.mean():.3f} of fits, cov {h[one].mean():.3f}; [1.3,2) {two.mean():.3f}, {h[two].mean():.3f}; <2 {a.mean():.3f}, {h[a].mean():.3f}; [2,3) {b.mean():.3f}, {h[b].mean():.3f}; jump {np.exp(jm):.2f}"
            lines.append(f"{law:10s} {name:4s} {rule:14s} n {n} cov {h.mean():.4f} SE/SD {np.exp(m):.3f}{extra} | P " + " ".join(f"{k_} {p:.4f}" for k_, p in out.items()) + (" | predictive " + " ".join(f"{k_} {p:.4f}" for k_, p in pred.items()) if rule == "plan" else ""))
    return f"== {law}: errors {dict(err)}\n" + "\n".join(lines)
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p: print("\n".join(p.map(run, R, chunksize=1)))
