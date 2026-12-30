"""A rule that reads only an effect modifier W: when does holding lose coverage? Formulas for fold means, five folds.
8 rows a cluster, W has a cluster part, the effect of treatment is W for a row, and every row has other noise. python modifier.py <clusters> <samples>
  switch h   treat everybody if the training mean of W is above 0, nobody else; E W = h SE of the mean of W
  row        treat a row if its W is above the training mean of W (the cut moves smoothly)
  row70      the same with the cut at mean + .524 sd, about the 70% point"""
import sys, numpy as np
from scipy.stats import norm, t
J, n = int(sys.argv[1]), int(sys.argv[2]); V, m = 5, 8; k = J // V; f = np.arange(J) // k; sb, se = .5, .87; sd = np.hypot(sb, se)
q = t.ppf(.975, J - 2) if J < 40 else 1.96
def run(rule, h=0.):
    rng = np.random.default_rng([371, J, int(10 * h), len(rule)]); mu = h * np.sqrt((sb**2 + se**2 / m) / J); out = []
    for _ in range(n):
        w = mu + rng.normal(0, sb, (J, 1)) + rng.normal(0, se, (J, m)); y0 = .4 * rng.normal(size=(J, 1)) + .5 * rng.normal(size=(J, m)); y1 = y0 + w
        s = w.sum(1); T = s.sum(); F = np.bincount(f, s)
        shift = 0 if rule != "row70" else .524 * sd
        cut = lambda total, count: total / count + shift
        c = cut(T - F, (J - k) * m)                                    # per fold
        base = np.zeros(J)
        def pol(cv, w): return (np.broadcast_to(cv > 0, w.shape) if rule == "switch" else w > cv)
        base = np.where(pol(c[f][:, None], w), y1, y0).mean(1)
        truth = np.mean(mu * (c > 0)) if rule == "switch" else np.mean(sd * norm.pdf((c - mu) / sd) + mu * norm.sf((c - mu) / sd))
        fm = np.bincount(f, base) / k; err = fm.mean() - truth
        res = base - fm[f]; ic = np.sqrt((res**2).sum()) / k / V * np.sqrt(J / (J - 1)); held = -res / (k - 1) / V
        again = held.copy()
        for v in range(V):                                             # deletions outside fold v move fold v's cut
            i = np.flatnonzero(f != v); cv = cut(T - F[v] - s[i], (J - k - 1) * m); wv, yv, zv = w[f == v], y1[f == v], y0[f == v]
            if rule == "switch": new = np.where(cv > 0, yv.mean(), zv.mean())
            else: new = np.where(wv[None] > cv[:, None, None], yv[None], zv[None]).mean((1, 2))
            again[i] += (new - fm[v]) / V
        out.append((err, ic, *[x.std() * np.sqrt(J - 1) for x in (again, held)]))
    r = np.array(out); s0 = r[:, 0].std()
    print(f"{J} {rule:6} {h:3} | SE/SD, coverage: default, main, held |", " | ".join(f"{r[:, i].mean() / s0:.2f} {(abs(r[:, 0]) < q * r[:, i]).mean():.3f}" for i in (1, 2, 3)), flush=True)
for h in (0., 1., 2., 3., 4.): run("switch", h)
run("row"); run("row70")
