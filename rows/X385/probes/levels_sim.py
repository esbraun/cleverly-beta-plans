"""Coverage of draws whose last node has a constant level, by what each rule does with them.

usage: levels_sim.py LAW ESTIMATOR SEED0 DRAWS.  One node, n = 400, a dynamic rule that treats
W above a cut, beside "never".  Intervals are the plug-in ones with every level status off.
"""

import sys
import time
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import level_rule as L
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin
from sklearn.linear_model import LogisticRegression as Log

from cleverly.inference.node_variance import hazard_bound

law, est, seed0, draws = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
# law: kind, share the rule treats, P(A=1), treated parameter, untreated parameter
LAWS = {
    "yn4": ("yn", 0.04, 0.3, 0.15, 0.2),  # about 5 treated followers
    "yn4b": ("yn", 0.04, 0.3, 0.40, 0.2),
    "yn10": ("yn", 0.10, 0.3, 0.10, 0.2),  # about 12 treated followers
    "yn10b": ("yn", 0.10, 0.5, 0.05, 0.2),  # about 20
    "yn30": ("yn", 0.30, 0.3, 0.05, 0.2),  # about 36
    "yn50": ("yn", 0.50, 0.3, 0.03, 0.2),  # about 60
    "yn50rare": ("yn", 0.50, 0.5, 0.02, 0.02),
    "zero10": ("zero", 0.10, 0.3, 0.10, 0.5),  # P(cost > 0) by level, gamma cost
    "zero30": ("zero", 0.30, 0.3, 0.05, 0.5),
    "huge50": ("huge", 0.50, 0.5, 0.005, 0.0),  # treated: 0, or 1000 with probability .005
    "huge10": ("huge", 0.10, 0.5, 0.02, 0.0),
    "gauss1": ("gauss", 0.02, 0.3, 0.0, 0.0),  # one to four treated followers, no defect
}
kind, treat, pa, p1, p0 = LAWS[law]
n = 400
L.install()


def draw(rng):
    w = rng.uniform(size=n)
    a = rng.binomial(1, pa, n)
    if kind == "yn":
        y = rng.binomial(1, np.where(a == 1, p1, p0)).astype(float)
    elif kind == "zero":
        y = rng.binomial(1, np.where(a == 1, p1, p0)) * np.round(rng.gamma(2.0, 2.5, n), 2)
    elif kind == "huge":
        y = np.where(a == 1, 1000.0 * rng.binomial(1, p1, n), np.round(rng.gamma(2.0, 2.5, n), 2))
    else:
        y = np.round(rng.normal(size=n), 6)
    return pd.DataFrame(dict(W=w, A=a, Y=y))


mean = {"yn": (p1, p0), "zero": (5 * p1, 5 * p0), "huge": (1000 * p1, 5.0), "gauss": (0, 0)}[kind]
rule_truth = treat * mean[0] + (1 - treat) * mean[1]
truth = {"rule": rule_truth, "vs": treat * (mean[0] - mean[1])}
rows = []
SEEN = []
held = L.shares


def shares(data, estimates, contributors, scaler, sizing="rev6"):
    SEEN.append((data, next(f for (f, *_) in contributors.values() if f.regimen.label == "rule")))
    return held(data, estimates, contributors, scaler, sizing)


L.shares = shares
for s in range(seed0, seed0 + draws):
    f = draw(np.random.default_rng(s))
    on = (f["W"] > 1 - treat) & (f.A == 1)
    if not on.any() or np.ptp(f.Y[on]) > 0:
        continue
    L.LOG.clear()
    r = {"ltmle": LTMLE, "sdr": SDR}[est](
        {
            "never": 0,
            "rule": DynamicRegimen("rule", (lambda h: (h["W"] > 1 - treat).astype(float),),
                                   rule_kind="known"),
        },
        reference="never",
        outcome_learner=Lin(),
        treatment_learner=Log(),
        n_folds=1,
        random_state=0,
        **({"q_bounds": (-1.0, 3000.0) if kind != "gauss" else (-10.0, 10.0)} if kind != "yn" else {}),
    ).fit(f, outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]])
    rec = L.LOG[-1]
    for name, e in r.estimates.items():
        if "rule" not in name:
            continue
        key = "vs" if "vs" in name else "rule"
        se = e.plugin_std_error
        # The shipped supplement on each level of six units or more, added to the variance.
        data, fit = SEEN[-1]
        _, _, eta, _, flat, _ = L.read(data, fit)
        add = 0.0
        for _, at, size, _, _ in flat:
            h = hazard_bound(size, 0.05)
            add += h * (1 - h) * float(eta[at] @ eta[at]) / n**2 if h <= 0.5 else np.nan
        wide = np.sqrt(se**2 + add) if kind == "yn" else np.nan
        rows.append(
            dict(sup=abs(e.psi - truth[key]) <= 1.96 * wide, small=np.isnan(add),
                 wider=wide / se, est=key, m=int(on.sum()), cov=abs(e.psi - truth[key]) <= 1.96 * se,
                 shown=e.supplies_inference,
                 **{k: rec[k].get(name, (0.0,))[0] for k in ("rev6", "three")})
        )
d = pd.DataFrame(rows)
if d.empty:
    print(law, est, "no constant draw in", draws)
    sys.exit()
for key, g in d.groupby("est"):
    line = [law, est, key, f"constant {len(g)}/{draws}", f"m {g.m.min()}-{g.m.max()}",
            f"plug-in covers {g['cov'].mean():.3f}"]
    for k in ("rev6", "three"):
        q = pd.cut(g[k], [-1, 0.01, 0.1, 1.01], labels=["plain", "label", "withheld"])
        line.append(k + " " + " ".join(f"{c}:{(q == c).sum()}({g['cov'][q == c].mean():.2f})" for c in q.cat.categories))
    big, few = g[~g.small], g[g.small]
    if kind == "yn" and len(big):
        line.append(f"6+ units: {len(big)} supplement covers {big['sup'].mean():.3f} wider x{big.wider.mean():.2f}")
    if len(few):
        shown = few[few.rev6 <= 0.1]
        line.append(f"under 6: {len(few)} covers {few['cov'].mean():.3f}, shown {len(shown)} covers {shown['cov'].mean():.3f}")
    print(" | ".join(line))
print("CPU", round(time.process_time()))
