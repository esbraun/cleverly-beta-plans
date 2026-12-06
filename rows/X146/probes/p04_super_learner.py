"""X146 probe 04: SuperLearner as a public scikit-learn estimator.

Checks the meta-learners (weights on the simplex; cc_ls against a brute-force simplex search;
nnloglik against a brute-force log-likelihood search; the nnls rescaling), a multiclass then
binary refit (CDR-002), string class labels, pandas input, sklearn.clone and pickling, the
failure message of a dropped candidate, n smaller than the fold count, and a one-row class.

Run: python -I p04_super_learner.py
"""

from __future__ import annotations

import itertools
import pickle
import traceback
import warnings

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.base import clone
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from cleverly import SuperLearner


def attempt(label, func):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            out = func()
            print(f"[{label}] OK {out}")
        except Exception as exc:  # noqa: BLE001
            tb = traceback.format_exc().strip().splitlines()
            print(f"[{label}] FAIL {type(exc).__name__}: {str(exc)[:240]} | {tb[-3].strip()[:140]}")
    for w in caught:
        print(f"    warn {w.category.__name__}: {str(w.message)[:200]}")


def simplex_grid(k, step=0.01):
    ticks = np.arange(0, 1 + 1e-12, step)
    for combo in itertools.product(ticks, repeat=k - 1):
        if sum(combo) <= 1 + 1e-12:
            yield np.array([*combo, 1 - sum(combo)])


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    n = 600
    x = rng.normal(size=(n, 3))
    yr = x[:, 0] + 0.5 * np.sin(3 * x[:, 1]) + rng.normal(scale=0.5, size=n)
    yb = (rng.uniform(size=n) < 1 / (1 + np.exp(-(x[:, 0] + np.sin(3 * x[:, 1]))))).astype(float)

    reg_lib = [("lin", LinearRegression()), ("tree", DecisionTreeRegressor(max_depth=4, random_state=0)), ("mean", DummyRegressor())]
    clf_lib = [("logit", LogisticRegression()), ("tree", DecisionTreeClassifier(max_depth=4, random_state=0)), ("prior", DummyClassifier())]

    # Meta-learners: weights on the simplex, and optimality against a brute-force grid.
    for meta in ("auto", "cc_ls", "nnls", "discrete"):
        sl = SuperLearner(library=reg_lib, meta_learner=meta, n_folds=5, random_state=1).fit(x, yr)
        z = sl.cv_predictions_
        risk = lambda w: float(np.mean((z @ w - yr) ** 2))  # noqa: E731
        best = min(simplex_grid(z.shape[1]), key=risk)
        print(f"[reg {meta}] weights={np.round(sl.coef_, 4)} sum={sl.coef_.sum():.6f} risk={risk(sl.coef_):.6f} grid_best={risk(best):.6f}")
    for meta in ("auto", "nnloglik", "cc_ls", "nnls", "discrete"):
        sl = SuperLearner(library=clf_lib, meta_learner=meta, n_folds=5, random_state=1).fit(x, yb)
        z = np.clip(sl.cv_predictions_, 1e-9, 1 - 1e-9)
        nll = lambda w: float(-np.mean(yb * np.log(np.clip(z @ w, 1e-9, 1 - 1e-9)) + (1 - yb) * np.log(np.clip(1 - z @ w, 1e-9, 1 - 1e-9))))  # noqa: E731
        best = min(simplex_grid(z.shape[1]), key=nll)
        print(f"[clf {meta}] weights={np.round(sl.coef_, 4)} sum={sl.coef_.sum():.6f} nll={nll(sl.coef_):.6f} grid_best={nll(best):.6f}")

    # CDR-002: multiclass then binary refit.
    y3 = rng.integers(0, 3, size=n).astype(float)

    def refit():
        sl = SuperLearner(library=clf_lib, n_folds=3, random_state=1, task="classification")
        sl.fit(x, y3)
        sl.fit(x, yb)
        p = sl.predict_proba(x)
        return f"is_multiclass={getattr(sl, 'is_multiclass', '?')} proba_shape={p.shape} rows_sum_to_1={np.allclose(p.sum(1), 1)}"

    attempt("multiclass-then-binary refit", refit)

    # String labels, as a user of the public estimator would pass them.
    ys = np.where(yb == 1, "yes", "no")
    attempt("string labels", lambda: SuperLearner(library=clf_lib, n_folds=3, random_state=1, task="classification").fit(x, ys).classes_)
    yb12 = yb + 1
    attempt(
        "labels {1,2}",
        lambda: (lambda sl: f"classes_={sl.classes_} proba[:2]={np.round(sl.predict_proba(x[:2]), 3).tolist()} mean_label2={yb12.mean() - 1:.3f} mean_proba_col1={sl.predict_proba(x)[:, 1].mean():.3f}")(
            SuperLearner(library=clf_lib, n_folds=3, random_state=1, task="classification").fit(x, yb12)
        ),
    )

    # pandas input with a string column.
    frame = pd.DataFrame({"a": x[:, 0], "b": x[:, 1], "c": np.where(x[:, 2] > 0, "u", "v")})
    attempt("pandas with string column", lambda: SuperLearner(library=reg_lib, n_folds=3, random_state=1).fit(frame, yr).coef_)
    attempt("pandas numeric", lambda: SuperLearner(library=reg_lib, n_folds=3, random_state=1).fit(frame[["a", "b"]], yr).predict(frame[["a", "b"]])[:2])

    # clone and pickle with a CatBoost candidate.
    def clone_pickle():
        sl = SuperLearner(library=[("cb", CatBoostClassifier(iterations=50, verbose=0, allow_writing_files=False)), ("logit", LogisticRegression())], n_folds=3, random_state=1)
        c = clone(sl)
        fitted = c.fit(x, yb)
        back = pickle.loads(pickle.dumps(fitted))
        return f"weights={np.round(fitted.coef_, 3)} pickle_equal={np.array_equal(back.predict_proba(x), fitted.predict_proba(x))}"

    attempt("clone+pickle catboost", clone_pickle)

    # A candidate that always raises: is the reason given?
    class Broken(LinearRegression):
        def fit(self, X, y, sample_weight=None):
            raise RuntimeError("deliberate failure inside the candidate")

    attempt("dropped candidate", lambda: SuperLearner(library=[("ok", LinearRegression()), ("broken", Broken())], n_folds=3, random_state=1).fit(x, yr).learner_names_)

    # A candidate that runs out of memory: dropped silently or raised?
    class Oom(LinearRegression):
        def fit(self, X, y, sample_weight=None):
            raise MemoryError("simulated")

    attempt("MemoryError candidate", lambda: SuperLearner(library=[("ok", LinearRegression()), ("oom", Oom())], n_folds=3, random_state=1).fit(x, yr).learner_names_)

    # n below the fold count, and a class with one row.
    attempt("n=4 n_folds=10", lambda: SuperLearner(library=reg_lib, n_folds=10, random_state=1).fit(x[:4], yr[:4]).coef_)
    one = np.zeros(50)
    one[0] = 1
    attempt("one positive row", lambda: SuperLearner(library=clf_lib, n_folds=5, random_state=1, task="classification").fit(x[:50], one).coef_)
    attempt("all-zero target", lambda: SuperLearner(library=clf_lib, n_folds=5, random_state=1, task="classification").fit(x[:50], np.zeros(50)).predict_proba(x[:2]))
    attempt("NaN in X", lambda: SuperLearner(library=reg_lib, n_folds=3, random_state=1).fit(np.where(rng.uniform(size=x.shape) < 0.01, np.nan, x), yr).coef_)
