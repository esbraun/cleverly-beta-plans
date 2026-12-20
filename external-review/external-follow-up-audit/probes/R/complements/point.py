"""X172-F10. Archived p14 with its frame and design helpers."""
from pathlib import Path
import sys
import cleverly

if Path(cleverly.__file__).resolve() != Path(sys.argv[1]).resolve() / "src/cleverly/__init__.py":
    raise RuntimeError("Expected the pinned library source")
print("begin", Path(__file__).stem, cleverly.__version__)

import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment

def frame(n=500, seed=0, p=4, effect=1.0, binary_y=False):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=(n, p))
    g = 1 / (1 + np.exp(-(0.4 * W[:, 0] - 0.3 * W[:, 1])))
    A = rng.binomial(1, g)
    mu = effect * A + W[:, 0] + 0.5 * W[:, 1] - 0.25 * W[:, 2]
    Y = rng.binomial(1, 1 / (1 + np.exp(-0.5 * mu))) if binary_y else mu + rng.normal(size=n)
    df = pd.DataFrame(W, columns=[f"W{j+1}" for j in range(p)])
    df["A"] = A; df["Y"] = Y.astype(float)
    return df

def design(p=4):
    return PointTreatment(outcome="Y", treatment="A", adjustment=tuple(f"W{j+1}" for j in range(p)))

from cleverly.validation import refute
df = frame(2000, seed=4)
planted = df.W1.to_numpy() + 2.0 * df.A.to_numpy() + np.random.default_rng(172).normal(size=len(df))
for cf in (False, True):
    kw = dict(cross_fit=cf, random_state=1)
    if cf: kw["q_bounds"] = (df.Y.min() - 1, df.Y.max() + 1)
    res = CausalStudy(df, design=design()).estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), **kw)
    for name, ctrl in (
        ("W1 exact", df.W1.to_numpy()),
        ("2*W1-W3", 2*df.W1.to_numpy()-df.W3.to_numpy()),
        ("constant", np.ones(len(df))),
        ("planted", planted),
    ):
        print(cf, name, "expect", "positive contrast near 2 with Wald statistic"
              if name == "planted" else "named degeneracy refusal")
        try:
            report = refute(res, tests=("negative_control_outcome",),
                            negative_control_outcome=ctrl, random_state=0)
        except cleverly.CleverlyError as err:
            print(cf, name, "observed", type(err).__name__, str(err))
        else:
            print(cf, name, "observed", report.to_frame().T.to_string())
            print(report.summary())
print("end point")
