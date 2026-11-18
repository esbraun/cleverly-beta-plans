"""One X106 K4/K7/K8 case in a fresh process. Usage: child.py ARM_ROOT CASE N [--trace].

Writes JSON lines: identity (imported path, HEAD, sentinels), stage markers with the child's
RSS, and a digest of the case's outputs. Run with PYTHONPATH=ARM_ROOT/src.
"""
import hashlib, inspect, json, os, subprocess, sys, time, tracemalloc, types, warnings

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
import importlib  # noqa: E402
import numpy as np, pandas as pd  # noqa: E402
import cleverly  # noqa: E402
from cleverly.survival import cox  # noqa: E402
tmle_mod = importlib.import_module("cleverly.estimators.tmle")
vi_mod = importlib.import_module("cleverly.variable_importance")
emit(event="stage_end", stage="import", rss=rss(), t=time.perf_counter())
head = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
imported = os.path.realpath(cleverly.__file__)
emit(event="identity", imported=imported, head=head, arm_root=os.path.realpath(arm_root),
     sentinels={"K8": code_hash(cox._loglik_parts.__code__), "K8a": code_hash(cox.CoxHazard.fit.__code__),
                "K4": code_hash(tmle_mod.TMLE._check_training_support.__code__),
                "K7": "keep_fits" in inspect.signature(vi_mod.variable_importance).parameters},
     numpy=np.__version__)
if not imported.startswith(os.path.realpath(arm_root) + os.sep):
    emit(event="refused", reason="imported path outside the arm worktree")
    sys.exit(3)


def stage(name, call):
    emit(event="stage_start", stage=name, rss=rss(), t=time.perf_counter())
    if trace:
        tracemalloc.start()
    start = time.perf_counter()
    out = call()
    seconds = time.perf_counter() - start
    peak = current = None
    if trace:
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    emit(event="stage_end", stage=name, seconds=seconds, rss=rss(), tracemalloc_peak=peak, t=time.perf_counter())
    return out


def hash_arrays(*values):
    h = hashlib.sha256()
    for v in values:
        h.update(np.ascontiguousarray(v).tobytes() if isinstance(v, np.ndarray) else repr(v).encode())
    return h.hexdigest()


# ---------------------------------------------------------------- K8
def k8(n, p, terms):
    rng = np.random.default_rng(20261114)
    X = np.column_stack([rng.binomial(1, 0.5, n), rng.normal(size=(n, p - 1))])
    T = rng.exponential(1 / (0.1 * np.exp(0.3 * X[:, 1] - 0.4 * X[:, 0])))
    C = rng.exponential(1 / 0.05, n)
    t, e = np.minimum(T, C), (T <= C).astype(float)
    model = cox.CoxHazard(terms)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        stage("fit", lambda: model.fit(X, t, e))
    emit(event="result", digest=hash_arrays(model.coef_, model.baseline_times_, model.baseline_jumps_, model.converged_, model.intercept_shift_))


# ---------------------------------------------------------------- K4
def probe_frame(n, arms=2, clusters=None):
    from scipy.special import expit
    rng = np.random.default_rng(20261114)
    w = rng.normal(size=(n, 4))
    a = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
    if arms == 3:
        a = np.where(rng.random(n) < 0.3, 2, a)
    y = rng.binomial(1, expit(-0.4 + 0.5 * (a > 0) + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
    frame = pd.DataFrame(w, columns=["W1", "W2", "W3", "W4"])
    frame["A"], frame["Y"] = a, y
    if clusters:
        frame["cid"] = np.repeat(np.arange(clusters), n // clusters)
    return frame


def k4_engine(kind):
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from cleverly.learners import GLM
    from cleverly.estimators import TMLE, CTMLE, AdaptiveIPTW
    cheap = dict(outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000), n_folds=3, random_state=20261114)
    if kind in ("iptw", "iptw3"):
        cheap["outcome_learner"] = LinearRegression()
        return AdaptiveIPTW(estimands=("ate",) if kind == "iptw" else ("ate_1_0",), **cheap) if kind == "iptw" else AdaptiveIPTW(**cheap)
    if kind == "ctmle":
        return CTMLE(estimands=("ate",), strategy="greedy", **cheap)
    return TMLE(estimands=("ate",), **cheap)


def digest_result(result):
    h = hashlib.sha256()
    for name, est in result.estimates.items():
        h.update(name.encode() + np.float64(est.psi).tobytes() + np.float64(est.variance).tobytes())
        h.update(np.ascontiguousarray(est.influence_curve, dtype=float).tobytes())
    return h.hexdigest()


def k4_fit(n, kind):
    frame = stage("fixture", lambda: probe_frame(n, arms=3 if kind == "iptw3" else 2))
    engine = k4_engine(kind)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = stage("fit", lambda: engine.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "W4"]))
    res = res.single() if hasattr(res, "single") else res
    emit(event="result", digest=digest_result(res))


def k4_kernel(n, clusters):
    frame = stage("fixture", lambda: probe_frame(n, clusters=clusters))
    engine = k4_engine("iptw")
    captured = {}
    original = tmle_mod.TMLE._check_training_support

    def record(self, data, folds, *, subject, where="repeat {repeat}, fold {fold}", remedy=tmle_mod._IN_SAMPLE_ARM_INDEXED_REMEDY, arm_remedy=None, constant_outcome=False):
        captured.setdefault("args", (self, data, folds, dict(subject=subject, where=where, remedy=remedy, arm_remedy=arm_remedy, constant_outcome=constant_outcome)))
        return original(self, data, folds, subject=subject, where=where, remedy=remedy, arm_remedy=arm_remedy, constant_outcome=constant_outcome)

    tmle_mod.TMLE._check_training_support = record
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        stage("capture_fit", lambda: engine.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "W4"], **({"id": "cid"} if clusters else {})))
    tmle_mod.TMLE._check_training_support = original
    self_, data, folds, kw = captured["args"]
    stage("kernel", lambda: original(self_, data, folds, **kw))
    emit(event="result", digest=kw["subject"])


# ---------------------------------------------------------------- K7
def k7(n, p, C, mode, adjust=True):
    from scipy.special import expit
    from sklearn.linear_model import LogisticRegression
    from cleverly.learners import GLM
    from cleverly.estimators import TMLE
    import gc
    rng = np.random.default_rng(20261114)
    w = rng.normal(size=(n, p))
    frame = pd.DataFrame(w, columns=[f"W{i}" for i in range(p)])
    cands = [f"A{j}" for j in range(C)]
    for j in range(C):
        frame[cands[j]] = rng.binomial(1, expit(0.2 * w[:, j % p]))
    frame["Y"] = rng.binomial(1, expit(-0.4 + 0.3 * frame[cands].mean(axis=1) + 0.3 * w[:, 0]))
    cheap = dict(outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000), n_folds=3, random_state=20261114)
    extra = {} if mode == "default" else {"keep_fits": False}
    gc.collect()
    if trace:
        tracemalloc.start()
        before = tracemalloc.get_traced_memory()[0]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        emit(event="stage_start", stage="call", rss=rss(), t=time.perf_counter())
        start = time.perf_counter()
        res = vi_mod.variable_importance(frame, outcome="Y", candidates=cands, covariates=list(frame.columns[:p]), estimator=TMLE(**cheap), adjust_for_other_candidates=adjust, **extra)
        seconds = time.perf_counter() - start
    retained = peak = None
    if trace:
        peak = tracemalloc.get_traced_memory()[1] - before
        gc.collect()
        retained = tracemalloc.get_traced_memory()[0] - before
        tracemalloc.stop()
    emit(event="stage_end", stage="call", seconds=seconds, rss=rss(), tracemalloc_peak=peak, retained=retained, t=time.perf_counter())
    tf = res.to_frame()
    h = hashlib.sha256()
    for col in tf.columns:
        v = np.asarray(tf[col])
        h.update(col.encode() + (v.tobytes() if v.dtype.kind in "fiub" else repr(v.tolist()).encode()))
    for e in res:
        h.update(np.ascontiguousarray(e.estimate.influence_curve).tobytes())
    h.update(str(res.summary()).encode() + str(res.summary(detail="full")).encode() + repr(res).encode())
    emit(event="result", digest=h.hexdigest())


kind, *rest = case.split(":")
if kind == "k8":
    k8(n, int(rest[0]), rest[1])
elif kind == "k4fit":
    k4_fit(n, rest[0])
elif kind == "k4kernel":
    k4_kernel(n, int(rest[0]) if rest else None)
elif kind == "k7":
    k7(n, int(rest[0]), int(rest[1]), rest[2], adjust=(rest[3] != "noadjust") if len(rest) > 3 else True)
else:
    raise SystemExit(f"unknown case {case}")
emit(event="done")
