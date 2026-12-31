"""Laws and fits shared by the X350 probes. Library: cleverly-tmle main 3896fb6b unless a probe says otherwise."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from cleverly.longitudinal import LTMLE, SDR, IPSI, DynamicRegimen
warnings.filterwarnings("ignore")
T2 = lambda: DecisionTreeClassifier(max_depth=3, min_samples_leaf=5, random_state=7)
RULE = DynamicRegimen("rule", (lambda h: np.asarray(h["W"]).astype(int),), rule_kind="known")
REG = {"rule": RULE, "ctl": 0}

def law(seed, n=600, p=(.5, 1.), share=.5, q=(.1, .2), m=None):
    """Followers of `rule` (A = W) fail by visit k with hazard p[k], from P with chance `share`; others by q."""
    g = np.random.default_rng(seed); w = np.repeat([0, 1], n // 2); a = g.integers(0, 2, n); f = a == w
    K = len(p); alive = np.ones(n, bool); d = {"W": w, "A": a}; kind = np.where(g.random(n) < share, "P", "Q")
    cum = np.zeros(n, bool)
    for k in range(K):
        e = alive & (g.random(n) < np.where(f, p[k], q[k])); alive &= ~e; cum |= e
        for c in "PQ": d[f"{c}{k+1}"] = (cum & (kind == c)).astype(int)
        d[f"E{k+1}"] = cum.astype(int)
    return pd.DataFrame(d)

def fit(d, model="hazard", regimens=REG, cols=None, horizons=None, any_event=False, cls=LTMLE, **k):
    K = sum(c.startswith("P") for c in d.columns); hz = horizons or list(range(1, K + 1))
    base = dict(reference="ctl", horizons=hz, n_folds=1, treatment_learner=LogisticRegression())
    if model == "hazard": base.update(survival_model="hazard", outcome_learner=T2())
    elif cls is LTMLE: base.update(survival_model="iterated_mean", outcome_learner=T2(), pseudo_learner=LinearRegression())
    else: base.update(outcome_learner=T2(), pseudo_learner=LinearRegression())
    base.update(k); extra = {x: base.pop(x) for x in ("id", "weights", "censoring", "time_varying") if x in base}
    out = [f"E{i+1}" for i in range(K)] if any_event else {c: [f"{c}{i+1}" for i in range(K)] for c in "PQ"}
    return cls(regimens, **base).fit(d, outcome=out, treatment="A", baseline=["W"], **extra)

def line(e): return f"{e.psi:.6f} se {e.plugin_std_error:.2e} {e.inference} [{e.support.label}] ci {ci(e)}"

def ci(e):
    try: return tuple(round(float(x), 6) for x in e.ci)
    except Exception: return "withheld"
