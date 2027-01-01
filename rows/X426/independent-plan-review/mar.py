"""Independent form of X426's rule for ey0, ey1, ate, rr, or and ey0/ey_obs. No library change.

Usage: mar.py LAW[,LAW] R [cf] [first draw]. Columns, each beside main:
rule   the plan's rule (the larger of the slope and the exact move)
exact  without the slope floor
grad   exact, with the standard error also taken at the moved means
line   grad, and on an empty cut the move and the noise are added, not squared and added
mix    the proposal: rule for means and differences, line for ratios
gateD  mix, only where the exact move passes z standard errors; gate1: one standard error
It agrees with probes/oracle.py to 2e-13 on 24 draws.
"""
import os, sys, warnings
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("X399", os.path.join(HERE, "../../X399/independent-plan-review")))
sys.path.insert(0, os.environ.get("X424", os.path.join(HERE, "../../X424/independent-plan-review")))
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
import cover as c, fix, pole
from cleverly.inference import _hidden as H

KINDS = ["ey0", "ey1", "ate", "rr", "or", "nat"]
F = {"rr": lambda x, y: np.log(x) - np.log(y), "nat": lambda x, y: np.log(x) - np.log(y),
     "or": lambda x, y: logit(x) - logit(y), "ate": lambda x, y: x - y,
     "ey0": lambda x, y: y, "ey1": lambda x, y: x}
G = {"rr": lambda x, y: (1 / x, -1 / y), "nat": lambda x, y: (1 / x, -1 / y),
     "or": lambda x, y: (1 / (x * (1 - x)), -1 / (y * (1 - y))), "ate": lambda x, y: (1., -1.),
     "ey0": lambda x, y: (0., 1.), "ey1": lambda x, y: (1., 0.)}


def added(f, kind, alpha=0.05):
    """Extra variance (rule, without the slope floor, that with the moved gradient) on the working scale."""
    first, second = ("ey0", "ey_obs") if kind == "nat" else ("ey1", "ey0")
    ex, ey = f[first], f[second]
    x, y = ex.psi, ey.psi
    rx, ry = ex._record, ey._record
    p = rx.population; node = p.nodes[0]
    w = p.weights / p.weights.sum(); n = len(w)
    A = node.taken
    Q = f.fluctuations["mean"].targeted.arms
    sx = np.asarray(Q[0 if kind == "nat" else 1], float)
    sy = np.asarray(f.fluctuations["natural_course"].targeted.observed if kind == "nat" else Q[0], float)
    gap = max(abs(w @ sx - x), abs(w @ sy - y))
    s, t = G[kind](x, y)
    z = H.reference_quantile(alpha)
    seen = np.isfinite(p.outcome) & (w > 0)
    ix, iy = ex.influence_curve, ey.influence_curve
    var0 = np.mean((s * ix + t * iy) ** 2) / n
    out = np.zeros(7); pole_hit = 0
    for a in range(node.bounded.shape[1]):
        h, g = rx.chances[0][:, a], ry.chances[0][:, a]
        own = (A == a).astype(float)
        mass = w * abs(s * h + t * g)
        use = mass > 0
        if not use.any(): continue
        l = w * s * h / node.bounded[:, a]
        r = w * t * (g / node.bounded[:, a] if ry.response is None else 1 / ry.response[:, a])
        fl = own.astype(bool) & seen
        obs = np.where(fl, p.outcome, np.nan)[use]
        cred = np.sum(np.where(fl, l * rx.residuals[0] + r * ry.residuals[0], 0.) ** 2)
        pred = rx.predictions[0][:, a]
        with np.errstate(divide="ignore"): raw = mass / node.raw[:, a]
        mx, my = w * h, w * (own if kind == "nat" else g)
        best = np.zeros(7)
        for order, val in ((abs(l + r), None), (raw, None), (-pred, 0), (pred, 1)):
            idx, end, v, q = fix.cuts(order[use], obs, alpha, val)
            at = np.flatnonzero(use)[idx]
            cx, cy, wx, wy, ms, ne = (np.cumsum(u[at]) for u in (mx * sx, my * sy, mx, my, mass, own))
            for e, vv, qq in zip(end, v, q):
                best[0] = max(best[0], (qq * ms[e]) ** 2)
                for T in ([0., 1.] if np.isnan(vv) else [qq] if vv == 0 else [1 - qq]):
                    X, Y = x - cx[e] + T * wx[e], y - cy[e] + T * wy[e]
                    lo = 1e-12
                    if kind in ("rr", "nat", "or") and (min(X, Y) < lo or (kind == "or" and max(X, Y) > 1 - lo)):
                        pole_hit = 1; continue
                    d = (F[kind](X, Y) - F[kind](x, y)) ** 2
                    s1, t1 = G[kind](X, Y)
                    v1 = np.mean((s1 * ix + t1 * iy) ** 2) / n
                    up = d + z * z * max(0., v1 - var0)
                    lin = (np.sqrt(d) + z * np.sqrt(v1))**2 - z * z * var0 if np.isnan(vv) else up
                    b_ = lin if kind in ("rr", "nat", "or") else max(d, (qq * ms[e]) ** 2)
                    gB = b_ if d > var0 else 0.
                    best = np.maximum(best, [d, d, up, lin, b_, b_ if d > z * z * var0 else 0., gB])
        out += np.maximum(0, best / z**2 - cred)
    return out, gap, pole_hit, F[kind](x, y)


# a small group whose possible error is near the size of the standard error, and another outcome model
MORE = {
    "small12": dict(pw=[.988, .012], g=[.5, .5], q=[[.05, .05], [.05, .9]], pi=[[.9, .9], [.9, .02]], n=2000),
    "small20": dict(pw=[.98, .02], g=[.5, .5], q=[[.05, .05], [.05, .6]], pi=[[.9, .9], [.9, .01]], n=2000),
    "small8": dict(pw=[.992, .008], g=[.5, .5], q=[[.05, .05], [.05, .9]], pi=[[.9, .9], [.9, .02]], n=2000),
}


def table(name, rng):
    l = MORE.get(name) or pole.LAWS[name]
    q, pi = np.array(l["q"]), np.array(l["pi"]); pw = np.array(l["pw"]); gg = np.array(l["g"])
    n = l["n"]
    w = rng.choice(len(pw), n, p=pw); a = rng.binomial(1, gg[w]); r = rng.binomial(1, pi[a, w])
    y = np.where(r, rng.binomial(1, q[a, w]), np.nan)
    o = (q[0] * (1 - gg) + q[1] * gg) @ pw
    return pd.DataFrame(dict(A=a, R=r, Y=y, W=w)), ["W"], (q[1] @ pw, q[0] @ pw, o), int(r[pi[a, w] < .05].sum())


# ordinary users: three covariates, logistic mechanisms, event rate b0, n, response intercept
SMOOTH = {f"s{n}_{int(r*100)}_{m}": (n, r, m) for n in (300, 500, 1000, 2000) for r in (.02, .05, .1, .3) for m in ("mild", "strong")}


def _surf(name):
    n, rate, m = SMOOTH[name]
    big = np.random.default_rng(1).normal(size=(400000, 3))
    lin = lambda W, a: .6 * W[:, 0] + .4 * W[:, 1] + .5 * a
    from scipy.optimize import brentq
    k = brentq(lambda k: expit(k + lin(big, 0)).mean() - rate, -12, 5)
    gf = lambda W: expit(-.3 + (.4 if m == "mild" else .9) * W[:, 0] - .3 * W[:, 2])
    pf = lambda W, a: expit((1.6 if m == "mild" else .9) + (.3 if m == "mild" else .8) * W[:, 1] - .3 * a)
    q = lambda W, a: expit(k + lin(W, a))
    gs = gf(big)
    return n, q, gf, pf, (q(big, 1).mean(), q(big, 0).mean(), (q(big, 1) * gs + q(big, 0) * (1 - gs)).mean())
CACHE = {}


def draw(name, i):
    rng = np.random.default_rng([426, 9001, sum(map(ord, name)), i])
    if name in SMOOTH:
        if name not in CACHE: CACHE[name] = _surf(name)
        n, q, gf, pf, tr = CACHE[name]
        W = rng.normal(size=(n, 3)); a = rng.binomial(1, gf(W)); r = rng.binomial(1, pf(W, a))
        y = np.where(r, rng.binomial(1, q(W, a)), np.nan)
        d = pd.DataFrame(W, columns=["W1", "W2", "W3"]).assign(A=a, R=r, Y=y)
        return d, ["W1", "W2", "W3"], tr, -1
    return table(name, rng)


def one(arg):
    name, i, kind = arg
    d, cov, (t1, t0, to), m = draw(name, i)
    lr = lambda: LogisticRegression(C=1e6, max_iter=500)
    o = c.ix() if cov == ["W"] else lr()
    mm = c.ix() if cov == ["W"] else lr()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            f = c.TMLE(outcome_learner=o, treatment_learner=lr(), missingness_learner=mm, cross_fit=kind == "cf",
                       n_folds=5, simultaneous=False, random_state=i,
                       estimands=("ey0", "ey1", "ey_obs", "ate", "rr", "or")).fit(
                d, delta="R", outcome="Y", treatment="A", covariates=cov).single()
            rows = []
            for k in KINDS:
                e = f.ratio("ey0", "ey_obs", kind="rr") if k == "nat" else f[k]
                x, y = (t0, to) if k == "nat" else (t1, t0)
                truth = F[k](x, y)
                T = np.log if k in ("rr", "or", "nat") else (lambda v: v)
                lo, hi = map(T, e.ci)
                add, gap, ph, est = added(f, k)
                se = (hi - lo) / 2 / 1.959964
                old = e._added or 0.
                row = dict(law=name, i=i, k=k, m=m, main=lo <= truth <= hi, L0=hi - lo, gap=gap, pole=ph,
                           lab=e.support.label, moved=add[0] > old + 1e-12)
                for j, nm in enumerate(("rule", "exact", "grad", "line", "mix", "gateD", "gate1")):
                    ex = max(0., add[j] - old)
                    R = 1.959964 * np.sqrt(se**2 + ex)
                    a_, b_ = (min(lo, est - R), max(hi, est + R)) if ex > 1e-12 else (lo, hi)
                    if k in ("ey0", "ey1"): a_, b_ = max(a_, 0), min(b_, 1)
                    if k == "ate": a_, b_ = max(a_, -1), min(b_, 1)
                    row[nm] = a_ <= truth <= b_; row["L" + nm] = b_ - a_
                rows.append(row)
            return rows
        except Exception as x:
            return [dict(law=name, i=i, k="err", err=repr(x)[:90])]


if __name__ == "__main__":
    kind = sys.argv[3] if len(sys.argv) > 3 else ""
    i0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    for nm in sys.argv[1].split(","):
        with ProcessPoolExecutor(int(os.environ.get("J", 4))) as P:
            d = pd.DataFrame([r for z in P.map(one, [(nm, i, kind) for i in range(i0, i0 + int(sys.argv[2]))], chunksize=4) for r in z])
        if "err" in d:
            print(nm, "errors", d.err.notna().sum(), d.err.dropna().value_counts().head(2).to_dict()); d = d[d.err.isna()]
        print(nm, kind, f"gap {d.gap.max():.1e}")
        for lab, x in (("all", d), ("empty", d[d.m == 0])):
            if not len(x): continue
            g = x.groupby("k", sort=False)
            t = g[["main", "rule", "exact", "grad", "line", "mix", "gateD", "gate1"]].mean().astype(float).round(3)
            t["n"] = g.size(); t["moved"] = g.moved.mean().round(3); t["pole"] = g.pole.mean().round(3)
            for a_, b_ in (("rule", "xrule"), ("exact", "xexact"), ("grad", "xgrad"), ("line", "xline"), ("mix", "xmix"), ("gateD", "xD"), ("gate1", "xN")):
                t[b_] = g.apply(lambda u: (u["L" + a_] / u.L0).median()).round(2)
            t["q95x"] = g.apply(lambda u: (u.Lrule / u.L0).quantile(.95)).round(2)
            t["Lrule"] = g.Lrule.median().round(2); t["Lexact"] = g.Lexact.median().round(2); t["L0"] = g.L0.median().round(2)
            print(lab); print(t.to_string(), flush=True)
