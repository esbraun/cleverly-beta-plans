"""order_cost.py: how much the cuts by the row's own clever weight widen ordinary fits of the three kinds with one cut before.

Each sample has a visit without an event in an arm. The same fit is read with one cut and with the new cuts."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.interventions import Shift
from cleverly.longitudinal import estimator as E, sequential as Q
from tests.unit._unseen_history_support import drawn, share_of, quiet

ship, cells = E.boundary_loadings, Q.boundary_cells
one_cut = lambda fit: tuple(c._replace(order=np.ones(len(c.mass))) if c.mass is not None and c.order is None else c for c in cells(fit))


def frame(n, h, rng):
    w = rng.integers(0, 2, n).astype(float); d = {"W": w}; alive = np.ones(n, bool)
    for k in (1, 2):
        a = (rng.random(n) < .25 + .4 * w).astype(float); d[f"A{k}"] = np.where(alive, a, np.nan)
        c = rng.random(n) > .05; y = rng.random(n) < (h if k == 1 else h / 3)
        d[f"C{k}"] = np.where(alive, c, np.nan).astype(float); d[f"Y{k}"] = np.where(alive & c, y, np.nan).astype(float)
        alive = alive & c & ~y
    return pd.DataFrame(d)


def one(kind, n, h, seed):
    rng = np.random.default_rng([353, seed, n]); f = frame(n, h, rng)
    log = lambda: LogisticRegression(C=1e6, max_iter=2000)
    s = dict(outcome_learner=log(), pseudo_learner=LinearRegression(), treatment_learner=log(), censoring_learner=log(), n_folds=1, random_state=0, simultaneous=False)
    col = dict(outcome=["Y1", "Y2"], censoring=["C1", "C2"], treatment=["A1", "A2"], baseline=["W"])
    if kind == "drawn":
        plan = DynamicRegimen("plan", (drawn(lambda h: share_of(.3 + .3 * np.asarray(h["W"]), h), "a"), drawn(lambda h: share_of(.6, h), "b")))
    elif kind == "trim":
        plan = 1; s["ratio_trim"] = .95
    else:
        rng2 = np.random.default_rng([7, seed]); f["A1"] = rng2.normal(.4 * f.W, 1.0); f = f.drop(columns="A2")
        plan = Shift(.5, cap=10.0); s["survival_model"] = "hazard"; s.pop("pseudo_learner"); col |= dict(treatment="A1", continuous_treatment=["A1"])
    out = []
    def go():
        try:
            Q.boundary_cells = cells; new = LTMLE({"plan": plan}, **s).fit(f, **col)
            Q.boundary_cells = one_cut; old = LTMLE({"plan": plan}, **s).fit(f, **col)
        except Exception as x:
            return [type(x).__name__ + str(x)[:80]]
        return [(kind, n, new[k].std_error / old[k].std_error, new[k].std_error, e.node is not None) for k, e in old.estimates.items() if e.node is not None and e.supplies_inference]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); return go()


jobs = [(k, n, h, i) for k in ("drawn", "trim", "shift") for n, h in ((200, .02), (1000, .003)) for i in range(int(sys.argv[1]))]
rows = [r for part in Parallel(3)(delayed(one)(*j) for j in jobs) for r in part]
bad = [r for r in rows if isinstance(r, str)]
print(len(bad), "fits stopped", set(bad))
t = pd.DataFrame([r for r in rows if not isinstance(r, str)], columns=["kind", "n", "ratio", "se", "x"])
print(t.groupby(["kind", "n"]).ratio.describe(percentiles=[.5, .95]).round(3))
