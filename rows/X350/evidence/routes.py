"""Routes the challenge names or misses. routes.py [name ...]; prints the settings off and drop, and the iterated mean where it applies."""
import os, sys
from helpers import *
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier

g = np.random.default_rng(4); n = 600; w = np.repeat([0, 1], n // 2); a = g.integers(0, 2, n); f = a == w
T2 = lambda: DecisionTreeClassifier(max_depth=3, min_samples_leaf=5)


def run(tag, make, modes=("off", "drop", "iter")):
    for m in modes:
        os.environ["X347"] = "off" if m == "iter" else m
        k = dict(survival_model="iterated_mean", targeting=None, pseudo_learner=LinearRegression()) if m == "iter" else {}
        try: r = make(k)
        except Exception as x: print(tag, m, type(x).__name__, str(x)[:230]); continue
        show(f"{tag} {m}", r)
        yield m, r


def causes(k, bounds=None, hz=(1, 2), p=(.5, 1.), iso=False, mode="split", al=None):
    """Two causes. split: every follower fails by visit 2, half of each cause."""
    q = np.random.default_rng(6); c1 = np.where(f, q.random(n) < p[0], q.random(n) < .1); c2 = ~c1 & np.where(f, q.random(n) < p[1], q.random(n) < .2)
    kind = q.integers(1, 3, n) if mode == "split" else np.where(f, 2, q.integers(1, 3, n))
    d = pd.DataFrame(dict(W=w, A=a, **{f"{z}{t}": (e & (kind == i)).astype(int) for i, z in ((1, "P"), (2, "Q")) for t, e in ((1, c1), (2, c1 | c2))}))
    kw = {} if bounds is None else dict(node_bounds=bounds)
    if al: kw["targeting"] = al
    return ltmle({"rule": rule, "ctl": 0}, "ctl", list(hz), learner=T2(), isotonic=iso, **kw, **k).fit(d, outcome={"P": ["P1", "P2"], "Q": ["Q1", "Q2"]}, treatment="A", baseline=["W"])


want = sys.argv[1:]
if "total" in want:
    for m, r in run("both causes", causes):
        print(r.incidence_total().to_string())
if "absent" in want:
    for m, r in run("cause 1 absent", lambda k: causes(k, mode="absent", p=(.2, .3))): pass
if "bootstrap" in want:
    y = np.where(~f, g.random(n) < .2, 0).astype(int); d = pd.DataFrame(dict(W=w, A=a, Y1=y))
    for m, r in run("percentile", lambda k: ltmle({"rule": rule, "ctl": 0}, "ctl", [1], learner=T2(), n_bootstrap=60, simultaneous=True, **k).fit(d, outcome=["Y1"], treatment="A", baseline=["W"])):
        for q, e in r.estimates.items(): print("   ", q, getattr(e, "bootstrap", None))
        print("    band", r.bootstrap_band and sorted(r.bootstrap_band.bands), r.simultaneous and sorted(r.simultaneous.bands))
if "arms" in want:
    b = g.integers(0, 3, n); r3 = DynamicRegimen("rule", (lambda h: 2 * np.asarray(h["W"]).astype(int),), rule_kind="known")
    y = np.where(b == 2 * w, 0, g.random(n) < .2).astype(int); y2 = np.maximum(y, g.random(n) < .1); d = pd.DataFrame(dict(W=w, A=b, Y1=y, Y2=y2, c=np.arange(n) // 6, wt=g.uniform(.5, 2, n)))
    d.loc[d.Y1 == 1, "Y2"] = 1
    for m, r in run("three arms", lambda k: ltmle({"rule": r3, "one": 1, "ctl": 0}, "ctl", [1, 2], learner=T2(), mech=T2(), **k).fit(d, outcome=["Y1", "Y2"], treatment="A", baseline=["W"], id="c", weights="wt")): pass
if "repeats" in want:
    y = np.where(f, 0, g.random(n) < .2).astype(int); y2 = np.maximum(y, g.random(n) < .1); d = pd.DataFrame(dict(W=w, A=a, Y1=y, Y2=y2))
    for m, r in run("repeats", lambda k: ltmle({"rule": rule, "ctl": 0}, "ctl", [1, 2], learner=T2(), n_folds=3, repeats=3, **k).fit(d, outcome=["Y1", "Y2"], treatment="A", baseline=["W"])):
        e = r.rmst("rule", 2); print("    rmst", e.psi, e.plugin_std_error, e.inference)
if "excluded" in want:
    y = np.where(f, 0, g.random(n) < .2).astype(int); y2 = np.maximum(y, g.random(n) < .1); d = pd.DataFrame(dict(W=w, A=a, Y1=y, Y2=y2))
    for m, r in run("bound .01", lambda k: ltmle({"rule": rule, "ctl": 0}, "ctl", [1, 2], learner=T2(), isotonic=True, node_bounds={1: (.01, .5)}, **k).fit(d, outcome=["Y1", "Y2"], treatment="A", baseline=["W"]), ("off", "drop")):
        e = r.rmst("rule", 2); print("    rmst", e.psi, e.plugin_std_error, e.inference)
if "cause bounds" in want:  # one cause at its lower bound beside an ordinary one: do the incidences stay below 1 in sum?
    for m, r in run("cause bound", lambda k: causes(k, mode="absent", p=(.6, .9), bounds={1: {}, } and {"P": {1: (.05, .3), 2: (.05, .3)}, "Q": {1: (.0, .7), 2: (.0, .7)}}), ("off", "drop")): print(r.incidence_total().to_string())
