"""X387 review. Plan rule (P) against the follower-count limit (L) on the same fits.
L: SE = sqrt(V) + D/z. D = the largest sum|c_i|p_i with prod(1-p_i) >= alpha/2 on the
constant level, and at one visit at least policy mass x (1-(alpha/2)^(1/m))."""
import os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
sys.path.insert(0, os.environ.get("PROBES", "/tmp/probes"))
from multiprocessing import Pool
from dataclasses import replace
import numpy as np
from scipy.stats import norm
from check import assess, hard, fit, data, laws, flat
from cleverly.inference._hidden import _full_levels

def worst(c, alpha):
    c = np.sort(np.abs(c[c != 0]))[::-1]
    out, s = 0.0, 0.0
    for k in range(1, len(c) + 1):
        s += np.log(c[k - 1])
        lam = np.exp((np.log(alpha / 2) + s) / k)
        if lam > c[k - 1]:
            break
        out = float(np.sum(c[:k] - lam))
    return out

def limit(e):
    got = assess(e)
    if got is None:
        return None
    a, plan, _ = got
    r = a._record
    l = len(e._level_hits)
    g = _full_levels(r, r, a.alpha, (1.0, 0.0), (l, l))
    m = np.logical_or.reduce([x[0] for x in g])
    c = (r.final_score / r.population.weights.sum())[m]
    d = worst(c, a.alpha)
    if len(r.population.nodes) == 1:
        lev = np.unique(r.population.nodes[0].taken[m])
        mass = np.average(r._policy(0)[:, lev].sum(1), weights=r.population.weights)
        d = max(d, mass * (1 - (a.alpha / 2) ** (1 / m.sum())))
    z = norm.isf(a.alpha / 2)
    return a, plan, replace(a, variance=(a.variance**0.5 + d / z) ** 2), int(m.sum())

def one(t):
    j, i = t
    g = np.random.default_rng([3871, j, i])
    kw, k = {}, 1
    if j < 5:
        n, q, p, o = laws[j]
        f = data(g, n, q, p, o); truth = q * p + (1 - q) * o
    elif j == 5:
        q = .02; f = data(g, 1000, q, .005, .4); k = 5; truth = .02 * .005 + .98 * .4
    elif j == 6:
        q = .02; f = data(g, 1000, q, .005, .4); f["H"] = 1.; f.loc[:5, "H"] = 30.
        f.loc[:5, ["W", "A"]] = [.999, 1]; f.loc[:5, "Y"] = g.binomial(1, .5, 6)
        kw = dict(weights="H"); truth = (994 * (.02 * .005 + .98 * .4) + 90) / 1174
    elif j == 7:
        q = .15; f = data(g, 1000, q, .5, .4); on = f.W > 1 - q
        f.loc[on, "A"] = g.binomial(1, .015, on.sum())
        f.Y = g.binomial(1, np.where(on & (f.A == 1), .5, .4)); truth = .415
    elif j == 8:   # large study, a tenth treated, rare event
        q = .1; f = data(g, 4000, q, .01, .2); truth = q * .01 + .9 * .2
    if not flat(f, q):
        return None
    e = fit(f, q, k, **kw).estimates["ey_regimen[rule]"]
    s = limit(e)
    if s is None:
        return None
    return (j, s[3], *(v for x in s[:3] for v in (int(x.ci[0] <= truth <= x.ci[1]), np.ptp(x.ci))))

if __name__ == "__main__":
    n = dict(enumerate([500, 500, 250, 500, 1500, 500, 6000, 400, 400]))
    jobs = [(j, i) for j in n for i in range(n[j])]
    with Pool(4) as p:
        r = np.array([x for x in p.imap_unordered(one, jobs, 20) if x])
    print("law shown median-m | old cover width | plan cover width | limit cover width")
    for j in n:
        a = r[r[:, 0] == j]
        print(j, len(a), np.median(a[:, 1]), *(f"| {a[:,k].mean():.3f} {a[:,k+1].mean():.4f}" for k in (2, 4, 6)))
