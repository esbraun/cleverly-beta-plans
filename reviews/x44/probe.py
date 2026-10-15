"""X44 probe: DynamicDML coefficient sums versus static regimen contrasts.

Law S: the linear Markov structural model holds, so a static contrast equals the coefficient sum.
Law V: the period-2 blip depends on A1 (a time-varying history), so the structural model fails.
Law M: the structural model holds, but A2 and Y depend on S1, which the period-2 state omits.
"""

import sys
import warnings

import numpy as np
import pandas as pd
from econml.panel.dml import DynamicDML
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.longitudinal import LTMLE

warnings.filterwarnings("ignore")
expit = lambda x: 1 / (1 + np.exp(-x))  # noqa: E731


def draw(n, law, rng):
    w = rng.normal(size=n)
    s1 = 0.5 * w + rng.normal(size=n)
    a1 = rng.binomial(1, expit(0.4 * s1))
    s2 = 0.5 * s1 + 0.8 * a1 + rng.normal(size=n)
    lag = 1.2 * s1 if law == "M" else 0.0
    a2 = rng.binomial(1, expit(0.4 * s2 - 0.3 * a1 + lag))
    y = 1.0 * a1 + 0.5 * a2 + 0.7 * s2 + 0.3 * w + lag + rng.normal(size=n)
    if law == "V":
        y = y + 1.5 * a1 * a2
    return pd.DataFrame(dict(W=w, S1=s1, A1=a1, S2=s2, A2=a2, Y=y))


def truth(law):
    # E[Y(a1,a2)] = a1 + 0.5 a2 + 0.7 * 0.8 a1 (+1.5 a1 a2 under V); baseline and S1 terms cancel.
    def m(a1, a2):
        return a1 + 0.5 * a2 + 0.56 * a1 + (1.5 * a1 * a2 if law == "V" else 0.0)

    return {"10": m(1, 0) - m(0, 0), "01": m(0, 1) - m(0, 0), "11": m(1, 1) - m(0, 0)}


def dml(df, seed):
    n = len(df)
    groups = np.repeat(np.arange(n), 2)
    # period rows: state at t is (W, S_t, A_{t-1}); Y is the final outcome on both rows
    W = np.empty((2 * n, 3))
    W[0::2] = np.c_[df.W, df.S1, np.zeros(n)]
    W[1::2] = np.c_[df.W, df.S2, df.A1]
    T = np.empty(2 * n)
    T[0::2], T[1::2] = df.A1, df.A2
    Y = np.repeat(df.Y.to_numpy(), 2)
    est = DynamicDML(
        model_y=LinearRegression(),
        model_t=LogisticRegression(penalty=None),
        discrete_treatment=True,
        cv=2,
        random_state=seed,
    )
    est.fit(Y, T, X=None, W=W, groups=groups)
    th = np.ravel(est.const_marginal_effect())
    return {"10": th[0], "01": th[1], "11": th[0] + th[1]}


def lt(df):
    res = LTMLE(
        {"10": (1, 0), "01": (0, 1), "11": (1, 1), "00": (0, 0)},
        reference="00",
        outcome_learner=LinearRegression(),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(penalty=None),
        n_folds=1,
    ).fit(df, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[["S1"], ["S2"]])
    est = res.estimates
    out = {}
    for k in ("10", "01", "11"):
        key = next(x for x in est if x.startswith(f"ate_regimen[{k} vs 00"))
        out[k] = float(est[key].psi)
    return out


if __name__ == "__main__":
    n, reps = int(sys.argv[1]), int(sys.argv[2])
    for law in sys.argv[3].split(","):
        t = truth(law)
        rows = []
        for r in range(reps):
            df = draw(n, law, np.random.default_rng([r, ord(law)]))
            rows.append({**{f"dml_{k}": v for k, v in dml(df, r).items()},
                         **{f"lt_{k}": v for k, v in lt(df).items()}})
        f = pd.DataFrame(rows)
        print(f"law {law}  truth {t}")
        for k in ("10", "01", "11"):
            for m in ("dml", "lt"):
                c = f[f"{m}_{k}"]
                print(f"  {m:3s} {k}: mean {c.mean():+.4f} bias {c.mean()-t[k]:+.4f} "
                      f"bias/SE {(c.mean()-t[k])/(c.std()/np.sqrt(reps)):+.1f} sd {c.std():.4f}")
