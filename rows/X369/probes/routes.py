"""Inputs that could break the held-policy jackknife. Run on a copy of the library with held.patch applied."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.longitudinal import regimen as R
rng = np.random.default_rng(3); J, m = 24, 10; n = J * m; g = np.repeat(np.arange(J), m)
W = rng.normal(size=n); A1 = rng.integers(0, 2, n); A2 = rng.integers(0, 3, n)
Y = .4 * (A2 == 1) + .2 * (A2 == 2) + .5 * W + rng.normal(size=J)[g] * .3 + rng.normal(size=n)
d = pd.DataFrame(dict(id=g, W=W, A1=A1, A2=A2, Y=Y, w=np.where(g == 5, 0., 1 + (g % 3))))
keep = ModifiedPolicy("keep", apply=lambda a, h: np.asarray(a), policy_kind="known")
to = lambda k: ModifiedPolicy(f"to{k}", apply=lambda a, h, k=k: np.full(len(a), float(k)), policy_kind="known")
calls = []
def best(f):
    calls.append(len(f)); y, a = f.Y.to_numpy(float), f[[c for c in ("A2", "A1") if c in f][0]].to_numpy(float)
    return to(int(np.argmax([y[a == k].mean() if (a == k).any() else -9 for k in range(3 if "A2" in f else 2)])))
def fit(regimens, frame=d, **k):
    calls.clear(); fk = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], id="id"); fk.update(k.pop("fk", {}))
    s = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=4, q_bounds=(-9., 9.), random_state=0, simultaneous=False, cluster_variance="jackknife"); s.update(k)
    return LTMLE(regimens, **s).fit(frame, **fk)
def show(tag, r):
    print(tag, "| calls", len(calls), "|", {k: (round(e.psi, 4), round(float(np.sqrt(e.jackknife.influence_variance)), 4) if e.jackknife else None, round(e.std_error, 4) if e.supplies_inference else e.inference) for k, e in r.estimates.items()})
f = FittedPolicy("rule", fit=best, target="fold_average")
def static(*nodes): return DynamicRegimen("fixed", nodes)
def attempt(tag, *a, **k):
    try: show(tag, fit(*a, **k))
    except Exception as e: print(tag, "|", type(e).__name__, str(e)[:160])
two = [DynamicRegimen("q", (keep, f)), static(keep, to(1))]
attempt("beside a fixed plan", two)
attempt("order swapped", two[::-1], reference="q")
attempt("fitted at both visits", [DynamicRegimen("q", (f, f))])
attempt("weights, one cluster of weight 0", two, fk=dict(weights="w", weights_type="sampling"))
attempt("n_jobs=2", two, n_jobs=2)
attempt("mapping", {"q": (keep, f), "fixed": (keep, to(1))})
rows = lambda frame: ModifiedPolicy("rows", apply=lambda a, h, v=np.ones(n): np.asarray(a) * 0 + v, policy_kind="known")
attempt("a policy that holds one value per row of the data", [DynamicRegimen("q", (keep, FittedPolicy("rule", fit=rows, target="fold_average")))])
rare = d.copy(); rare.loc[(rare.A2 == 2) & (rare.id != 7), "A2"] = 0
attempt("one cluster has the only level 2", [DynamicRegimen("q", (keep, FittedPolicy("rule", fit=lambda f: to(2), target="fold_average")))], rare)
from cleverly.riesz import AnalyticRepresenter
from cleverly.riesz.longitudinal import RieszLTMLE
def cycle(policies):  # an oracle on any version: fold k's policy again in every refit, by the order of the calls
    it = [0]
    def step(frame): it[0] += 1; return policies[(it[0] - 1) % len(policies)]
    return FittedPolicy("rule", fit=step, target="fold_average")
got = []
def record(frame): got.append(best(frame)); return got[-1]
a = fit([DynamicRegimen("q", (keep, FittedPolicy("rule", fit=record, target="fold_average")))])
b = fit([DynamicRegimen("q", (keep, cycle(got[:4])))])
x, y = (next(iter(r.estimates.values())).std_error for r in (a, b))
print("oracle | this version", x, "| each fold's policy by hand", y, "| equal", x == y)
s = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=4, q_bounds=(-9., 9.), random_state=0, simultaneous=False, cluster_variance="jackknife")
try: calls.clear(); show("RieszLTMLE twin", RieszLTMLE(two, representer=AnalyticRepresenter(), submodel="weighted", **s).fit(d, outcome="Y", treatment=["A1", "A2"], baseline=["W"], id="id"))
except Exception as e: print("RieszLTMLE twin |", type(e).__name__, str(e)[:200])
E1 = d.assign(Y1=(rng.random(n) < .15).astype(float)); E1["Y2"] = np.where(E1.Y1 == 1, 1., (rng.random(n) < .25 + .1 * (E1.A2 == 1)).astype(float))
E1["A2"] = np.where(E1.Y1 == 1, np.nan, E1.A2)
def low(f): calls.append(1); y = f.Y_2.to_numpy(float) if "Y_2" in f else f.iloc[:, -1].to_numpy(float); a = f.A2.to_numpy(float); return to(int(np.argmin([y[a == k].mean() for k in range(3)])))
attempt("survival outcome", [DynamicRegimen("q", (keep, FittedPolicy("rule", fit=low, target="fold_average")))], E1, fk=dict(outcome=["Y1", "Y2"]), outcome_learner=LogisticRegression(), q_bounds=None)
