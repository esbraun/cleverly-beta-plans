"""Random pipelines of one to three steps: each count against the rank of its design beyond the
intercept and the treatment. python repeat_fuzz.py SEED CASES
Before the repair, the dose also passes atoms=True to _countable."""
import collections, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
from sklearn.base import clone
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import (MinMaxScaler, PolynomialFeatures as PF, PowerTransformer, QuantileTransformer,
    RobustScaler, SplineTransformer, StandardScaler)
from sklearn.linear_model import LinearRegression
from cleverly._design_width import _countable
from cleverly.learners import GLM
seed, cases = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng([344, seed]); N = 800
def step():
    k = rng.integers(10)
    if k < 5:
        d = [1, 2, 3, (1, 1), (0, 2), (1, 2), (2, 2), (2, 3), (3, 3), (4, 4)][rng.integers(10)]
        return PF(d, interaction_only=bool(rng.integers(2)), include_bias=bool(rng.integers(2)))
    return [StandardScaler(), MinMaxScaler(), RobustScaler(), QuantileTransformer(n_quantiles=50), PowerTransformer(),
            SplineTransformer(n_knots=int(rng.integers(3, 5)), degree=2, include_bias=bool(rng.integers(2)))][rng.integers(6)]
def rank(Z):
    Z = Z - Z.mean(0); s = np.linalg.norm(Z, axis=0); Z = Z[:, s > 1e-7 * N ** .5] ; Z = Z / np.linalg.norm(Z, axis=0)
    return np.linalg.matrix_rank(Z, tol=1e-7) if Z.shape[1] else 0
tally, shown = collections.Counter(), 0
for _ in range(cases):
    kind = ["arms", "dose", "panel"][rng.integers(3)]; q = int(rng.integers(1, 4)); K = int(rng.integers(2, 6))
    W = rng.normal(size=(N, q)); a = rng.integers(K, size=N); I = (a[:, None] == np.arange(K)).astype(float)
    if kind == "arms": A = I[:, 1:]; held, kw = K - 1, dict(indicators=True)
    elif kind == "dose": A = np.c_[np.linspace(0, 3, K)[a], I]; held, kw = K - 1, dict(indicators=True)
    else: A = rng.integers(2, size=(N, 2)).astype(float); held, kw = 2, dict(indicators=False)
    steps = [step() for _ in range(rng.integers(1, 4))]
    Z = np.c_[A, W]
    for x in steps:
        # The width is read on a few rows first, so that no large design is built.
        small = clone(x).set_params(n_quantiles=5) if isinstance(x, QuantileTransformer) else clone(x)
        small.fit(rng.normal(size=(20, Z.shape[1]))); cols = getattr(small, "n_output_features_", getattr(small, "n_features_out_", Z.shape[1]))
        if cols > 250 or not cols: Z = None; break
        Z = x.fit_transform(Z)
    if Z is None or not np.isfinite(Z).all(): tally[kind, "large"] += 1; continue
    count = _countable(make_pipeline(*steps, LinearRegression()), held + q, held, **kw)
    if count == np.inf: tally[kind, "refused"] += 1; continue
    true = rank(np.c_[A, Z]) - rank(A)
    word = "exact" if count == true else "high" if count > true else "LOW"; tally[kind, word] += 1
    if word == "LOW" and shown < 12: shown += 1; print("LOW", kind, "groups", K, "q", q, count, "<", true, steps)
print(dict(sorted(tally.items())))
