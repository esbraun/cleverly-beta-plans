import sys, warnings, itertools, time
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.interventions import (
    FittedPolicy,
    Incremental,
    ModifiedPolicy,
    Stochastic,
    Shift,
    DoseQuantile,
)
from cleverly.longitudinal import LTMLE, DynamicRegimen

root = Path(cleverly.__file__).resolve().parents[2]
assert root == Path(sys.argv[1]).resolve()
print(root.name, "src/cleverly", np.__version__)


def panel(seed=3):
    rng = np.random.default_rng(seed)
    n = 400
    w = rng.normal(size=n)
    a, b = rng.integers(0, 2, (2, n))
    return pd.DataFrame(
        dict(
            W=w,
            A1=a,
            A2=b,
            P=0.5,
            Y=a + b + w + rng.normal(size=n),
            id=np.arange(n) // 40,
        )
    )


def arm(j):
    return ModifiedPolicy(
        str(j), apply=lambda a, h: np.full(len(a), float(j)), policy_kind="known"
    )


def script(seq=(1, 0, 1, 0, 1)):
    calls = []

    def fit(rows):
        calls.append(len(rows))
        return arm(seq[len(calls) - 1])

    return FittedPolicy("rule", fit=fit, target="fold_average"), calls


T = Incremental(2.0)
S = Stochastic(
    lambda h: np.tile([1 / 3, 2 / 3], (len(h), 1)), "q", density_kind="known"
)


def run(nodes, k=5, v=None, frame=None, cols=None, extra=(), **kw):
    options = dict(
        outcome_learner=LinearRegression(),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(),
        q_bounds=(-9.0, 9.0),
        n_folds=k,
        random_state=0,
        cluster_variance=v or "influence_curve",
        simultaneous=False,
    )
    data = dict(
        outcome="Y",
        treatment=["A1", "A2"],
        baseline=["W"],
        treatment_probabilities={a: {0: "P", 1: "P"} for a in ["A1", "A2"]},
    )
    if v:
        data.update(id="id")
    return LTMLE([DynamicRegimen("p", nodes), *extra], **(options | kw)).fit(
        panel() if frame is None else frame, **(data | (cols or {}))
    )


def est(r):
    return next(iter(r.estimates.values()))


if __name__ == "__main__":
    for k, v in [(1, None), (5, None), (5, "influence_curve"), (5, "jackknife")]:
        for x, y in itertools.product("1TF", repeat=2):

            def node(z):
                return dict(zip("1TF", [1, T, script((1,) * 5)[0]]))[z]

            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter("always")
                try:
                    r = run((node(x), node(y)), k, v)
                    a = est(r)
                    ans = (round(a.psi, 5), a.std_error)
                    if x + y == "TF":
                        print(vars(a).keys())
                except Exception as e:
                    ans = (type(e).__name__, str(e)[:100])
                print(
                    k, v, x + y, ans, sorted(set(type(w.message).__name__ for w in ws))
                )
