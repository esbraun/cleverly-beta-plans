"""static_laws.py LAW ROWS BOUND FOLDS DRAWS [key=value ..]: the static laws of evidence/reopen/sim3.py, with one-visit
clusters and a separate reading of the draws that the reach adds.  LAW is stay, mix or tail.  `clusters=m` gives each cluster of m rows
one shared W, with an effect `u` on the outcome.  The last columns move the cut of the reach from .65."""
import os, sys, warnings; warnings.simplefilter("ignore"); os.environ["CLEVERLY_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE
from tests.discrete_law_hazard_time_varying import CellMeans, CellProbabilities
from reach_variants import reaches

law, N, B, F, D = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
P = {k: float(v) for k, v in (kv.split("=") for kv in sys.argv[6:])}; g = P.get; m = int(g("clusters", 1))
def groups(r, probs):
    G = r.choice(len(probs), N // m, p=probs); return np.repeat(G, m)
extra = lambda r: g("u", 0) * np.repeat(r.standard_normal(N // m), m) if m > 1 else 0.0
if law == "stay":
    p, g1, st, a, b = g("p", .05), g("g1", .02), g("stay", .95), g("y1", .75), g("y0", .35); truth = p * a + (1 - p) * b; tr = ["A1", "A2"]
    def draw(r):
        S = groups(r, [1 - p, p]); A = (r.random(N) < np.where(S == 1, g1, .6)) * 1; A2 = (r.random(N) < np.where(A == 1, st, .3)) * 1
        return dict(W=S * 1.0, A1=A, A2=A2, Y=(r.random(N) < np.where(S == 1, a, b)) * 1.0)
    ol, pl, tl = DummyClassifier(), DummyRegressor(), CellProbabilities()
    if g("right", 0): ol, pl = CellMeans(), CellMeans()
elif law == "mix":
    p1, q1, p2, q2, d0, base = g("p1", .1), P["g1"], g("p2", .01), g("g2", .1), g("D", 5.0), g("bin", 0); truth = p2 * d0 + (1 - p2) * base; tr = ["A1"]
    def draw(r):
        G = groups(r, [1 - p1 - p2, p1, p2]); A = (r.random(N) < np.array([.6, q1, q2])[G]) * 1
        Y = (r.random(N) < np.where(G == 2, d0, base)) * 1.0 if base else d0 * (G == 2) + g("sd", 1) * r.standard_normal(N) + extra(r)
        return dict(W=G * 1.0, A1=A, Y=Y)
    ol, pl, tl = DummyClassifier() if base else DummyRegressor(), DummyRegressor(), CellProbabilities()
else:
    a0, sl, knee, k0 = g("a0", 0), g("sl", 1), g("c", 1), g("k", 1); z = np.random.default_rng(1).standard_normal(4_000_000); truth = float((k0 * np.maximum(-z - knee, 0) ** 2).mean()); tr = ["A1"]
    def draw(r):
        w = r.standard_normal(N); return dict(W=w, A1=(r.random(N) < expit(a0 + sl * w)) * 1, Y=k0 * np.maximum(-w - knee, 0) ** 2 + r.standard_normal(N))
    ol, pl, tl = LinearRegression(), LinearRegression(), LogisticRegression(C=1e6)
def fit(d, b):
    T = len(tr); ex = dict(id="id") if m > 1 else {}
    return LTMLE({"never": (0,) * T, "always": (1,) * T}, reference="never", g_bounds=(b, 1.0), n_folds=F, outcome_learner=ol, pseudo_learner=pl, treatment_learner=tl, simultaneous=False, random_state=1).fit(d, outcome="Y", treatment=tr, baseline=["W"], time_varying=[[] for _ in tr], **ex)
rows = []
for i in range(D):
    r = np.random.default_rng([341, i]); d = pd.DataFrame(draw(r))
    if m > 1: d["id"] = np.repeat(np.arange(N // m), m)
    f, u = fit(d, B), fit(d, 1e-7); n = "ey_regimen[always]"; x, o = f[n], u[n]; k = reaches(f)[n]; c = lambda e: int(e.plugin_interval[0] <= truth <= e.plugin_interval[1])
    rows.append(dict(R=x.bound_ratio, C=k["plan"], clip=k["clip"], cov=c(x), open=c(o)))
T = pd.DataFrame(rows); low = T.R < .95; add = low & (T.C < .65)
def cell(s): return f"{s.mean():.3f}: {T[s]['cov'].mean():.3f}/{T[s].open.mean():.3f}" if s.any() else "0"
print(" ".join(sys.argv[1:]), "n", len(T), "| R %.2f C %.2f" % (T.R.median(), T.C.median()), "| all", cell(T.R > -1), "| 5% line", cell(T["clip"] <= .05), "| ratio", cell(~low), "| plan", cell(~low | add), "| added", cell(add), *[f"| cut {q} {cell(~low | (T.C < q))}" for q in (.33, .46)], flush=True)
