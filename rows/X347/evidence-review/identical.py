"""Fits without a limit target. Prints a digest of every estimate, curve, record and band. Run it on the base and on the prototype with X347=drop, and compare."""
import hashlib, os
from helpers import *
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier

g = np.random.default_rng(8); n = 500; w = np.repeat([0, 1], n // 2); a = g.integers(0, 2, n); f = a == w
y = [None, None, None]; alive = np.ones(n, bool); kind = g.integers(1, 3, n)
for t in range(3): e = alive & (g.random(n) < np.where(f, .15, .25)); alive &= ~e; y[t] = (~alive).astype(int)
L = (g.random(n) < .5).astype(float); keep = g.random(n) > .1
d = pd.DataFrame(dict(W=w, X=g.normal(size=n), A=a, c=np.arange(n) // 5, wt=g.uniform(.5, 2, n), **{f"Y{t + 1}": y[t] for t in range(3)}))
d["L"] = np.where(d.Y1 == 1, np.nan, L); Y = ["Y1", "Y2", "Y3"]
for j, z in ((1, "P"), (2, "Q")):
    for t in range(3): d[f"{z}{t + 1}"] = y[t] * (kind == j)
D2 = lambda: DecisionTreeClassifier(max_depth=2, min_samples_leaf=20)
regs = {"rule": rule, "one": 1, "ctl": 0}
cases = {
    "plain": ({}, {}), "one step": (dict(targeting="one_step"), {}), "isotonic": (dict(isotonic=True), {}), "folds": (dict(n_folds=3), {}),
    "repeats": (dict(n_folds=2, repeats=3), {}), "cluster weight": ({}, dict(id="c", weights="wt")), "bounds": (dict(node_bounds={2: (.01, .6)}, isotonic=True), {}),
    "bounds 0": (dict(node_bounds={1: (0., .5)}, targeting="one_step"), {}), "causes": ({}, dict(outcome={"P": ["P1", "P2", "P3"], "Q": ["Q1", "Q2", "Q3"]})),
    "later covariate": (dict(targeting="one_step", pseudo_learner=LinearRegression()), dict(time_varying=[[], ["L"], []])),
    "bootstrap": (dict(n_bootstrap=40, simultaneous=True), {}), "iterated mean bootstrap": (dict(survival_model="iterated_mean", targeting=None, pseudo_learner=LinearRegression(), n_bootstrap=40, simultaneous=True), {}),
}
for name, (kw, fx) in cases.items():
    call = dict(outcome=Y, treatment="A", baseline=["W", "X"]); call.update(fx)
    r = ltmle(regs, "ctl", [1, 2, 3], learner=D2(), mech=LogisticRegression(), **kw).fit(d, **call)
    h = hashlib.sha256()
    for k, e in r.estimates.items(): h.update(repr((k, e.psi, e.plugin_std_error, e.inference, table(r)[k][2])).encode()); h.update(np.asarray(e.influence_curve).tobytes())
    for k, x in r.fits.items():
        if x.hazard is not None: h.update(repr((k, x.hazard.converged, x.hazard.n_iter, x.hazard.trace)).encode())
    if r.bootstrap_band is not None: h.update(repr((r.bootstrap_band.critical_value, r.bootstrap_band.n_replicates)).encode())
    print(name, h.hexdigest()[:16], round(sum(e.psi for e in r.estimates.values()), 6), flush=True)
