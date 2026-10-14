import warnings
import numpy as np
import pandas as pd
from cleverly.learners import GLM
from cleverly.interventions import Stochastic
from cleverly.longitudinal import SequentialGComputation, SequentialIPW, DynamicRegimen

ARMS = ("a", "b", "c")
TIGHT = GLM(tol=1e-14)

def expit(x):
    return 1 / (1 + np.exp(-x))

def draw3(n, seed, censor=True):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=n)
    def multi(eta1, eta2):
        e = np.column_stack([np.zeros(n), eta1, eta2])
        p = np.exp(e); p /= p.sum(1, keepdims=True)
        u = rng.uniform(size=n)
        return (u[:, None] > p.cumsum(1)).sum(1)
    a1 = multi(0.2 + 0.4 * w, -0.1 - 0.3 * w)
    c1 = rng.binomial(1, expit(2.0 + 0.3 * w - 0.3 * (a1 == 2))) if censor else np.ones(n, int)
    l2 = 0.5 * w + 0.3 * (a1 == 1) - 0.2 * (a1 == 2) + rng.normal(size=n)
    a2 = multi(0.1 + 0.5 * l2 + 0.3 * (a1 == 1), -0.2 - 0.4 * l2)
    c2 = rng.binomial(1, expit(1.8 + 0.3 * l2 + 0.2 * (a2 == 1))) if censor else np.ones(n, int)
    y = rng.binomial(1, expit(-0.3 + 0.4 * w + 0.5 * l2 + 0.3 * (a2 == 1) - 0.4 * (a2 == 2)))
    lab = np.asarray(ARMS, dtype=object)
    f = pd.DataFrame({
        "W": w,
        "A1": lab[a1],
        "C1": c1.astype(float),
        "L2": np.where(c1 == 1, l2, np.nan),
        "A2": np.where(c1 == 1, lab[a2], None),
        "C2": np.where(c1 == 1, c2, np.nan),
        "Y": np.where((c1 == 1) & (c2 == 1), y, np.nan),
        "wt": rng.uniform(0.5, 2.0, n),
    })
    return f

COLS3 = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]],
             censoring=["C1", "C2"], weights="wt")

def pol1(frame):
    w = np.asarray(frame["W"], float)
    p = np.column_stack([expit(w) * 0.6, 0.2 + 0 * w, 0.8 - expit(w) * 0.6])
    return pd.DataFrame(p, columns=list(ARMS))

def pol2(frame):
    w = np.asarray(frame["W"], float)
    p = np.column_stack([0.3 + 0 * w, expit(-w) * 0.5, 0.7 - expit(-w) * 0.5])
    return pd.DataFrame(p, columns=list(ARMS))

def rule2(frame):
    return np.where(np.asarray(frame["L2"]) > 0, "b", "c")

def regimens3(kind):
    if kind == "static":
        return {"bc": ("b", "c"), "aa": ("a", "a")}
    if kind == "rule":
        return {"rule": DynamicRegimen("rule", ("b", rule2), rule_kind="known"), "aa": ("a", "a")}
    if kind == "policy":
        return {"pol": DynamicRegimen("pol", (Stochastic(pol1, "p1", density_kind="known"),
                                               Stochastic(pol2, "p2", density_kind="known"))),
                "aa": ("a", "a")}

def fit(variant, regimens, frame, cols, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if variant == "gcomp":
            est = SequentialGComputation(regimens, outcome_learner=kw.pop("outcome", TIGHT),
                                         treatment_learner=TIGHT, censoring_learner=TIGHT,
                                         simultaneous=False, **kw)
        else:
            est = SequentialIPW(regimens, treatment_learner=TIGHT, censoring_learner=TIGHT,
                                simultaneous=False, normalization=variant, **kw)
        return est.fit(frame, **cols)

def fd_check(variant, regimens, frame, cols, rows=4, names=None, step=1e-5, seed=3, **kw):
    base = fit(variant, regimens, frame, cols, **kw)
    raw = frame["wt"].to_numpy(); scale = raw.mean(); n = raw.size
    rng = np.random.default_rng(seed)
    out = []
    for name in (names or list(base.estimates)):
        curve = base.influence_curves[name]
        for row in rng.choice(n, rows, replace=False):
            vals = []
            for s in (1.0, -1.0):
                m = frame.copy(); m.loc[m.index[row], "wt"] = raw[row] + s * step
                vals.append(fit(variant, regimens, m, cols, **kw).psi(name))
            num = (vals[0] - vals[1]) / (2 * step)
            ana = curve[row] / (n * raw[row] / scale) / scale
            out.append((name, int(row), num, ana, abs(num - ana) / max(abs(num), 1e-9)))
    return base, out
