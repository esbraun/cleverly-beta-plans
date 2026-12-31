"""Run from the library root with the library and its source directory on PYTHONPATH."""

import warnings
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.estimators import TMLE
from cleverly.exceptions import CapabilityError

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.simplefilter("ignore")
rng = np.random.default_rng(832671)
x = rng.normal(size=360)
a = rng.binomial(1, 0.5 + 0.15 * np.sign(x))
y = rng.binomial(1, 0.25 + 0.15 * a + 0.1 * (x > 0))
data = pd.DataFrame(
    {"X": x, "A": a, "Y": y, "Cost": 10 + x + y, "C": np.arange(len(x)) // 4, "W": 1.0}
)


def run(label, name, *, outcome="Y", folds=False, alpha=0.05, **design):
    engine = TMLE(
        estimands=(name,),
        cross_fit=folds,
        n_folds=5,
        alpha_sig=alpha,
        random_state=271,
        outcome_learner=LogisticRegression() if outcome == "Y" else LinearRegression(),
        treatment_learner=None if "treatment_probabilities" in design else LogisticRegression(),
    )
    result = engine.fit(data, outcome=outcome, treatment="A", covariates=["X"], **design).single()
    start = perf_counter()
    print(label, flush=True)
    try:
        print(result.check_interval(n_draws=20, random_state=90217).summary().as_text(width=118))
    except CapabilityError as error:
        print(error.refusal.reason.value, str(error))
    print(f"{perf_counter() - start:.2f} seconds", flush=True)


run("In sample", "ate")
run("Five folds", "ey1", folds=True, alpha=0.1)
data["A"] = rng.binomial(1, 0.5, len(x))
data["Y"] = rng.binomial(1, 0.3 + 0.15 * data.A + 0.05 * (x > 0))
run("Randomized", "rr", treatment_probabilities=np.full(len(x), 0.5))
run("Cost", "ate", outcome="Cost")
run("Clusters", "ate", id="C")
run("Equal weights", "ate", weights="W")
