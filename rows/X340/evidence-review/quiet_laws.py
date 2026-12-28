"""quiet_laws.py LAW ROWS BOUND FOLDS DRAWS [key=value ..]: random draws of laws where one quiet follower can hide the rest (B4).

frame    the example of the repeat with random strata, treatment and outcomes; the quiet stratum reads a fixed probability `q`
floor    a normal covariate, true treatment probability max(f, expit(a0 + sl W)), a logistic treatment model without the floor,
         and a mean outcome with a step of size D between two quantiles, which the outcome model leaves out
groups   three groups with known shares: a wrong clipped group (p1, g1, step D) and a quiet one (p2, g2) in `thin` strata,
         empirical probabilities per stratum: with folds, a stratum whose training rows hold no follower reads a raw 0
The unclipped fit is in sample, so that it reads no raw 0.  Entry: share shown: coverage of the clipped / unclipped interval on those draws.  `always` and the contrast with `never` are read."""
import os, sys, warnings; warnings.simplefilter("ignore"); os.environ["CLEVERLY_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
from scipy.special import expit
from scipy.stats import norm
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE
from tests.discrete_law_hazard_time_varying import CellProbabilities
from witness_learners import Pooled, Prob
from reach_sizes import NAMES, reaches

law, N, lo, F, M = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
P = {k: float(v) for k, v in (kv.split("=") for kv in sys.argv[6:])}; g = P.get; binary = g("bin", 0); base = g("base", 0.0); D = g("D", 1.0)
def outcome(r, mu): return (r.random(N) < mu) * 1.0 if binary else mu + g("sd", 1.0) * r.standard_normal(N)
if law == "frame":
    ps = np.array([60000, 120, 10]) / 60130; truth = {"always": .5 * ps[0] + ps[1] + .5 * ps[2], "never": .5 * (ps[0] + ps[2])}
    def draw(r):
        S = r.choice(3, N, p=ps); A = (r.random(N) < np.array([.5, .1, .1])[S]) * 1
        return dict(W=S * 1.0, A=A, Y=np.where(S == 0, np.where(r.random(N) < .5, .49, .51), np.where(S == 1, A, .5)))
    ol, tl = Pooled(), Prob(g("q", 4e-5))
elif law == "floor":
    a0, sl, fl, u, v = g("a0", 0), g("sl", 1.5), g("f", .02), norm.ppf(g("u", .02)), norm.ppf(g("v", .10)); truth = {"always": base + D * (norm.cdf(v) - norm.cdf(u)), "never": base}
    def draw(r):
        W = r.standard_normal(N); A = (r.random(N) < np.maximum(fl, expit(a0 + sl * W))) * 1; return dict(W=W, A=A, Y=outcome(r, base + D * A * ((W > u) & (W < v))))
    ol, tl = (LogisticRegression(C=1e6) if binary else LinearRegression()), LogisticRegression(C=1e6)
else:
    ps = np.array([1 - g("p1", .01) - g("p2", .02), g("p1", .01), g("p2", .02)]); truth = {"always": base + D * ps[1], "never": base}
    def draw(r):
        S = r.choice(3, N, p=ps); A = (r.random(N) < np.array([.6, g("g1", .1), g("g2", .001)])[S]) * 1; return dict(W=np.where(S == 2, 2 + r.integers(int(g("thin", 1)), size=N), S) * 1.0, A=A, Y=outcome(r, base + D * A * (S == 1)))
    ol, tl = (DummyClassifier() if binary else DummyRegressor()), CellProbabilities()
def fit(d, b, F=F): return LTMLE({"never": (0,), "always": (1,)}, reference="never", g_bounds=b, n_folds=F, outcome_learner=ol, pseudo_learner=ol, treatment_learner=tl, simultaneous=False, random_state=1, **({} if F == 1 or binary else dict(q_bounds=(-D - 7, D + 7)))).fit(d, outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]])
rows = []; lost = 0
for i in range(M):
    d = pd.DataFrame(draw(np.random.default_rng([344, i])))
    try: r, o = fit(d, lo if lo == "auto" else (float(lo), 1.0)), fit(d, (1e-9, 1.0), 1)
    except Exception: lost += 1; continue
    f = {x.regimen.label: x for x in r.fits.values()}; keys = {n: [(f[l], 1 - 2 * j) for j, l in enumerate(r.parameter_index[n][0].split(" vs "))] for n in r.estimates}; k = reaches(r, keys)
    for n in r.estimates:
        if "never]" in n and "vs" not in n: continue
        t = truth["always"] - (truth["never"] if "vs" in n else 0); c = lambda e: int(e.plugin_interval[0] <= t <= e.plugin_interval[1])
        rows.append(dict(name="contrast" if "vs" in n else "always", R=r[n].bound_ratio, cov=c(r[n]), open=c(o[n]), clip=max(r._max_truncated(q)[0] for q, _ in keys[n]), **k[n]))
T = pd.DataFrame(rows)
def cell(G, s): return f"{s.mean():.3f}: {G[s]['cov'].mean():.3f}/{G[s].open.mean():.3f}" if s.any() else "0"
print("##", " ".join(sys.argv[1:]), "draws", M, "lost", lost)
for n, G in T.groupby("name"):
    low = G.R < .95; keep = ~low | (G.rev14 < .65)
    print(f"  {n:8s} R {G.R.median():.2f} C {G.rev14.median():.2f} clip {G['clip'].median():.4f} | all", cell(G, G.R > -1), "| 5% line", cell(G, G["clip"] <= .05), "| ratio", cell(G, ~low), *[f"| {v} {cell(G, ~low | (G[v] < .65))}" for v in NAMES], "| added", *[f"{v} {cell(G, low & (G[v] < .65))};" for v in NAMES], "| a raw 0 in", f"{(G.R == 0).mean():.3f}", flush=True)
