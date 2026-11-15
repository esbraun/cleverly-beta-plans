"""One X106 part K1 case in a fresh process. Usage: child.py ARM_ROOT CASE N [--trace].

CASE is one of: bin:P:ESTIMANDS:SIM (binary point fixture, P covariates, comma-free estimand
list joined by '+', SIM 0/1), arms4:P, cde:P, single:P. Writes JSON lines: identity (imported
path, HEAD, sentinels), stage markers with the child's RSS, and a result digest.
Run with PYTHONPATH=ARM_ROOT/src.
"""
import hashlib, json, os, subprocess, sys, time, tracemalloc, types

arm_root, case, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
trace = "--trace" in sys.argv


def emit(**record):
    print(json.dumps(record), flush=True)


def rss():
    import psutil
    return psutil.Process().memory_info().rss


def code_hash(code):
    h = hashlib.sha256(code.co_code)
    for const in code.co_consts:
        h.update(code_hash(const).encode() if isinstance(const, types.CodeType) else repr(const).encode())
    return h.hexdigest()


emit(event="stage_start", stage="import", rss=rss(), t=time.perf_counter())
import numpy as np, pandas as pd  # noqa: E402
from scipy.special import expit  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
import cleverly  # noqa: E402
from cleverly.learners import GLM  # noqa: E402
from cleverly.estimators import TMLE  # noqa: E402
import importlib  # noqa: E402
from cleverly.estimators import _nuisance  # noqa: E402
tmle_mod = importlib.import_module("cleverly.estimators.tmle")
from cleverly.inference import multiplier  # noqa: E402
emit(event="stage_end", stage="import", rss=rss(), t=time.perf_counter())

head = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
imported = os.path.realpath(cleverly.__file__)
emit(event="identity", imported=imported, head=head, arm_root=os.path.realpath(arm_root),
     sentinels={"K1a": code_hash(_nuisance.cross_fit_companion.__code__),
                "K1c": code_hash(multiplier._fill_multipliers.__code__)},
     numpy=np.__version__)
if not imported.startswith(os.path.realpath(arm_root) + os.sep):
    emit(event="refused", reason="imported path outside the arm worktree")
    sys.exit(3)

# The bands stage: the patched name tmle.py imported, one wrapper call per fit.
_bands = tmle_mod.simultaneous_bands
_band_seconds = []


def timed_bands(*args, **kwargs):
    start = time.perf_counter()
    try:
        return _bands(*args, **kwargs)
    finally:
        _band_seconds.append(time.perf_counter() - start)


tmle_mod.simultaneous_bands = timed_bands


def stage(name, call):
    emit(event="stage_start", stage=name, rss=rss(), t=time.perf_counter())
    if trace:
        tracemalloc.start()
    start = time.perf_counter()
    out = call()
    seconds = time.perf_counter() - start
    peak = None
    if trace:
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    emit(event="stage_end", stage=name, seconds=seconds, rss=rss(), tracemalloc_peak=peak, t=time.perf_counter())
    return out


def digest(fit):
    h = hashlib.sha256()
    results = fit.results.values() if hasattr(fit, "results") else [fit]
    for single in results:
        for name, est in single.estimates.items():
            h.update(name.encode())
            h.update(np.asarray([est.psi, est.variance], dtype=float).tobytes())
            h.update(np.ascontiguousarray(est.influence_curve, dtype=float).tobytes())
            h.update(repr(est.inference).encode())
        h.update(repr(getattr(single, "simultaneous", None)).encode())
    return h.hexdigest()


def frame_for(kind, p):
    rng = np.random.default_rng(20261114)
    w = rng.normal(size=(n, p))
    cols = [f"W{k + 1}" for k in range(p)]
    f = pd.DataFrame(w, columns=cols)
    if kind == "arms4":
        logits = np.column_stack([np.zeros(n), 0.2 * w[:, 0], -0.2 * w[:, 1], 0.1 * w[:, 0] + 0.1 * w[:, 1]])
        prob = np.exp(logits) / np.exp(logits).sum(axis=1, keepdims=True)
        a = (prob.cumsum(axis=1) > rng.uniform(size=(n, 1))).argmax(axis=1)
        effect = np.array([0.0, 0.3, 0.5, 0.7])[a]
        y = rng.binomial(1, expit(-0.4 + effect + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
    else:
        a = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
        if kind == "cde":
            z = rng.binomial(1, expit(-0.2 + 0.6 * a + 0.3 * w[:, 0]))
            f["Z"] = z
            y = rng.binomial(1, expit(-0.4 + 0.5 * a + 0.4 * z + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
        else:
            y = rng.binomial(1, expit(-0.4 + 0.5 * a + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
    f["A"] = a
    f["Y"] = y
    return f, cols


parts = case.split(":")
kind, p = parts[0], int(parts[1])
settings = dict(outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000),
                n_folds=3, random_state=20261114)
extra = {}
if kind == "bin":
    settings.update(estimands=tuple(parts[2].split("+")), simultaneous=parts[3] == "1")
elif kind == "arms4":
    settings.update(simultaneous=False)
elif kind == "cde":
    settings.update(estimands=("ate",), intermediate_learner=LogisticRegression(max_iter=1000))
    extra = {"intermediate": "Z"}
elif kind == "single":
    settings.update(estimands=("ate",), cross_fit=False)
    settings.pop("n_folds")
frame, cols = stage("fixture", lambda: frame_for(kind, p))
width = (3 if kind == "arms4" else 1) + p + (1 if kind == "cde" else 0)
keys = {"arms4": 4, "cde": 4}.get(kind, 2)
# A RowDesign keeps the treatment block, so the saving is the covariate and level columns.
saved_width = p + (1 if kind == "cde" else 0)
emit(event="predicted", counterfactual_design_bytes=keys * n * width * 8, removable_bytes=keys * n * saved_width * 8, keys=keys, width=width)
estimator = TMLE(**settings)
fit = stage("fit", lambda: estimator.fit(frame, outcome="Y", treatment="A", covariates=cols, **extra))
emit(event="stage_start", stage="bands", rss=rss(), t=time.perf_counter())
emit(event="stage_end", stage="bands", seconds=sum(_band_seconds) if _band_seconds else None, rss=rss(), tracemalloc_peak=None, t=time.perf_counter())
emit(event="result", digest=digest(fit), band_calls=len(_band_seconds))
