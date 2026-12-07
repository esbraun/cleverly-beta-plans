"""Oracle-curve screen of the X151-F1 candidate family (numpy only, no library fits).

Estimator: a weighted mean (or a per-cluster-treatment ATE of Hajek arm means), its empirical
curve, and every candidate (variance x effective-count proxy x count form) read on the same draw.
"""
import sys, zlib
import numpy as np
from scipy import stats

N = 2000
FLOOR, TMIN, TREF = 10, 3, 40


def giant(s):
    k = int(round(N * s)); return np.r_[k, np.ones(N - k, int)]


def fewlarge():
    big = np.full(4, 300); rest = N - 1200; small = np.full(96, rest // 96); small[: rest - small.sum()] += 1
    return np.r_[big, small]


def lognorm(J, s, rng):
    m = np.exp(rng.normal(0, s, J)); return np.maximum(1, np.round(m / m.sum() * N)).astype(int)


def geom(J, rng):
    m = rng.geometric(J / N, J); return np.maximum(1, np.round(m / m.sum() * N)).astype(int)


DESIGNS = {
    "equal100": lambda r: np.full(100, 20),
    "equal20": lambda r: np.full(20, 100),
    "giant0.1": lambda r: giant(0.1),
    "giant0.3": lambda r: giant(0.3),
    "giant0.5": lambda r: giant(0.5),
    "fewlarge": lambda r: fewlarge(),
    "tenlarge": lambda r: np.r_[np.full(10, 100), np.full(100, 10)],
    "lnorm1_J30": lambda r: lognorm(30, 1.0, r),
    "lnorm1.5_J50": lambda r: lognorm(50, 1.5, r),
    "geom_J50": lambda r: geom(50, r),
    "geom_J200": lambda r: geom(200, r),
}


def gstar(g):
    return g.sum() ** 2 / (g ** 2).sum()


def satt(v, s, a):
    """Satterthwaite df of sum_g a_g Shat_g^2 under independent cluster sums of variance v_g,
    centred along the shares s_g (Shat_g = A_g - s_g sum A)."""
    V = v.sum()
    Cgg = -2 * s * v + V * s * s
    E = np.sum(a * (v + Cgg))
    sav, sas2, sav2 = np.sum(a * s * v), np.sum(a * s * s), np.sum(a * v * v)
    F = np.sum(a * a * (v * v + 2 * v * Cgg)) + 2 * sav2 * sas2 + V * V * sas2 ** 2 + 2 * sav ** 2 - 4 * V * sav * sas2
    return E * E / F


def icc(ic, cl, m):
    J = m.size; n = m.sum()
    if J < 2 or n - J < 1: return 0.0
    tot = np.bincount(cl, ic); mean_g = tot / m; grand = ic.mean()
    msb = np.sum(m * (mean_g - grand) ** 2) / (J - 1)
    msw = (np.sum(ic ** 2) - np.sum(tot ** 2 / m)) / (n - J)
    n0 = (n - np.sum(m ** 2) / n) / (J - 1)
    den = msb + (n0 - 1) * msw
    return float(max(0.0, (msb - msw) / den)) if den > 0 else 0.0


def one(design, law, rho, rep, seed):
    rng = np.random.default_rng(seed)
    m = DESIGNS[design](rng); J = m.size; n = m.sum(); cl = np.repeat(np.arange(J), m)
    w = np.ones(n)
    if law == "weighted":  # one cluster weight 10, rest 1 (B2 example); design must be equal100
        w = np.where(cl == 0, 10.0, 1.0)
    b = rng.normal(size=J)[cl]; e = rng.normal(size=n)
    y = np.sqrt(rho) * b + np.sqrt(1 - rho) * e
    if law.startswith("ctreat"):
        k = int(law[6:]); A = np.zeros(J, bool); A[rng.permutation(J)[:k]] = True; A = A[cl]
        p = A.mean()
        mu1, mu0 = y[A].mean(), y[~A].mean(); est = mu1 - mu0
        ic = np.where(A, (y - mu1) / p, -(y - mu0) / (1 - p))
        truth = 0.0
        arms = [A, ~A]
    else:
        est = np.sum(w * y) / w.sum(); ic = w * (y - est) / w.mean(); truth = 0.0
        arms = None
    S = np.bincount(cl, ic, minlength=J)
    mass = np.bincount(cl, w, minlength=J); s = mass / mass.sum()
    q = np.bincount(cl, w * w, minlength=J)
    Q = np.bincount(cl, ic * ic, minlength=J); tQ = Q / Q.sum()
    absS = np.bincount(cl, np.abs(ic), minlength=J)
    rh = icc(ic, cl, m)
    # variances
    c = 1 - 2 * np.sum(s * tQ) + np.sum(s * s)
    var = {
        "V0": J / (J - 1) * np.sum(S ** 2) / n ** 2,
        "V1": np.sum(S ** 2) / c / n ** 2,
        "V2": np.sum(S ** 2 / (1 - s)) / n ** 2,
        "V3": (J - 1) / J * np.sum((S / (1 - s)) ** 2) / n ** 2,
    }
    aw = {"V0": np.full(J, J / (J - 1)), "V1": np.full(J, 1 / c), "V2": 1 / (1 - s), "V3": (J - 1) / J / (1 - s) ** 2}
    prox = {
        "P1_0": q,
        "P1_r": q + rh * (mass ** 2 - q),
        "P1_1": mass ** 2,
        "P3_0": Q,
        "P3_r": Q + rh * (absS ** 2 - Q),
    }
    if arms is not None:
        for tag, rr in (("0", 0.0), ("r", rh)):
            vals = []
            for arm in arms:
                qa = np.bincount(cl, w * w * arm, minlength=J); ma = np.bincount(cl, w * arm, minlength=J)
                vals.append(qa + rr * (ma ** 2 - qa))
            prox["P4_" + tag] = vals
    else:
        prox["P4_0"] = prox["P1_0"]; prox["P4_r"] = prox["P1_r"]
    out = {"est": est - truth, "J": J, "rho_hat": rh}
    for V, vv in var.items():
        out[V] = vv
    counts = {"raw": float(J)}
    for P, g in prox.items():
        if isinstance(g, list):
            counts[P + "_css"] = min(gstar(x[x > 0]) for x in g)
            counts[P + "_ik"] = {V: min(satt(x, s, aw[V]) + 1 for x in g) for V in var}
        else:
            counts[P + "_css"] = gstar(g[g > 0])
            counts[P + "_ik"] = {V: satt(g, s, aw[V]) + 1 for V in var}
    out["counts"] = counts
    return out


CANDS = [("V0", "raw")] + [(V, P + f) for V in ("V0", "V1", "V2", "V3") for P in ("P1_0", "P1_r", "P1_1", "P3_0", "P3_r", "P4_0", "P4_r") for f in ("_css", "_ik")]


def read(res):
    est = np.array([r["est"] for r in res])
    rows = {}
    for V, K in CANDS:
        se = np.sqrt(np.array([r[V] for r in res]))
        k = np.array([(r["counts"][K][V] if isinstance(r["counts"][K], dict) else r["counts"][K]) for r in res])
        sup = k >= FLOOR; shown = k >= TMIN
        df = np.where(k < TREF, np.maximum(k - 2, 1e-9), np.inf)
        crit = np.where(np.isfinite(df), stats.t.ppf(0.975, np.where(np.isfinite(df), df, 1)), 1.959964)
        cov = np.abs(est) <= crit * se
        ratio = np.sqrt(np.mean(se ** 2)) / est.std()
        rsup = np.sqrt(np.mean(se[sup] ** 2)) / est[sup].std() if sup.sum() > 50 else np.nan
        rows[(V, K)] = dict(sup=sup.mean(), cov_sup=cov[sup].mean() if sup.any() else np.nan,
                            cov_shown=cov[shown].mean() if shown.any() else np.nan, ratio=ratio, ratio_sup=rsup,
                            k=np.median(k), width=np.median((crit * se)[sup]) if sup.any() else np.nan)
    return rows


if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    cells = [(d, "iid", 0.0) for d in DESIGNS] + [(d, "re", 0.05) for d in ("equal100", "giant0.3", "fewlarge", "tenlarge", "lnorm1_J30", "geom_J50", "geom_J200")] \
        + [(d, "re", 0.2) for d in ("fewlarge", "giant0.1", "geom_J200")] \
        + [("equal100", "weighted", 0.0)] + [("equal100", "ctreat" + str(k), r) for k in (6, 50) for r in (0.0, 0.1)] \
        + [("equal20", "ctreat4", 0.1), ("equal20", "ctreat10", 0.1)]
    import pickle
    allrows = {}
    for (d, law, rho) in cells:
        res = [one(d, law, rho, i, (zlib.crc32(f"{d}{law}{rho}".encode()) * 10000 + i) % 2**32) for i in range(R)]
        allrows[(d, law, rho)] = read(res)
        print("done", d, law, rho, file=sys.stderr)
    pickle.dump(allrows, open("cand.pkl", "wb"))
