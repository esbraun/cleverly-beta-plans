"""att - ate: two inputs that read the same rows. V/V_0 of the plan's sum with and without the bound."""
import sys, numpy as np, read as r
from scipy.special import stdtrit
def piece(x):
    n = x["n"]; c = n / x["wmass"].sum(); s = r.centring(x); J = r.read_clusters(x, s).sum()
    H = np.sqrt((J - 1) / J) * (np.eye(len(s)) - np.outer(s, np.ones(len(s)))) / (1 - s)[:, None]
    return H, x["curve"], [(g, l, q, c * g * R) for g, (_, l, q, R) in zip(r.arm_slopes(x), x["arms"])], n
for law in ("site", "siteu", "site24", "within14"):
    g, _ = r.load(f"/tmp/x313[fn]/fresh-{law}-*"); by = {x["rep"]: x for x in g[f"fresh-{law}", "ate"]}; out = []
    for x in g[f"fresh-{law}", "att"]:
        y = by.get(x["rep"])
        if y is None: continue
        (H, S, A, n), (K, T, B, _) = piece(x), piece(y); V0 = ((H @ S - K @ T) ** 2).sum(); add = 0; ms = []; q = []
        for G, arms in ((H, A), (K, B)):
            for _, l, qa, R in arms:
                E = np.trace(G @ (np.diag(qa) - np.outer(qa, l) - np.outer(l, qa) + np.outer(l, l)) @ G.T); m = np.clip(1 / max(E, 1e-12), 1, 2)
                ms.append(m); add += (m - 1) * ((G @ R) ** 2).sum()
        out.append((x["err"] - y["err"], V0 / n**2, (V0 + add) / n**2, max(ms) * V0 / n**2, min(r.rules(x)[0]["R+min"][1], r.rules(y)[0]["R+min"][1])))
    e, v0, v, cap, d = np.array(out).T; b = np.minimum(v, cap); t = stdtrit(np.maximum(d, 1), .975); z = lambda w: f"SE/SD {np.sqrt(w.mean())/e.std():.2f} cov {np.mean(abs(e) <= t*np.sqrt(w)):.3f}"
    print(law, len(e), "| base", z(v0), "| sum", z(v), "V/V0 med %.1f max %.0f" % (np.median(v / v0), (v / v0).max()), "| bounded", z(b), "V/V0 max %.2f" % (b / v0).max(), flush=True)
