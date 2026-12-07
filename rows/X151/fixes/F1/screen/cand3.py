"""X151-F1 oracle screen, rev 3 family (numpy only, no library fits).

Adds to cand.py: row-level arms on every law, the deterministic arm-aware proxies Kcarry and
Kclus, the debiased plug-in KP and debiased arm-mass Karm, the V3 inflation condition (V3c),
floor(K + 0.5) at the gates, per-design floors (9 for the stacked ATE, 4 for the cross-fitted
LTMLE designs), the floor cells, the half-cluster slack design, ICC 0.25 laws and the mutation
witnesses. Writes cand3.pkl in the working directory.
"""
import sys, zlib, pickle
import numpy as np
from scipy import stats

N = 2000
TMIN, TREF = 3, 40
SQ = lambda x: x * x


def giant(s, n=N):
    k = int(round(n * s)); return np.r_[k, np.ones(n - k, int)]


def fewlarge():
    big = np.full(4, 300); rest = N - 1200; small = np.full(96, rest // 96); small[: rest - small.sum()] += 1
    return np.r_[big, small]


def lognorm(J, s, rng):
    m = np.exp(rng.normal(0, s, J)); return np.maximum(1, np.round(m / m.sum() * N)).astype(int)


def geom(J, rng):
    m = rng.geometric(J / N, J); return np.maximum(1, np.round(m / m.sum() * N)).astype(int)


DESIGNS = {
    "equal100": lambda r: np.full(100, 20),
    "equal40": lambda r: np.full(40, 50),
    "equal20": lambda r: np.full(20, 100),
    "floor9": lambda r: np.full(9, 10),
    "floor10": lambda r: np.full(10, 10),
    "slack10": lambda r: np.r_[250, np.full(9, 100)],            # K0 = 8.67, floor(K + .5) = 9
    "seven": lambda r: np.r_[np.full(7, 270), np.ones(110, int)],  # K0 = 7.8, V3 inflation 1.066
    "ltmle5": lambda r: np.array([600, 400, 400, 400, 200]),     # K0 = 4.5, inflation 1.016
    "unif2_18_J10": lambda r: r.integers(2, 19, 10),
    "giant0.1": lambda r: giant(0.1), "giant0.3": lambda r: giant(0.3), "giant0.5": lambda r: giant(0.5),
    "fewlarge": lambda r: fewlarge(),
    "tenlarge": lambda r: np.r_[np.full(10, 100), np.full(100, 10)],
    "lnorm1_J30": lambda r: lognorm(30, 1.0, r), "lnorm1.5_J50": lambda r: lognorm(50, 1.5, r),
    "geom_J50": lambda r: geom(50, r), "geom_J200": lambda r: geom(200, r),
}


def gstar(g):
    g = g[g > 0]; return g.sum() ** 2 / (g ** 2).sum()


def satt(v, s, a):
    V = v.sum(); Cgg = -2 * s * v + V * s * s
    E = np.sum(a * (v + Cgg))
    sav, sas2, sav2 = np.sum(a * s * v), np.sum(a * s * s), np.sum(a * v * v)
    F = np.sum(a * a * (v * v + 2 * v * Cgg)) + 2 * sav2 * sas2 + V * V * sas2 ** 2 + 2 * sav ** 2 - 4 * V * sav * sas2
    return E * E / F


def icc(ic, cl, m):
    J = m.size; n = m.sum()
    if J < 2 or n - J < 1: return 0.0
    tot = np.bincount(cl, ic, minlength=J); grand = ic.mean()
    msb = np.sum(m * (tot / m - grand) ** 2) / (J - 1)
    msw = (np.sum(ic ** 2) - np.sum(tot ** 2 / m)) / (n - J)
    n0 = (n - np.sum(m ** 2) / n) / (J - 1); den = msb + (n0 - 1) * msw
    return float(max(0.0, (msb - msw) / den)) if den > 0 else 0.0


def expit(x): return 1 / (1 + np.exp(-x))


def one(design, law, rho, seed):
    """law: mean (curve = outcome mean, arms drawn row-level but unread by the curve),
    ate (row-level ATE of Hajek arm means, oracle-free), ctb (half the clusters treated),
    ctk<k> (k clusters treated), mix<k> (k clusters treated at 90%, others at 2%),
    w10 (one cluster weight 10), invN (weights 1 / N_j)."""
    rng = np.random.default_rng(seed)
    m = DESIGNS[design](rng); J = m.size; n = int(m.sum()); cl = np.repeat(np.arange(J), m)
    w = np.ones(n)
    if law == "w10": w = np.where(cl == 0, 10.0, 1.0)
    if law == "invN": w = 1.0 / m[cl]
    b = rng.normal(size=J)[cl]; e = rng.normal(size=n)
    y = np.sqrt(rho) * b + np.sqrt(1 - rho) * e
    W = rng.normal(size=n)
    if law.startswith("ctb") or law.startswith("ctk"):
        k = J // 2 if law.startswith("ctb") else int(law[3:])
        Ac = np.zeros(J, bool); Ac[rng.permutation(J)[:k]] = True; A = Ac[cl]
    elif law.startswith("mix"):
        k = int(law[3:]); Ac = np.zeros(J, bool); Ac[rng.permutation(J)[:k]] = True
        A = rng.random(n) < np.where(Ac[cl], 0.9, 0.02)
    else:
        g = np.clip(expit(1.2 * W), 0.08, 0.92); A = rng.random(n) < g
    contrast = law not in ("mean", "w10", "invN")
    if contrast and (A.all() or (~A).all()):
        return None
    if contrast:
        # weighted Hajek arm means; the ATE curve with arm-wise centring
        w1, w0 = w * A, w * ~A; p1, p0 = w1.sum() / w.sum(), w0.sum() / w.sum()
        mu1, mu0 = np.sum(w1 * y) / w1.sum(), np.sum(w0 * y) / w0.sum(); est = mu1 - mu0
        ic = (w1 * (y - mu1) / p1 - w0 * (y - mu0) / p0) / w.mean()
    else:
        est = np.sum(w * y) / w.sum(); ic = w * (y - est) / w.mean()
    S = np.bincount(cl, ic, minlength=J)
    mass = np.bincount(cl, w, minlength=J); s = mass / mass.sum()
    S = S - s * S.sum()                       # mass-proportional re-centring (zero here)
    q = np.bincount(cl, w * w, minlength=J); tq = q / q.sum()
    Q = np.bincount(cl, ic * ic, minlength=J); tQ = Q / Q.sum()
    R4g = np.bincount(cl, ic ** 4, minlength=J)
    rh = icc(ic, cl, m)
    c1 = 1 - 2 * np.sum(s * tQ) + np.sum(s * s)
    var = {"V0": J / (J - 1) * np.sum(S ** 2) / n ** 2, "V1": np.sum(S ** 2) / c1 / n ** 2,
           "V2": np.sum(S ** 2 / (1 - s)) / n ** 2, "V3": (J - 1) / J * np.sum((S / (1 - s)) ** 2) / n ** 2}
    if contrast:
        # V3a: each arm's rows carry that arm's centring leverage (exact delete-one-cluster
        # jackknife of a difference of Hajek arm means)
        S1 = np.bincount(cl, ic * A, minlength=J); S0 = np.bincount(cl, ic * ~A, minlength=J)
        sa1 = np.bincount(cl, w * A, minlength=J) / np.sum(w * A); sa0 = np.bincount(cl, w * ~A, minlength=J) / np.sum(w * ~A)
        var["V3a"] = (J - 1) / J * np.sum((S1 / (1 - sa1) + S0 / (1 - sa0)) ** 2) / n ** 2
    else:
        var["V3a"] = var["V3"]
    aw = {"V3t": (J - 1) / J / (1 - s) ** 2, "V3a": (J - 1) / J / (1 - s) ** 2, "V0": np.full(J, J / (J - 1)), "V1": np.full(J, 1 / c1), "V2": 1 / (1 - s), "V3": (J - 1) / J / (1 - s) ** 2}
    # V3 working-model inflation (independent rows, Var(IC_i) proportional to w_i^2)
    infl = np.sqrt((J - 1) / J * np.sum((tq * (1 - 2 * s) + s * s) / (1 - s) ** 2))
    # arm quantities
    arms = [A, ~A]
    carry = min(int(np.sum(np.bincount(cl, w * a, minlength=J) > 0)) for a in arms)
    single = np.all([(np.bincount(cl, a, minlength=J) % m == 0).all() for a in arms[:1]])  # cluster-level assignment
    def arm_kish(debias):
        out = []
        for a in arms:
            na = np.bincount(cl, w * a, minlength=J)
            sq = na ** 2
            if debias:
                cnt = np.bincount(cl, a.astype(float), minlength=J)
                corr = np.where(m > 1, cnt * (m - cnt) / np.maximum(m - 1, 1), 0.0) * (na / np.maximum(cnt, 1)) ** 2
                sq = sq - corr
            out.append(na.sum() ** 2 / sq.sum() if sq.sum() > 0 else np.inf)
        return min(out)
    kap = n * np.sum(ic ** 4) / np.sum(ic ** 2) ** 2
    g2 = np.sum(Q ** 2 - R4g) + R4g.sum() / kap
    KP = min(J, Q.sum() ** 2 / g2) if g2 > 0 else float(J)
    K0 = gstar(q)
    prox = {"K0": q, "Krho": q + rh * (mass ** 2 - q), "KA": mass ** 2}
    counts = {"raw": float(J)}
    for P, g in prox.items():
        counts[P + "_css"] = gstar(g)
        counts[P + "_ik"] = {V: satt(g, s, aw[V]) + 1 for V in var}
    counts["KP_css"] = KP
    counts["Kcarry_css"] = min(K0, carry)
    counts["Kclus_css"] = min(K0, arm_kish(False)) if single else K0
    counts["Karm_css"] = min(K0, arm_kish(True))
    counts["Kmass_css"] = gstar(mass)  # mutation: sum w for sum w^2
    # Ktest: the debiased arm count only where a homogeneity test of the clusters' arm shares
    # (clusters of 2 or more rows, chi-square, level 0.001) rejects; K0 otherwise
    multi = m >= 2
    if multi.sum() >= 2:
        n1 = np.bincount(cl, A.astype(float), minlength=J)[multi]; mm = m[multi].astype(float)
        p = n1.sum() / mm.sum()
        chi = np.sum((n1 - mm * p) ** 2 / (mm * p * (1 - p))) if 0 < p < 1 else 0.0
        rej = stats.chi2.sf(chi, multi.sum() - 1) < 0.001
    else:
        rej = True   # fewer than two multi-row clusters: no test is possible, apply the arm count
    counts["Ktest_css"] = min(K0, arm_kish(True)) if rej else K0
    # V3t (rev 3.1): V3a where Ktest's test rejects, V3 otherwise (today's variance at equal sizes)
    var["V3t"] = var["V3a"] if (contrast and rej) else var["V3"]
    for P in prox:
        counts[P + "_ik"]["V3t"] = counts[P + "_ik"]["V3"]
    return {"est": est, "J": J, "counts": counts, **var, "infl": infl}


CANDS = [("V0", "raw")] + [(V, K) for V in ("V0", "V1", "V2", "V3", "V3c", "V3a", "V3ac", "V3t", "V3tc") for K in
         ("K0_css", "K0_ik", "Krho_css", "Krho_ik", "KA_css", "KP_css", "Kcarry_css", "Kclus_css", "Karm_css", "Ktest_css", "Kmass_css")]
CANDS += [("V3", "raw"), ("V3c", "raw")]


def kval(r, V, K):
    c = r["counts"][K]
    return c[V.rstrip("c")] if isinstance(c, dict) else c


def read(res, floor):
    res = [r for r in res if r is not None]
    est = np.array([r["est"] for r in res])
    rows = {}
    for V, K in CANDS:
        se = np.sqrt(np.array([r[V.rstrip("c")] for r in res]))
        k = np.array([kval(r, V, K) for r in res])
        kr = np.floor(k + 0.5)
        sup = kr >= floor
        if V in ("V3c", "V3ac", "V3tc"):
            sup &= np.array([r["infl"] for r in res]) <= 1.07
        df = np.where(kr < TREF, np.maximum(k - 2, 1e-9), np.inf)
        crit = np.where(np.isfinite(df), stats.t.ppf(0.975, np.where(np.isfinite(df), df, 1)), stats.norm.ppf(0.975))
        cov = np.abs(est) <= crit * se
        ns = int(sup.sum())
        rs = np.sqrt(np.mean(se[sup] ** 2)) / est[sup].std() if ns > 50 else np.nan
        rows[(V, K)] = dict(sup=sup.mean(), nsup=ns, cov_sup=cov[sup].mean() if ns else np.nan,
                            ratio_sup=rs, k=np.median(k), width=np.median((crit * se)[sup]) / est.std() if ns else np.nan,
                            cov_all=cov[kr >= TMIN].mean())
    return rows


CELLS = [
    # fixed-size, row-level arms
    ("equal100", "mean", 0.0, 9), ("equal40", "ate", 0.0, 9), ("floor9", "ate", 0.0, 9), ("floor10", "ate", 0.0, 9),
    ("slack10", "ate", 0.0, 9), ("slack10", "mean", 0.1, 9), ("unif2_18_J10", "ate", 0.0, 9),
    ("giant0.1", "mean", 0.0, 9), ("giant0.3", "mean", 0.0, 9), ("giant0.5", "mean", 0.0, 9), ("fewlarge", "mean", 0.0, 9),
    ("tenlarge", "mean", 0.0, 9), ("seven", "mean", 0.0, 9),
    ("lnorm1_J30", "mean", 0.0, 9), ("lnorm1.5_J50", "mean", 0.0, 9), ("geom_J50", "mean", 0.0, 9), ("geom_J200", "mean", 0.0, 9),
    # correlated curves
    ("equal100", "mean", 0.05, 9), ("giant0.3", "mean", 0.05, 9), ("fewlarge", "mean", 0.05, 9), ("tenlarge", "mean", 0.05, 9),
    ("lnorm1_J30", "mean", 0.05, 9), ("geom_J50", "mean", 0.05, 9), ("fewlarge", "mean", 0.2, 9), ("giant0.1", "mean", 0.2, 9),
    ("seven", "mean", 0.25, 9),
    ("fewlarge", "ctb", 0.25, 9), ("giant0.3", "ctb", 0.25, 9), ("lnorm1_J30", "ctb", 0.25, 9), ("seven", "ctb", 0.25, 9),
    ("equal100", "ctb", 0.1, 9), ("equal20", "ctb", 0.1, 9),
    # few treated, mixed
    ("equal100", "ctk6", 0.0, 9), ("equal100", "ctk6", 0.1, 9), ("equal40", "ctk4", 0.1, 9), ("equal20", "ctk4", 0.1, 9),
    ("equal100", "mix6", 0.1, 9),
    # weights
    ("equal100", "w10", 0.0, 9), ("equal100", "w10", 0.05, 9), ("lnorm1.5_J50", "invN", 0.0, 9), ("lnorm1.5_J50", "invN", 0.05, 9),
    # LTMLE-floor designs (floor 4)
    ("giant0.5", "mean", 0.0, 4), ("giant0.5", "mean", 0.2, 4), ("ltmle5", "mean", 0.0, 4), ("ltmle5", "mean", 0.2, 4),
    ("ltmle5", "ctb", 0.25, 4),
]

if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    out = {}
    for (d, law, rho, floor) in CELLS:
        res = [one(d, law, rho, (zlib.crc32(f"s3{d}{law}{rho}".encode()) * 10000 + i) % 2**32) for i in range(R)]
        out[(d, law, rho, floor)] = read(res, floor)
        print("done", d, law, rho, floor, file=sys.stderr)
    pickle.dump(out, open("cand3.pkl", "wb"))
