"""Read the pieces collect.py saved: every candidate rule on the same draws."""
import glob, pickle, sys, math, collections
import numpy as np
from scipy import stats
from scipy.special import stdtrit
Z = 1.959963985

def bm(p):
    p = np.sort(p[p > 0]); 
    if p.size < 2: return 0.0 if p.size else math.inf
    p = p / p.sum(); comp = 1 - p; comp[-1] = p[:-1].sum()
    c = p * p / comp; o = c[:-1]; t = o.sum()
    return 1 / ((p * p).sum() + 2 * c[-1] * t + (o * (t - o)).sum())

def rules(x):
    J = len(x["curve"]); S = x["curve"]; s = x["wmass"] / x["wmass"].sum()
    if x["name"] == "att":  # the ATT is centred on the treated weights: the mass of its flat block
        s = next(l for g, l, _, _ in x["arms"] if g > 0)
    read = np.ones(J, bool)
    if x["name"] == "att":  # a cluster with no treated mass and no control row is not read
        read = (s > 0) | (np.abs(S) > 0)
    Jr = read.sum(); k = (Jr - 1) / Jr / np.maximum(1 - s, 1e-9) ** 2
    arms = x["arms"]; n = x["n"]
    # arm curve totals: gradient * scale * R (binary outcomes: range 1; scale from the weights' mean)
    scale = n / x["wmass"].sum()
    Rs = [scale * g * R for g, l, q, R in arms]
    v = np.array([(R ** 2).sum() for R in Rs])
    Q = S - sum(Rs); vq = (k * (Q - s * Q.sum()) ** 2).sum()
    # unbiased level of each arm's part, relative to the delete-one base
    if x.get("fold") is None:
        e = np.array([(k * (q * (1 - 2 * l) + l * l)).sum() for _, l, q, _ in arms])
    else:  # the fold-evaluated base: trace of its quadratic form on Cov(U_g - l_g sum U)
        f = x["fold"]; V = f.max() + 1; e = np.zeros(len(arms))
        for v_ in range(V):
            i = f == v_; Jv = i.sum(); sv = x["wmass"][i] / x["wmass"][i].sum(); w = n ** 2 / (V * x["wmass"][i].sum() * scale) ** 2
            H = (np.eye(Jv) - np.outer(sv, np.ones(Jv))) / (1 - sv)[:, None]; M = w * (Jv - 1) / Jv * H.T @ H
            for a, (_, l, q, _) in enumerate(arms):
                C = np.diag(q[i]) - np.outer(q[i], l[i]) - np.outer(l[i], q[i]) + np.outer(l[i], l[i]); e[a] += np.trace(M @ C)
    hc = np.array([((q * (1 - 2 * l) + l * l)).sum() for _, l, q, _ in arms])
    share = v / v.sum() if v.sum() > 0 else np.ones(len(v)) / len(v)
    mu = np.minimum(1 / np.maximum(e, 1e-12), 2.0)
    m_u = 1 + (share * (np.maximum(mu, 1) - 1)).sum()
    m_raw = 1 + (share * (mu - 1)).sum()
    # working variance of each cluster total: arm parts (debiased level) + plug-in part
    t = s ** 2 / (s ** 2).sum()  # the plug-in part is shared within a cluster
    lvl = v / np.maximum(hc, 0.5)
    p = sum(a * q for a, (_, l, q, _) in zip(lvl, arms)) + max(vq, 0) * t
    d = bm(p); p0 = sum(a * q for a, (_, l, q, _) in zip(lvl, arms)); d0 = bm(p0)
    # delete-one-cluster of the fluctuation itself
    T = (Q - s * Q.sum()) / (1 - s) + sum(R / np.maximum(1 - l, 1e-3) for R, (_, l, _, _) in zip(Rs, arms))
    loo = (Jr - 1) / Jr * (T ** 2).sum() / n ** 2
    ref = math.inf if x["ref"] is None else float(x["ref"])
    lab = max(x["label"] - 1, 1)
    D = min(ref, lab)
    dd = min(D, d) if (math.isfinite(d) and math.floor(d + 1.5) < 40) else D
    dall = min(D, d)
    rebuilt = (k * (S - s * S.sum()) ** 2).sum() / n ** 2 if x.get("fold") is None else x["base"]
    out = {"shipped": (x["var"], float(x["df"]) if x["df"] is not None else math.inf),
           "base": (x["base"], D), "base+d": (x["base"], dd), "U": (x["base"] * m_u, D), "U+d": (x["base"] * m_u, dd),
           "U+dall": (x["base"] * m_u, dall), "loo+d": (loo, dd)}
    return out, dict(d=d, d0=d0, m_u=m_u, m_raw=m_raw, c=min(1 / (2 * (l * q).sum() - (l * l).sum()) for _, l, q, _ in arms), conc=x["conc"], D=D, audit=abs(rebuilt / x["base"] - 1))

def load(pattern):
    g = collections.defaultdict(list); err = collections.Counter()
    for f in sorted(glob.glob(pattern)):
        z = pickle.load(open(f, "rb")); key = f.split("/")[-1].rsplit("-", 1)[0]; err[key] += len(z["errors"])
        for x in z["rows"]: g[key, x["name"]].append(x)
    return g, err

if __name__ == "__main__":
    g, err = load(sys.argv[1]); only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    print("errors", dict(err)); names = None
    groups = {}
    for (key, name), rows in g.items():
        groups[key, name] = rows
        if "ct_equal100" in key or "fresh-site" in key:
            c = np.array([rules(x)[1]["c"] for x in rows])
            for lo, hi in ((0, 2), (2, 3), (3, 5), (5, 8), (8, 999)):
                part = [x for x, y in zip(rows, c) if lo <= y < hi]
                if len(part) > 5: groups[f"  c in [{lo},{hi})", key, name] = part
    for tag, rows in groups.items():
        key, name = " ".join(tag[:-1]), tag[-1]; full = g[tag[-2:]]
        if only and name not in only: continue
        E = np.array([x["err"] for x in rows]); R = [rules(x) for x in rows]
        sd = np.std([x['err'] for x in full], ddof=1); cells = []
        if names is None:
            names = list(R[0][0]); print("cell | est | n | med d, m_u, c | " + " | ".join(names) + "   (coverage / rms SE over SD / mean width over base normal)")
        for r in names:
            var = np.array([a[0][r][0] for a in R]); df = np.array([a[0][r][1] for a in R])
            crit = np.where(np.isinf(df), Z, stdtrit(np.where(np.isinf(df), 1, np.maximum(df, 1)), .975))
            h = crit * np.sqrt(var); b = Z * np.sqrt([a[0]["base"][0] for a in R])
            cells.append(f"{np.mean(np.abs(E) <= h):.3f}/{math.sqrt(var.mean())/sd:.2f}/{np.median(h/b):.2f}")
        worst = max(a[1]["audit"] for a in R)
        if worst > 1e-6: cells.append(f"AUDIT {worst:.1e}")
        q = lambda f: np.median([a[1][f] for a in R])
        print(f"{key}|{name}|{len(E)}|{q('d'):.1f},{q('m_u'):.3f},{q('c'):.1f}|" + "|".join(cells))
