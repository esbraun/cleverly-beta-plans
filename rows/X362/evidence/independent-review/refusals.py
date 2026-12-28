"""Each refusal of the level check against a rule written out here.

A fit must be refused exactly when, for some fold k, fold k's own policy sends a row at risk to a level that no
follower among fold k's training rows has. Shared policies use the same rule with one policy for all folds.
"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import DoseQuantile, FittedPolicy, ModifiedPolicy, Randomizer, Shift, Stochastic
from cleverly.learners.crossfit import Folds
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen, estimator
M = lambda f, **k: ModifiedPolicy("p", apply=f, policy_kind="known", **k)
Z = lambda h: np.asarray(h["Z"]) == 1
maps = {"keep": lambda a, z: [a], "cap": lambda a, z: [np.minimum(a, 1)], "two": lambda a, z: [0 * a + 2], "reach": lambda a, z: [np.where(z, 2, np.minimum(a, 1))], "mix": lambda a, z: [np.minimum(a, 1), np.where(z, 2, 0)]}
def pol(nm):
    f = maps[nm]
    if nm == "mix": return M(lambda a, h, e: np.where(np.asarray(e) == 1, f(np.asarray(a), Z(h))[1], f(np.asarray(a), Z(h))[0]), randomizer=Randomizer((0, 1), (.6, .4)))
    return M(lambda a, h: f(np.asarray(a), Z(h))[0].astype(float))
kind, seed = sys.argv[1], int(sys.argv[2]); rng = np.random.default_rng(seed); tab = {}
for rep in range(int(sys.argv[3])):
    V = int(rng.integers(2, 5)); m = 60 * V; own = rng.permutation(np.repeat(np.arange(V), 60))
    d = pd.DataFrame(dict(Z=(rng.uniform(size=m) < rng.choice([.02, .3])).astype(int), A1=rng.integers(0, 2, m), B=rng.integers(0, 2, m), D=rng.normal(size=m)))
    # Rare level: a few rows, often all held out by one fold.
    k0 = rng.integers(V); pool = np.flatnonzero((own == k0) if rng.uniform() < .7 else own >= 0); d.loc[rng.choice(pool, 3, replace=False), "B"] = 2
    d["Y"] = d.B + d.D + rng.normal(size=m)
    if d.B.max() < 2: continue
    estimator._SequentialEstimator._folds = lambda self, data, seed=None, o=own, V=V: Folds(assignment=o, n_folds=V)
    names = [str(x) for x in rng.choice(list(maps), V)]
    if kind != "fitted": names = [names[0]] * V
    if kind == "fitted" or kind == "same":
        it = iter([pol(x) for x in names]); node = FittedPolicy("f", fit=lambda fr, it=it: next(it), target="fold_average")
    elif kind == "stochastic":
        q = [np.array([.5, .5, 0]), np.array([.2, .3, .5]), np.array([0, 0, 1.])][rng.integers(3)]; node = Stochastic(lambda h, q=q: np.tile(q, (len(h), 1)), "s", density_kind="known")
    else: node = pol(names[0])
    static = rng.uniform() < .5
    first = {"tuned-pop": Shift(.3, cap=DoseQuantile(.8), target="population"), "tuned-fold": Shift(.3, cap=DoseQuantile(.8), target="fold_average")}.get(kind, 1 if static else M(lambda a, h: np.asarray(a)))
    dose = kind.startswith("tuned"); tr = ["D", "B"] if dose else ["A1", "B"]
    fol = (d.A1.to_numpy() == 1) if (static and not dose) else np.ones(m, bool)
    b, z = d.B.to_numpy(), d.Z.to_numpy() == 1; want = False
    for k in range(V):
        have = {c for c in range(3) if ((own != k) & fol & (b == c)).any()}
        need = {c for c in range(3) if q[c] > 0} if kind == "stochastic" else {int(c) for x in maps[names[k]](b, z) for c in np.unique(x[fol])}
        # A one-hot stochastic policy runs as a rule, whose followers must have the level.
        want |= not need <= have
    g = {"B": {c: np.full(m, 1 / 3) for c in range(3)}}
    if not dose: g["A1"] = {c: np.full(m, .5) for c in range(2)}
    res = {}
    for E in (LTMLE, SDR):
        if kind in ("fitted", "same"): it = iter([pol(x) for x in names]); node = FittedPolicy("f", fit=lambda fr, it=it: next(it), target="fold_average")
        try:
            E([DynamicRegimen("q", (first, node))], outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=V, q_bounds=(-9., 12.), random_state=0, simultaneous=False).fit(d, outcome="Y", treatment=tr, baseline=["Z"], treatment_probabilities=g, **({"continuous_treatment": ["D"]} if dose else {})); got = "ran"
        except Exception as e: got = "refused" if "puts probability on" in str(e) or "no row" in str(e) else type(e).__name__ + ":" + str(e)[:90]
        key = (kind, E.__name__, "should refuse" if want else "should run", got); tab[key] = tab.get(key, 0) + 1
for k, v in sorted(tab.items()): print(*k, v, sep=" | ")
