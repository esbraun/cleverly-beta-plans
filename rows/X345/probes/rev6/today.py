"""What today's main reports, by route, when one level or one arm has one outcome value."""

import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import level_rule as L
from cleverly.interventions import Stochastic
from cleverly.longitudinal import IPSI, LTMLE, SDR, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin
from sklearn.linear_model import LogisticRegression as Log

from cleverly.interventions import Incremental
incr = [0.5, 2.0]
L.install()
n = 400


def half(h):
    return np.tile([0.5, 0.5], (n, 1))


STOCH = DynamicRegimen("mix", (Stochastic(half, "half", density_kind="known"),))
DYN = DynamicRegimen("mix", (lambda h: (h["W"] > 0.5).astype(float),), rule_kind="known")


def frame(value, kind, seed=3):
    rng = np.random.default_rng(seed)
    w = rng.uniform(size=n)
    a = rng.binomial(1, 0.4, n)
    other = rng.binomial(1, 0.3, n) if kind == "yn" else np.round(rng.gamma(2, 2.5, n), 2)
    return pd.DataFrame(dict(W=w, A=a, Y=np.where(a == 0, value, other).astype(float)))


def show(tag, r):
    rec = L.LOG[-1]["rev6"] if L.LOG else {}
    for name, e in r.estimates.items():
        share = rec.get(name, (float("nan"),))[0]
        print(f"{tag:34s} {name:28s} {e.inference:28s} {e.support.label:13s} share {share:.3f}")


for kind, value in (("yn", 0), ("cost", 0), ("cost", 5)):
    f = frame(value, kind)
    bounds = {} if kind == "yn" else {"q_bounds": (0.0, 100.0)}
    for label, plan in (("stoch", STOCH), ("dyn", DYN)):
        for cls in (LTMLE, SDR):
            L.LOG.clear()
            try:
                r = cls({"mix": plan, "always": 1, "never": 0}, reference="always",
                        outcome_learner=Lin(), treatment_learner=Log(), n_folds=1, random_state=0,
                        **bounds).fit(f, outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]])
                show(f"{kind}{value} {label} {cls.__name__}", r)
            except Exception as err:
                print(kind, value, label, cls.__name__, type(err).__name__, str(err)[:160])
    L.LOG.clear()
    try:
        r = IPSI(incr, outcome_learner=Lin(), treatment_learner=Log(), n_folds=1,
                 random_state=0, **bounds).fit(f, outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]])
        show(f"{kind}{value} IPSI", r)
    except Exception as err:
        print(kind, value, "IPSI", type(err).__name__, str(err)[:200])
