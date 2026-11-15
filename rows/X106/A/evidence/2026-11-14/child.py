"""One X106 part A case in a fresh process. Usage: child.py ARM_ROOT CASE N [--trace].

Writes JSON lines to stdout: identity (imported path, HEAD, sentinels), stage markers with the
child's own RSS, and a digest of every result the case returns. Run with PYTHONPATH=ARM_ROOT/src.
"""
import hashlib, json, os, subprocess, sys, time, tracemalloc, types

arm_root, case, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
trace = "--trace" in sys.argv
os.environ.setdefault("OMP_NUM_THREADS", "1")


def emit(**record):
    print(json.dumps(record), flush=True)


def rss():
    import psutil
    return psutil.Process().memory_info().rss


def code_hash(code):
    h = hashlib.sha256(code.co_code)
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            h.update(code_hash(const).encode())
        else:
            h.update(repr(const).encode())
    return h.hexdigest()


emit(event="stage_start", stage="import", rss=rss(), t=time.perf_counter())
import numpy as np, pandas as pd  # noqa: E402
import cleverly  # noqa: E402
import importlib  # noqa: E402

tmle_mod = importlib.import_module("cleverly.estimators.tmle")
from cleverly.survival import cox  # noqa: E402
from cleverly.validation import nuisance  # noqa: E402
from cleverly.data import validate  # noqa: E402
emit(event="stage_end", stage="import", rss=rss(), t=time.perf_counter())

head = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
imported = os.path.realpath(cleverly.__file__)
emit(event="identity", imported=imported, head=head, arm_root=os.path.realpath(arm_root),
     sentinels={"A1": code_hash(tmle_mod._coefficients_on_constant_cells.__code__),
                "A2": code_hash(cox._risk_sets.__code__),
                "A3a": code_hash(nuisance._weighted_auc.__code__),
                "A4": code_hash(validate.check_covariates.__code__)},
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
    peak = None
    if trace:
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    emit(event="stage_end", stage=name, seconds=seconds, rss=rss(), tracemalloc_peak=peak, t=time.perf_counter())
    return out


def digest_estimates(result):
    h = hashlib.sha256()
    statuses = {}
    for name, est in result.estimates.items():
        h.update(name.encode())
        for field in ("psi", "variance"):
            h.update(np.asarray(getattr(est, field), dtype=float).tobytes())
        h.update(np.ascontiguousarray(est.influence_curve, dtype=float).tobytes())
        h.update(repr(est.inference).encode())
        h.update(repr(est.support).encode())
        statuses[name] = repr(est.inference)
    return h.hexdigest(), statuses


def conditional_frame(n, saturated=False, constant_cell=False):
    rng = np.random.default_rng(721)
    w = rng.uniform(-1, 1, (n, 2))
    a = rng.binomial(1, 0.5, n)
    if saturated:
        w1 = rng.integers(0, 3, n).astype(float)
        y = rng.binomial(1, 0.25 + 0.05 * w[:, 1] + a * (0.15 + 0.05 * w1))
        if constant_cell:
            y = np.where((w1 == 2) & (a == 1), 1, y)
        return pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w[:, 1]})
    y = rng.binomial(1, 0.25 + 0.05 * w[:, 1] + a * (0.15 + 0.05 * w[:, 0]))
    return pd.DataFrame({"Y": y, "A": a, "W1": w[:, 0], "W2": w[:, 1]})


def a1(n, saturated=False, constant_cell=False):
    from sklearn.linear_model import LogisticRegression
    from cleverly import CausalStudy, ConditionalContrast, PointTreatment
    from cleverly.bases import Indicators, Linear, Modifiers
    frame = stage("fixture", lambda: conditional_frame(n, saturated, constant_cell))
    if saturated:
        levels = (0.0, 1.0, 2.0)
        assert frame["W1"].nunique() <= 3  # P <= q = 3, so the cell loop runs
        question = ConditionalContrast(Modifiers(["W1"], levels={"W1": levels}), model=Indicators("W1", levels=levels))
    else:
        question = ConditionalContrast(Modifiers(["W1"], domains={"W1": (-1, 1)}), model=Linear(["W1"]))
    effect = stage("construct_identify", lambda: CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(question))
    fit = stage("estimate", lambda: effect.estimate(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=721, simultaneous=False))
    stage("effect_curve_conversion", lambda: fit.effect_curve())
    result = fit.single() if hasattr(fit, "single") else fit
    d, statuses = digest_estimates(result)
    emit(event="result", digest=d, constant_cell_status=sorted(k for k, v in statuses.items() if "constant_arm_cell_plugin" in v))


def cox_data(n, variant):
    rng = np.random.default_rng(20261114)
    w = rng.normal(size=(n, 4))
    t = rng.exponential(1.0 / (0.1 * np.exp(0.3 * w[:, 0] - 0.2 * w[:, 1])))
    c = rng.exponential(1.0 / 0.05, n)
    time_, event = np.minimum(t, c), (t <= c).astype(float)
    if variant == "tied":
        time_ = np.round(time_, 2)
    if variant == "nan":
        time_[np.flatnonzero(event)[:2]] = np.nan
    return w, time_, event


def a2(n, variant):
    import warnings
    w, time_, event = stage("fixture", lambda: cox_data(n, variant))
    model = cox.CoxHazard()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        stage("fit", lambda: model.fit(w, time_, event))
    sets = cox._risk_sets(time_, event)
    h = hashlib.sha256(sets.times.tobytes() + sets.deaths.tobytes() + str(sets.deaths.dtype).encode())
    for name, value in sorted(vars(model).items()):
        if isinstance(value, np.ndarray):
            h.update(name.encode() + value.tobytes())
        elif isinstance(value, (int, float, bool, str)) or value is None:
            h.update(f"{name}={value!r}".encode())
    emit(event="result", digest=h.hexdigest())


def auc_inputs(n, kind):
    rng = np.random.default_rng(20261114)
    actual = rng.binomial(1, 0.3, n).astype(float)
    weights = rng.uniform(0.2, 3.0, n)
    weights[rng.random(n) < 0.1] = 0.0
    predicted = {"unique": rng.random(n), "tied": np.round(rng.random(n) * 9) / 9, "alltied": np.full(n, 0.4)}[kind]
    if kind == "unique":
        predicted[[3, 17]] = np.nan
    return predicted, actual, weights


def a3_kernel(n, kind):
    p, y, w = stage("fixture", lambda: auc_inputs(n, kind))
    value = stage("kernel", lambda: nuisance._weighted_auc(p, y, w))
    emit(event="result", digest=float(value).hex())


def a3_public(n):
    from sklearn.linear_model import LogisticRegression
    from cleverly import ATE, CausalStudy, PointTreatment
    from cleverly.learners import GLM
    rng = np.random.default_rng(20261114)
    w = rng.normal(size=(n, 4))
    a = rng.binomial(1, 1 / (1 + np.exp(-(0.3 * w[:, 0] - 0.2 * w[:, 1]))))
    y = rng.binomial(1, 1 / (1 + np.exp(-(-0.4 + 0.5 * a + 0.3 * w[:, 0] - 0.2 * w[:, 2]))))
    frame = pd.DataFrame({"Y": y, "A": a, **{f"W{j+1}": w[:, j] for j in range(4)}})
    cheap = dict(outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000), n_folds=3, random_state=20261114)
    effect = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2", "W3", "W4"])).identify(ATE())
    fit = stage("fit", lambda: effect.estimate("tmle", **cheap))
    result = fit.single() if hasattr(fit, "single") else fit
    assert not result.assessment_cache, "cache must be empty before the stage"
    report = stage("nuisance_models", lambda: result.diagnostics.nuisance_models())
    emit(event="result", digest=hashlib.sha256(repr(report).encode()).hexdigest())


def a4(n, p, variant):
    import warnings
    from cleverly.data import CausalData
    rng = np.random.default_rng(20261114)
    cov = rng.normal(size=(n, p))
    if variant == "dup":
        cov[:, p - 5:] = cov[:, :5]
        cov[:, 0] = np.where(rng.random(n) < 0.5, 0.0, 1.0)
        cov[:, 1] = np.where(cov[:, 0] == 0.0, -0.0, 1.0)
    y = rng.binomial(1, 0.5, n).astype(float)
    a = rng.binomial(1, 0.5, n).astype(float)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        data = stage("from_arrays", lambda: CausalData.from_arrays(outcome=y, treatment=a, covariates=cov))
    emit(event="result", digest=hashlib.sha256(np.ascontiguousarray(data.covariates).tobytes() + repr(list(data.covariate_names)).encode()).hexdigest())


kind, *rest = case.split(":")
if kind == "a1":
    a1(n)
elif kind == "a1sat":
    a1(n, saturated=True)
elif kind == "a1witness":
    a1(n, saturated=True, constant_cell=True)
elif kind == "a2":
    a2(n, rest[0] if rest else "plain")
elif kind == "a3k":
    a3_kernel(n, rest[0])
elif kind == "a3p":
    a3_public(n)
elif kind == "a4med":
    import statistics, warnings
    from cleverly.data import CausalData
    rng = np.random.default_rng(20261114)
    cov = rng.normal(size=(n, int(rest[0])))
    y = rng.binomial(1, 0.5, n).astype(float)
    a = rng.binomial(1, 0.5, n).astype(float)
    times = []
    emit(event="stage_start", stage="from_arrays_median", rss=rss(), t=time.perf_counter())
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for _ in range(5):
            start = time.perf_counter()
            data = CausalData.from_arrays(outcome=y, treatment=a, covariates=cov)
            times.append(time.perf_counter() - start)
            digest = hashlib.sha256(np.ascontiguousarray(data.covariates).tobytes()).hexdigest()
            del data
    emit(event="stage_end", stage="from_arrays_median", seconds=statistics.median(times), calls=times, rss=rss(), t=time.perf_counter())
    emit(event="result", digest=digest)
elif kind == "a4":
    a4(n, int(rest[0]), rest[1] if len(rest) > 1 else "plain")
else:
    raise SystemExit(f"unknown case {case}")
emit(event="done")
