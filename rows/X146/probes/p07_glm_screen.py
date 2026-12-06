"""X146 probe 07: GLM, ParametricOutcome and the outcome screen on edge inputs (C3, C4).

GLM against scikit-learn's unpenalized fits; aliased and constant columns; perfect separation;
zero weights; a multinomial target; interactions. The covariate screen: a known law (the
confounders are kept, a pure instrument may go), constant and duplicated covariates, p > n,
and screen_treatment=True on the study API with CatBoost and a weighted design.

Run: python -I p07_glm_screen.py
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.learners import GLM, ParametricOutcome, screen_by_outcome


def attempt(label, func):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            print(f"[{label}] OK {func()}")
        except Exception as exc:  # noqa: BLE001
            print(f"[{label}] {type(exc).__name__}: {str(exc)[:220]}")
    for w in {(w.category.__name__, str(w.message)[:160]) for w in caught}:
        print(f"    warn {w[0]}: {w[1]}")


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    n = 2000
    x = rng.normal(size=(n, 4))
    yb = (rng.uniform(size=n) < 1 / (1 + np.exp(-(x @ [1, -0.5, 0.2, 0])))).astype(float)
    yc = x @ [1, 2, 3, 0] + rng.normal(size=n)

    def vs_sklearn():
        g = GLM().fit(x, yb)
        s = LogisticRegression(C=np.inf, tol=1e-12, max_iter=10000).fit(x, yb)
        gl = GLM(family="gaussian").fit(x, yc)
        l = LinearRegression().fit(x, yc)
        return (
            f"binomial maxdiff={np.max(np.abs(g.predict(x) - s.predict_proba(x)[:, 1])):.2e} "
            f"gaussian maxdiff={np.max(np.abs(gl.predict(x) - l.predict(x))):.2e} family_auto_binary={g.family_}"
        )

    attempt("GLM vs sklearn", vs_sklearn)
    aliased = np.column_stack([x, x[:, 0] + x[:, 1], np.ones(n)])
    attempt("GLM aliased + constant", lambda: (lambda g: f"active={g.active_.tolist()} maxdiff={np.max(np.abs(g.predict(aliased) - GLM().fit(x, yb).predict(x))):.2e}")(GLM().fit(aliased, yb)))
    sep = (x[:, 0] > 0).astype(float)
    attempt("GLM perfect separation", lambda: (lambda g: f"n_iter={g.n_iter_} max|coef|={np.max(np.abs(g.coef_)):.1f} pred range=({g.predict(x).min():.2e},{g.predict(x).max():.2e})")(GLM().fit(x, sep)))
    w0 = np.ones(n)
    w0[:1000] = 0
    attempt(
        "GLM zero weights equal subset",
        lambda: f"maxdiff={np.max(np.abs(GLM().fit(x, yb, sample_weight=w0).predict(x) - GLM().fit(x[1000:], yb[1000:]).predict(x))):.2e}",
    )
    y3 = rng.integers(0, 3, size=n)
    attempt("GLM multinomial", lambda: (lambda g: f"family={g.family_} classes={g.classes_.tolist()} rows_sum={np.allclose(g.predict_proba(x).sum(1), 1)}")(GLM().fit(x, y3)))
    attempt("GLM labels {1,2}", lambda: (lambda g: f"family={g.family_} classes={getattr(g, 'classes_', None)} meanP(col1)={g.predict_proba(x)[:, 1].mean():.3f} mean(y==2)={(yb + 1 == 2).mean():.3f}")(GLM().fit(x, (yb + 1).astype(int))))
    attempt("GLM interactions=2 p=4", lambda: GLM(interactions=2).fit(x, yb).coef_.shape)
    attempt("GLM NaN in X", lambda: GLM().fit(np.where(rng.uniform(size=x.shape) < 0.01, np.nan, x), yb).coef_)
    attempt("ParametricOutcome on non-0/1 target", lambda: ParametricOutcome(features="main_terms").fit(x, yc).coef_)

    # Screen on a known law: W0 confounder, W1 outcome-only, W2 instrument, W3..W9 noise.
    p = 10
    w = rng.normal(size=(n, p))
    a = (rng.uniform(size=n) < 1 / (1 + np.exp(-(0.8 * w[:, 0] + 1.0 * w[:, 2])))).astype(float)
    y = w[:, 0] + w[:, 1] + a + rng.normal(size=n)
    attempt("screen known law", lambda: np.flatnonzero(screen_by_outcome(w, a, y, min_retain=1)).tolist())
    attempt("screen constant+duplicate", lambda: np.flatnonzero(screen_by_outcome(np.column_stack([w, np.ones(n), w[:, 0]]), a, y, min_retain=1)).tolist())
    attempt("screen p>n", lambda: int(screen_by_outcome(rng.normal(size=(80, 200)), a[:80], y[:80]).sum()))
    attempt("screen constant outcome", lambda: int(screen_by_outcome(w, a, np.zeros(n), min_retain=1).sum()))
    attempt("screen one-arm treatment", lambda: int(screen_by_outcome(w, np.ones(n), y, min_retain=1).sum()))
    attempt("screen NaN covariate", lambda: int(screen_by_outcome(np.where(rng.uniform(size=w.shape) < 0.01, np.nan, w), a, y, min_retain=1).sum()))

    frame = pd.DataFrame(w, columns=[f"W{i}" for i in range(p)]).assign(A=a.astype(int), Y=y, wt=rng.uniform(0.5, 2, n))
    for weights in (None, "wt"):
        design = PointTreatment(outcome="Y", treatment="A", adjustment=tuple(f"W{i}" for i in range(p)), weights=weights)
        effect = CausalStudy(frame, design=design).identify(ATE(reference=0))

        def screened():
            r = effect.estimate(
                outcome_learner=LinearRegression(),
                treatment_learner=CatBoostClassifier(iterations=100, verbose=0, allow_writing_files=False),
                screen_treatment=True,
                n_folds=3,
                random_state=1,
                q_bounds=(float(y.min()) - 1, float(y.max()) + 1),
            )
            return f"psi={r['ate'].psi:.4f} (truth 1) se={r['ate'].std_error:.4f} support={r.to_frame()['support'].iloc[0]} fit_warnings={len(r.fit_warnings)}"

        attempt(f"screen_treatment=True weights={weights}", screened)
