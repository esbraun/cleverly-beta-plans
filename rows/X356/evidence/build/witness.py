import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor

from cleverly.bases import UserBasis, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.estimators import DRTMLE


def score_sample(seed):
    n = 1000
    rng = np.random.default_rng([seed, n])
    age = rng.normal(50, 10, n)
    sex = rng.binomial(1, 0.5, n) * 1.0
    w = rng.normal(size=n)
    rng.integers(0, 3, n)  # site
    p = expit(0.04 * (age - 50) + 0.5 * w)
    a = (rng.random(n) < p) * 1.0
    z = (age - 50) / 10
    eta = (
        -0.4
        + 0.4 * z
        + 0.5 * sex
        + 0.8 * w
        + 0.6 * z * w
        + a * (0.4 + 0.5 * z - 0.4 * sex)
    )
    y = 20 + 5 * eta + rng.normal(0, 5, n)
    return pd.DataFrame(dict(Y=y, A=a, age=age, sex=sex, W=w, p=p))


def fit(frame, kind, origin, unit):
    learner = (
        DecisionTreeRegressor(min_samples_leaf=40)
        if kind == "tree"
        else HistGradientBoostingRegressor(
            max_iter=200,
            learning_rate=0.05,
            max_leaf_nodes=15,
            min_samples_leaf=20,
            early_stopping=False,
            random_state=0,
        )
    )

    def design(x):
        v = origin + unit * ((x["age"] - 50) / 10)
        return np.column_stack((np.ones(len(v)), v, x["sex"]))

    basis = UserBasis(design, ("constant", "v", "sex"), ("age", "sex"), "known")
    return (
        DRTMLE(
            outcome_learner=LinearRegression(),
            cross_fit=False,
            simultaneous=False,
            random_state=0,
            reduced_outcome_learner=learner,
            effect_modification=EffectModification(
                basis, Modifiers(["age", "sex"]), "difference"
            ),
        )
        .fit(
            frame,
            outcome="Y",
            treatment="A",
            covariates=["age", "sex", "W"],
            treatment_probabilities=frame.p.to_numpy(),
        )
        .single()
    )


if __name__ == "__main__":
    import cleverly
    from pathlib import Path

    print(Path(cleverly.__file__).parts[-4:])
    for kind, seed in [("hgb", 9), ("tree", 5)]:
        f = score_sample(seed)
        a, b = [
            list(fit(f, kind, h, u).estimates.values())[1]
            for h, u in [(0, 1), (98.2, 0.9)]
        ]
        print(
            kind,
            seed,
            a.psi,
            0.9 * b.psi,
            a.plugin_std_error,
            abs(a.psi - 0.9 * b.psi) / a.plugin_std_error,
            flush=True,
        )
