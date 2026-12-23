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

def fold_forms(x, scale):
    """The base variance as one matrix: V-hat = T' M T / n^2 of the uncentred cluster totals T."""
    J = len(x["curve"]); s = centring(x); f = x.get("fold"); M = np.zeros((J, J))
    if f is None:
        i = read_clusters(x, s); Jr = i.sum(); H = (np.eye(Jr) - np.outer(s[i], np.ones(Jr))) / (1 - s[i])[:, None]
        M[np.ix_(i, i)] = (Jr - 1) / Jr * H.T @ H; return M
    V = f.max() + 1; n = x["n"]
    for v in range(V):
        i = f == v; Jv = i.sum(); m = x["wmass"][i]; sv = m / m.sum(); H = (np.eye(Jv) - np.outer(sv, np.ones(Jv))) / (1 - sv)[:, None]
        M[np.ix_(i, i)] = (n / (V * m.sum() * scale)) ** 2 * (Jv - 1) / Jv * H.T @ H
    return M

def centring(x):
    if x["name"] in ("att", "atc"):  # centred on the flat arm's weights
        return next(l for g, l, _, _ in x["arms"] if (g > 0) == (x["name"] == "att"))
    return x["wmass"] / x["wmass"].sum()

def read_clusters(x, s):
    return (s > 0) | (np.abs(x["curve"]) > 0) if x["name"] in ("att", "atc") else np.ones(len(s), bool)

def arm_slopes(x):
    """Each arm's gradient on the estimate's curve, mass included."""
    p, y = x["py"]; n = x["name"]
    c = {"att": 1 / p, "atc": 1 / (1 - p), "par": -1.0, "paf": -1 / y}.get(n, 1.0)
    return [g * c for g, _, _, _ in x["arms"]]

def rules(x):
    J = len(x["curve"]); S = x["curve"]; s = centring(x); n = x["n"]; arms = x["arms"]; scale = n / x["wmass"].sum()
    M = fold_forms(x, scale); quad = lambda T: float(T @ M @ T)
    Rs = [scale * g * R for g, (_, l, q, R) in zip(arm_slopes(x), arms)]
    v = np.array([(R ** 2).sum() for R in Rs]); Q = S - sum(Rs); vq = quad(Q)
    cov = lambda l, q: np.diag(q) - np.outer(q, l) - np.outer(l, q) + np.outer(l, l)
    MC = [M @ cov(l, q) for _, l, q, _ in arms]; e = np.array([np.trace(a) for a in MC])
    hc = np.array([(q * (1 - 2 * l) + l * l).sum() for _, l, q, _ in arms])
    share = v / v.sum() if v.sum() > 0 else np.ones(len(v)) / len(v)
    m_u = 1 + (share * (np.clip(1 / np.maximum(e, 1e-12), 1, 2) - 1)).sum()
    # the factor on the arms' own share of the base variance (rev 3), not on the plug-in part
    own = np.array([quad(R) for R in Rs]); m = np.clip(1 / np.maximum(e, 1e-12), 1, 2)
    m_r = min(1 + (own * (m - 1)).sum() / max(quad(S), 1e-300), m.max())  # never above the largest arm factor (rev 4)
    lvl = v / np.maximum(hc, 0.5); t = s ** 2 / (s ** 2).sum()
    # the plug-in part: independent cluster totals of variance t, at the level its base variance reads
    Mt = M * t; vp = vq / max(np.trace(Mt), 1e-300)
    W = [a * B for a, B in zip(lvl, MC)] + [vp * Mt]; N = np.append(m, 1.0)
    # the two-moment df of the reported form: arm a's own block carries m_a, a cross block carries 1
    exact = (N * [np.trace(a) for a in W]).sum() ** 2 / max(sum((N[i] ** 2 if i == j else 1) * (a * b.T).sum() for i, a in enumerate(W) for j, b in enumerate(W)), 1e-300)
    closed = bm(sum(a * q for a, (_, _, q, _) in zip(lvl, arms)) + vq * t)
    ref = math.inf if x["ref"] is None else float(x["ref"]); D = min(ref, max(x["label"] - 1, 1))
    minarm = min(bm(q) for _, _, q, _ in arms); b = x["base"]; mb = b * m_u
    out = {"shipped": (x["var"], float(x["df"]) if x["df"] is not None else math.inf), "base": (b, D), "U": (mb, D),
           "U+min": (mb, min(D, closed, exact)), "R": (b * m_r, D), "R+minarm": (b * m_r, min(D, minarm)), "R+min": (b * m_r, min(D, closed, exact)), "R+exact": (b * m_r, min(D, exact))}
    return out, dict(d=exact, closed=closed, m_u=m_u, m_r=m_r, c=min(1 / (2 * (l * q).sum() - (l * l).sum()) for _, l, q, _ in arms), conc=x["conc"], D=D,
                     plug=vq / b / n ** 2, audit=abs(quad(S) / n ** 2 / b - 1))

SCALES = pickle.load(open("/tmp/x313-scales.pkl", "rb"))
def load(pattern):
    g = collections.defaultdict(list); err = collections.Counter()
    for f in sorted(glob.glob(pattern)):
        z = pickle.load(open(f, "rb")); key = f.split("/")[-1].rsplit("-", 1)[0]; err[key] += len(z["errors"])
        for x in z["rows"]: x["py"] = SCALES[f.split("/")[-1]][x["rep"]]; g[key, x["name"]].append(x)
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
            names = list(R[0][0]); print("cell | est | n | med exact d, closed d, m_u, c | " + " | ".join(names) + "   (coverage / rms SE over SD / mean width over base normal)")
        for r in names:
            var = np.array([a[0][r][0] for a in R]); df = np.array([a[0][r][1] for a in R])
            crit = np.where(np.isinf(df), Z, stdtrit(np.where(np.isinf(df), 1, np.maximum(df, 1)), .975))
            h = crit * np.sqrt(var); b = Z * np.sqrt([a[0]["base"][0] for a in R])
            cells.append(f"{np.mean(np.abs(E) <= h):.3f}/{math.sqrt(var.mean())/sd:.2f}/{np.median(h/b):.2f}")
        worst = max(a[1]["audit"] for a in R)
        if worst > 1e-6: cells.append(f"AUDIT {worst:.1e}")
        q = lambda f: np.median([a[1][f] for a in R])
        print(f"{key}|{name}|{len(E)}|{q('d'):.1f},{q('closed'):.1f},{q('m_u'):.3f},{q('c'):.1f}|" + "|".join(cells))
