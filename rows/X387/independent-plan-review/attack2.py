"""Own inputs: two visits with a fitted chance that is far too high, a high mean with a
level of zeros, a level of ones, two units of very unequal weight, alpha .001."""
from own import *
import pandas as pd
from cleverly.longitudinal import DynamicRegimen, LTMLE
from sklearn.linear_model import LinearRegression, LogisticRegression

def two(g, n=1000, q=.15, p=.5, o=.4, wrong=True):
    w = g.uniform(size=n); on = w > 1 - q
    a = g.binomial(1, .5, n); l = g.binomial(1, .5, n)
    b = g.binomial(1, np.where(on, .03 if wrong else .4, .4))
    y = g.binomial(1, np.where(on & (b == 1), p, o))
    return pd.DataFrame(dict(W=w, A=a, L=l, B=b, Y=y))

def fit2(f, q):
    r = DynamicRegimen("rule", (1, lambda h: (h["W"] > 1 - q).astype(float)), rule_kind="known")
    return LTMLE({"rule": r}, outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(),
        n_folds=1, random_state=7).fit(f, outcome="Y", treatment=["A", "B"], baseline=["W"], time_varying=[[], ["L"]])

def prefix(e, m_rows):
    """Plan mass of the level among rows that follow up to the last visit."""
    r = e._before_level._record
    p = r.population; n0 = p.nodes[0]
    i = np.arange(len(p.weights))
    ratio = np.where(n0.taken >= 0, r._policy(0)[i, n0.taken] / n0.bounded[i, n0.taken], 0)
    return lambda lev: float(np.sum(p.weights * ratio * r._policy(1)[:, lev]) / p.weights.sum())

def run(t):
    j, i = t
    g = np.random.default_rng([3872, j, i])
    if j in (0, 1):
        q = .15; f = two(g, wrong=j == 0); truth = .15 * .5 + .85 * .4
        y = f.Y[(f.W > 1 - q) & (f.A == 1) & (f.B == 1)]
        if j == 1: f = two(g, q=.02, wrong=False); q = .02; truth = .02 * .5 + .98 * .4; y = f.Y[(f.W > 1 - q) & (f.A == 1) & (f.B == 1)]
        if not len(y) or y.min() != y.max(): return None
        e = next(iter(fit2(f, q).estimates.values()))
    else:
        n, q, p, o = (400, .2, .5, .95)
        w = g.uniform(size=n); a = g.binomial(1, .05, n)
        y = g.binomial(1, np.where((a == 1) & (w > 1 - q), p, o))
        f = pd.DataFrame(dict(W=w, A=a, Y=y))
        z = f.Y[(w > 1 - q) & (a == 1)]
        if len(z) < (2 if j == 2 else 1) or z.max() != 0: return None
        truth = q * p + (1 - q) * o
        if j == 3: f.Y = 1 - f.Y; truth = 1 - truth
        e = fit(f, q).estimates["ey_regimen[rule]"]
    s = limit(e)
    if s is None: return ("veto", j, e.inference)
    a, pl, li, m = s
    more = li
    if j < 2:
        mass = prefix(e, None)(1)
        d = mass * (1 - .025 ** (1 / m))
        more = replace(a, variance=max(li.std_error, a.std_error + d / norm.isf(.025)) ** 2)
    return (j, m, *(v for x in (a, pl, li, more) for v in (int(x.ci[0] <= truth <= x.ci[1]), np.ptp(x.ci))))

if __name__ == "__main__":
    n = [300, 2500, 1500, 1500]
    with Pool(4) as p:
        got = [x for x in p.imap_unordered(run, [(j, i) for j in range(4) for i in range(n[j])], 20) if x]
    from collections import Counter
    print("vetoed", Counter(x[1:] for x in got if x[0] == "veto"))
    r = np.array([x for x in got if x[0] != "veto"])
    print("law shown median-m | old | plan | limit | limit with prefix mass")
    for j in range(4):
        a = r[r[:, 0] == j]
        if len(a): print(j, len(a), np.median(a[:, 1]), *(f"| {a[:,k].mean():.3f} {a[:,k+1].mean():.4f}" for k in (2, 4, 6, 8)))
