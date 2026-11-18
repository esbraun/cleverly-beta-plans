"""End-to-end SurvivalDRTMLE digests for one arm (run from the arm's worktree).

Prints one line per fixture: name, digest of psi/covariance/influence curves/warnings and
of every DriftRecord (arrays by bytes, scalars by repr), plus target_drift check devices.
"""

import dataclasses
import hashlib
import sys
import warnings

import numpy as np

sys.path.insert(0, ".")
from tests.unit.test_survival_drtmle import container, fit, sample_frame  # noqa: E402

from cleverly.longitudinal import drift  # noqa: E402


def walk(obj, h):
    if isinstance(obj, np.ndarray):
        h.update(str(obj.dtype).encode() + str(obj.shape).encode())
        h.update(np.ascontiguousarray(obj).tobytes())
    elif dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        h.update(type(obj).__name__.encode())
        for f in dataclasses.fields(obj):
            h.update(f.name.encode())
            walk(getattr(obj, f.name), h)
    elif isinstance(obj, dict):
        for k in obj:
            h.update(repr(k).encode())
            walk(obj[k], h)
    elif isinstance(obj, (list, tuple)):
        h.update(b"[")
        for x in obj:
            walk(x, h)
        h.update(b"]")
    elif isinstance(obj, (float, np.floating)):
        h.update(np.float64(obj).tobytes())
    else:
        h.update(repr(obj).encode())


def digest(result):
    h = hashlib.sha256()
    walk(dict(result.estimates), h)
    walk(np.asarray(result.covariance()), h)
    ic = result.influence_curves
    walk(ic if isinstance(ic, np.ndarray) else dict(ic) if hasattr(ic, "keys") else ic, h)
    walk([str(w) for w in result.fit_warnings], h)
    d = result.drift
    walk(dict(d) if hasattr(d, "keys") else d, h)
    return h.hexdigest()[:16]


cases = {
    "plain_T5": (dict(n=800, seed=11, n_times=5), dict(horizons=[1.0, 3.0, 5.0])),
    "T8": (dict(n=600, seed=31, n_times=8), dict(horizons=[8.0])),
    "sparse": (dict(n=500, seed=12, sparse=True), dict(horizons=[4.0])),
    "small_n": (dict(n=60, seed=13, n_times=4), dict(horizons=[4.0])),  # degenerate fits
    "folds3": (dict(n=700, seed=14, n_times=6), dict(horizons=[2.0, 6.0], n_folds=3)),
}
for name, (fkw, ekw) in cases.items():
    frame = sample_frame(fkw.pop("n"), fkw.pop("seed"), **fkw)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            result = fit(container(frame), **ekw)
            line = digest(result)
            recs = [r for v in dict(result.drift).values() for r in v.reductions]
            line += f" records={len(recs)} degenerate={sum(r.degenerate for r in recs)}"
        except Exception as error:  # noqa: BLE001
            line = f"error {type(error).__name__}: {error}"[:120]
    print(name, line, flush=True)

# target_drift with drift=False and the regress device, on a synthetic view.
rng = np.random.default_rng(5)
n, tau = 3000, 5
k = tau + 1
view = drift.PaperView(
    arm=rng.binomial(1, 0.5, n).astype(float),
    g_a=rng.uniform(0.3, 0.7, n),
    g_r=rng.uniform(0.0, 0.1, (n, k)),
    h=rng.uniform(0.05, 0.2, (n, k)),
    at_risk=np.ones((n, k), dtype=bool),
    events=rng.binomial(1, 0.1, (n, k)).astype(float),
    eligible=np.ones((n, k), dtype=bool),
    censored=rng.binomial(1, 0.05, (n, k)).astype(float),
    held_treatment=False,
    held_censoring=np.zeros(k, dtype=bool),
    held_hazard=np.zeros(k, dtype=bool),
)
import inspect  # noqa: E402

params = inspect.signature(drift.target_drift).parameters
print("target_drift params", list(params))


def lin(x, y, rows):
    return 0.4 * x + 0.02


for tag, kw in {
    "td_plain": {},
    "td_nodrift": {"drift": False},
    "td_regress": {"regress": lin},
    "td_heldA": {"_held": True},
}.items():
    v = view
    if kw.pop("_held", False):
        hc = np.zeros(k, dtype=bool)
        hc[[0, 2]] = True
        v = drift.PaperView(**{**view.__dict__, "held_censoring": hc})
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        out = drift.target_drift(
            v, tau, label="x", g_bounds=(0.01, 1.0), alpha=0.9995, max_iter=50, n_folds=2,
            warn=False, **kw,
        )
    h = hashlib.sha256()
    walk(out, h)
    print(tag, h.hexdigest()[:16], flush=True)
