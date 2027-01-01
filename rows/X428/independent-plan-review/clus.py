"""X428's rule for clustered PAR and PAF, written from the two targeted solves. No library change.

Usage: clus.py LAW[,LAW] R [cf]. LAW: few, extrap, ref_p2 (rows in fours), or c<clusters>x<size>_<events %>_<mild|strong>:
three covariates, one of them per cluster, a shared cluster effect on the outcome, outcomes missing at random.
Scores main, the plan (clu), the same with rows counted and credited one by one (row), and the plan with the
move and the noise added on cuts without a responder (sum). I0 sets the first draw.
"""
import os, sys, warnings
H_ = os.path.dirname(os.path.abspath(__file__)); P = os.environ.get("ROWS", os.path.join(H_, "../.."))
sys.path[:0] = [f"{P}/X426/independent-plan-review", f"{P}/X424/independent-plan-review", f"{P}/X399/independent-plan-review"]
import numpy as np, pandas as pd
import mar
from mar import H, expit, c
from concurrent.futures import ProcessPoolExecutor
LR = lambda: mar.LogisticRegression(C=1e6, max_iter=500)


def cuts(order, y, unit, alpha, value):
    idx = np.argsort(-order, kind="stable"); k = order[idx]; y = y[idx]; seen = np.isfinite(y)
    u = unit[idx]; first = np.zeros(len(y), bool); s = np.flatnonzero(seen)
    first[s[np.unique(u[s], return_index=True)[1]]] = True
    m = np.cumsum(first)
    lo = np.minimum.accumulate(np.where(seen, y, np.inf)); hi = np.maximum.accumulate(np.where(seen, y, -np.inf))
    with np.errstate(invalid="ignore"): dis = np.abs(np.diff(k)) > 1e-9 * np.maximum(abs(k[1:]), abs(k[:-1]))
    end = np.r_[dis | (np.isfinite(k[1:]) != np.isfinite(k[:-1])), True]
    ok = lo == hi if value is None else (lo == value) & (hi == value)
    e = np.flatnonzero(end & ((m == 0) | ok))
    return idx, e, np.where(m[e] > 0, lo[e], np.nan), np.array([H.hazard_bound(int(i), alpha) if i else 1. for i in m[e]])


def added(f, kind, unit, alpha=.05, lin=False):
    ey, eo = f["ey0"], f["ey_obs"]; B, O = ey.psi, eo.psi; ra, rn = ey._record, eo._record
    p = ra.population; node = p.nodes[0]; w = p.weights / p.weights.sum(); A = node.taken
    F = np.asarray(f.fluctuations["mean"].targeted.arms[0], float); D = np.asarray(f.fluctuations["natural_course"].targeted.observed, float)
    assert max(abs(w @ F - B), abs(w @ D - O)) < 1e-12
    b, k = (-1., 1.) if kind == "par" else (-1 / O, B / O**2)
    z = H.reference_quantile(alpha); tot = 0.
    ia, io = np.bincount(unit, ey.influence_curve), np.bincount(unit, eo.influence_curve); n = len(w)
    noise = lambda B, O: z * np.sqrt(((-ia + io if kind == "par" else -ia / O + B / O**2 * io)**2).sum()) / n
    s0 = noise(B, O)
    for a in range(node.bounded.shape[1]):
        h = ra.chances[0][:, a]; G = rn.chances[0][:, a]; M = w * abs(b * h + k * G); use = M > 0
        if not use.any(): continue
        L = w * b * h / node.bounded[:, a]; V = w * k / rn.response[:, a]; own = A == a
        fl = own & np.isfinite(p.outcome) & (w > 0); y = np.where(fl, p.outcome, np.nan)[use]
        cred = (np.bincount(unit, np.where(fl, L * ra.residuals[0] + V * rn.residuals[0], 0.))**2).sum()
        U = ra.predictions[0][:, a]; best = 0.
        with np.errstate(divide="ignore"): raw = M / node.raw[:, a]
        for order, val in ((abs(L + V), None), (raw, None), (-U, 0), (U, 1)):
            idx, e, v, q = cuts(order[use], y, unit[use], alpha, val); at = np.flatnonzero(use)[idx]
            s = [np.cumsum(x[at])[e] for x in (M, w * h * F, w * own * D, w * h, w * own)]
            if len(e): best = max(best, (q * s[0]).max())
            if lin and (e0 := np.flatnonzero(np.isnan(v))).size: best = max(best, np.sqrt(max(0, ((q * s[0])[e0].max() + s0)**2 - s0**2)) if kind == "par" else 0.)
            if kind == "par": continue
            for up in (0, 1):
                ok = np.isnan(v) | (v == 1 - up); T = np.where(np.isnan(v), float(up), q if up else 1 - q)
                B1 = np.clip(B - s[1] + T * s[3], 0, 1); O1 = O - s[2] + T * s[4]; ok &= O1 > 1e-12
                if ok.any(): best = max(best, abs(B / O - B1[ok] / O1[ok]).max())
                if lin:
                    for j in np.flatnonzero(ok & np.isnan(v)): best = max(best, np.sqrt(max(0., (abs(B / O - B1[j] / O1[j]) + noise(B1[j], O1[j]))**2 - s0**2)))
        tot += max(0., (best / z)**2 - cred)
    return tot


def parse(nm):
    a, r, m = nm[1:].split("_"); J, s = map(int, a.split("x")); return J, s, int(r) / 100, m


TR = {}
def draw(nm, i):
    rng = np.random.default_rng([428, 6007, sum(map(ord, nm)), i])
    if nm[0] != "c":
        d, _, (t1, t0, o), _ = mar.draw(nm, i); d["Z"] = np.arange(len(d)) // 4
        return d, ["W"], t0, o
    J, s, rate, mode = parse(nm)
    def sim(J, rng, k):
        z = np.repeat(np.arange(J), s); W = rng.normal(size=(J * s, 3)); W[:, 0] = rng.normal(size=J)[z]; e = .6 * rng.normal(size=J)[z]
        g = expit(-.3 + (.4 if mode == "mild" else .9) * W[:, 0] - .3 * W[:, 2])
        q = lambda a: expit(k + .6 * W[:, 0] + .4 * W[:, 1] + .5 * a + e)
        return z, W, g, q
    if nm not in TR:
        from scipy.optimize import brentq
        k = brentq(lambda k: sim(400000 // s, np.random.default_rng(1), k)[3](0).mean() - rate, -12, 5)
        _, _, g, q = sim(1200000 // s, np.random.default_rng(2), k); TR[nm] = k, q(0).mean(), (g * q(1) + (1 - g) * q(0)).mean()
    k, t0, o = TR[nm]; z, W, g, q = sim(J, rng, k); a = rng.binomial(1, g)
    r = rng.binomial(1, expit((1.6 if mode == "mild" else .9) + (.3 if mode == "mild" else .8) * W[:, 1] - .3 * a))
    d = pd.DataFrame(W, columns=["W1", "W2", "W3"]).assign(A=a, R=r, Y=np.where(r, rng.binomial(1, q(a)), np.nan), Z=z)
    return d, ["W1", "W2", "W3"], t0, o


def one(x):
    nm, i, kind = x; d, cov, t0, o = draw(nm, i); mk = c.ix if cov == ["W"] else LR; out = []; m = int((d.R[(d.A == int(nm != "ref_p2")) & (d.W == 1)]).sum()) if cov == ["W"] else -1
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            f = c.TMLE(outcome_learner=mk(), treatment_learner=LR(), missingness_learner=mk(), cross_fit=kind == "cf", n_folds=5, simultaneous=False, random_state=i,
                       estimands=("ey0", "ey_obs", "par", "paf")).fit(d, outcome="Y", treatment="A", delta="R", covariates=cov, id="Z").single()
            for k, t in (("par", o - t0), ("paf", 1 - t0 / o)):
                e = f[k]; lo, hi = e.ci; se = e.plugin_std_error; mult = (hi - lo) / 2 / se; r = dict(k=k, m=m, main=lo <= t <= hi, lab=e.support.label, codes=" ".join(sorted({u.code for u in getattr(e, "cautions", ())})))
                for n_, u in (("clu", d.Z.to_numpy()), ("row", np.arange(len(d))), ("sum", d.Z.to_numpy())):
                    R = mult * np.sqrt(se**2 + added(f, k, u, lin=n_ == "sum")); r[n_] = e.psi - R <= t <= e.psi + R; r["x" + n_] = 2 * R / (hi - lo)
                out.append(r)
        except Exception as q: return [dict(k="err", main=repr(q)[:120])]
    return out


if __name__ == "__main__":
    for nm in sys.argv[1].split(","):
        kind = sys.argv[3] if len(sys.argv) > 3 else ""
        if nm[0] == "c": draw(nm, 0)
        d = pd.DataFrame([r for i in range(int(os.environ.get("I0", 0)), int(os.environ.get("I0", 0)) + int(sys.argv[2])) for r in one((nm, i, kind))])
        if (d.k == "err").any(): print(nm, "errors", (d.k == "err").sum(), d[d.k == "err"].main.iloc[0]); d = d[d.k != "err"]
        for k, g in d.groupby("k"):
            po = g.codes.map(lambda s: "poor_overlap" in s)
            print(nm, kind, k, len(g), "covers main %d clu %d row %d sum %d" % (g.main.sum(), g.clu.sum(), g.row.sum(), g["sum"].sum()), "no responder: %d, clu %d sum %d" % ((g.m == 0).sum(), g.clu[g.m == 0].sum(), g["sum"][g.m == 0].sum()), "| width clu widened %.2f median %.2f q95 %.2f; row median %.2f sum %.2f" % ((g.xclu > 1 + 1e-9).mean(), g.xclu.median(), g.xclu.quantile(.95), g.xrow.median(), g["xsum"].median()), dict(g.lab.value_counts()), "overlap caution %.2f, silent median width %.2f" % (po.mean(), g.xclu[~po].median()), flush=True)
