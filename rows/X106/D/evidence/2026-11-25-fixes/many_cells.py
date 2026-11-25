"""Post-nuisance traced peak with many cells (review finding M4).  Usage: many_cells.py <arm> [strata] [n]

Traced from ``_target`` entry to the band's end, as cell M1; prints MiB and the digest of every
estimate (psi, SE, influence curve) so the arms can be compared.
"""
import hashlib, os, sys, tracemalloc, warnings

arm = os.path.realpath(sys.argv[1]); strata = int(sys.argv[2]) if len(sys.argv) > 2 else 150
n = int(sys.argv[3]) if len(sys.argv) > 3 else 20_000
sys.path[:0] = [os.path.join(arm, "src"), arm]
import numpy as np, pandas as pd  # noqa: E402
from scipy.special import expit  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
import cleverly  # noqa: E402
from cleverly.dose_response import DoseResponse  # noqa: E402
from cleverly.estimators import DoseResponseTMLE  # noqa: E402
from cleverly.estimators import dose_response as dr  # noqa: E402
from cleverly.learners import GLM  # noqa: E402

assert os.path.realpath(cleverly.__file__).startswith(arm + os.sep)
warnings.simplefilter("ignore")
rng = np.random.default_rng(7)
w = rng.normal(size=(n, 3))
frame = pd.DataFrame(w, columns=["W1", "W2", "W3"])
frame["V"] = rng.integers(0, strata, n).astype(float)
frame["A"] = rng.normal(2.5 + 0.6 * w[:, 0], 1.2)
frame["Y"] = rng.binomial(1, expit(-1 + 0.5 * frame["A"] - 0.08 * frame["A"] ** 2 + 0.4 * w[:, 0]))
traced = {}
target, band = DoseResponseTMLE._target, dr.simultaneous_bands


def wrapped_target(self, *a, **k):
    if "base" not in traced:
        traced["base"] = tracemalloc.get_traced_memory()[0]
        tracemalloc.reset_peak()
    return target(self, *a, **k)


def wrapped_band(*a, **k):
    out = band(*a, **k)
    traced["peak"] = tracemalloc.get_traced_memory()[1] - traced["base"]
    return out


DoseResponseTMLE._target = wrapped_target
dr.simultaneous_bands = wrapped_band
engine = DoseResponseTMLE(
    DoseResponse.spanning((1.5, 3.5), 4, fractions=(0.5,)), outcome_learner=GLM(family="binomial"),
    treatment_learner=LogisticRegression(max_iter=1000), n_folds=2, random_state=1, density_bins=8,
    n_replicates=200,
)
tracemalloc.start()
result = engine.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "V"], strata=["V"])
tracemalloc.stop()
digest = hashlib.sha256()
for name, est in result.estimates.items():
    digest.update(name.encode() + np.float64(est.psi).tobytes() + np.float64(est.std_error).tobytes())
    digest.update(np.asarray(est.influence_curve, dtype=float).tobytes())
print(f"cells {len(result.estimates)} peak {traced['peak'] / 2**20:.1f} MiB digest {digest.hexdigest()[:16]}")
