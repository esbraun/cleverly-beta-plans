"""B2: slope of the targeted estimates in the floor, on exact cells. B3: declared range doubled, exact cells and a cost law with a fitted outcome model."""
import numpy as np
from rules import *
from sklearn.linear_model import LogisticRegression
def solve(y, a, Q, G, pair):
    P = fit.__globals__; old = P["plan_pair"]; P["plan_pair"] = lambda *k: pair
    try: return np.array(fit(y, a, Q, G, "plan"))
    finally: P["plan_pair"] = old
def cells(n):
    k = n // 20; return np.repeat([0., 0., 1., 1.], [9 * k, k, k, 9 * k]), np.repeat([0., 1., 0., 1.], [9 * k, k, k, 9 * k])
w, a = cells(20000); Q = np.c_[w, w]; G = np.full(len(w), .5)
u, v = (solve(w, a, Q, G, (r_, 1 - r_)) for r_ in (2e-4, 2.1e-4)); s = (v - u) / 1e-5
print("slope in the floor, exact cells: ey0 %.2f ey1 %.2f ate %.2f; share under the floor .5" % (s[0], s[2], s[4]))
for nm, d in (("noise .0001", 1e-4), ("noise .001", 1e-3)):
    q = np.random.default_rng(0); n = 200000; w = (q.random(n) < .5) * 1.; a = (q.random(n) < .1 + .8 * w) * 1.; p = np.where(w > 0, 1 - d, d); y = (q.random(n) < p) * 1.
    u, v = (solve(y, a, np.c_[p, p], np.full(n, .5), (r_, 1 - r_)) for r_ in (4e-4, 4.1e-4)); s = (v - u) / 1e-5; print(nm, "slopes at .0004: ey0 %.2f ey1 %.2f ate %.2f" % (s[0], s[2], s[4]))
w, a = cells(2000); Q = np.c_[w, w]
for nm in ("now", "plan", "resid", "start", "tiny"):
    o = [np.array(fit(w * 10 / U, a, Q * 10 / U, np.full(2000, .5), nm)[:2]) * U for U in (20, 40)]; print("B3 exact", nm, "ey0 at 20 and 40: %.4f %.4f, shift %.3f SE" % (o[0][0], o[1][0], (o[1][0] - o[0][0]) / o[0][1]))
# cost law, true or fitted log-linear outcome model, bounds B and 2B
for n, B, R in ((2000, 3e5, 100), (5000, 3e5, 100), (5000, 1e6, 100), (50000, 1e6, 20)):
    out = {k: [] for k in ("now", "plan", "start", "resid", "tiny")}
    for s in range(R):
        q = np.random.default_rng(s); w = np.clip(q.normal(size=n), -3, 3); g = expit(w); a = (q.random(n) < g) * 1.; m = lambda b: np.exp(6.5 + 1.2 * w + .4 * b); y = np.minimum(m(a) * q.gamma(4, .25, n), 2.9e5)
        pos_ = np.log(y); X = np.c_[np.ones(n), w, a]; b = np.linalg.lstsq(X, pos_, rcond=None)[0]; sm = np.mean(np.exp(pos_ - X @ b)); Q = np.c_[np.exp(b[0] + b[1] * w), np.exp(b[0] + b[1] * w + b[2])] * sm
        for k in out:
            z = [np.array(fit(y / U, a, Q / U, np.full(n, .5), k)) * U for U in (B, 2 * B)]; out[k].append([(z[1][j] - z[0][j]) / z[0][j + 1] for j in (0, 2, 4)])
    print(f"B3 cost n={n} range {B:g} and twice it, wrong propensity; largest |shift| in SE (ey0, ey1, ate):", {k: np.abs(v).max(0).round(4).tolist() for k, v in out.items()}, flush=True)
