"""One X106 part K6 case in a fresh process. Usage: child.py ARM_ROOT CASE N [--trace].

Writes JSON lines to stdout: identity (imported path, HEAD, sentinel), stage markers with the
child's own RSS, and a digest of every result the case returns. Run with PYTHONPATH=ARM_ROOT/src.
Cases: kern (40 x N Mammen fill, median of 5 after a warm-up), pub (conditional TMLE with its
default 10,000-draw Mammen band), point (point TMLE default band over three counterfactual means), cluster (clustered conditional
band, N/10 + 3 clusters), curveband (EffectCurve.band with Mammen draws).
"""
import hashlib, json, os, statistics, subprocess, sys, time, tracemalloc, types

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
        if isinstance(const, types.CodeType):
            h.update(code_hash(const).encode())
        else:
            h.update(repr(const).encode())
    return h.hexdigest()


emit(event="stage_start", stage="import", rss=rss(), t=time.perf_counter())
import numpy as np, pandas as pd  # noqa: E402
import cleverly  # noqa: E402
from cleverly.inference import multiplier  # noqa: E402
emit(event="stage_end", stage="import", rss=rss(), t=time.perf_counter())

head = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
imported = os.path.realpath(cleverly.__file__)
emit(event="identity", imported=imported, head=head, arm_root=os.path.realpath(arm_root),
     sentinels={"K6a": code_hash(multiplier._fill_multipliers.__code__)}, numpy=np.__version__)
if not imported.startswith(os.path.realpath(arm_root) + os.sep):
    emit(event="refused", reason="imported path outside the arm worktree")
    sys.exit(3)


def stage(name, call, seconds=None):
    emit(event="stage_start", stage=name, rss=rss(), t=time.perf_counter())
    if trace:
        tracemalloc.start()
    start = time.perf_counter()
    out = call()
    wall = time.perf_counter() - start
    peak = None
    if trace:
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    emit(event="stage_end", stage=name, seconds=wall if seconds is None else seconds(out), rss=rss(),
         tracemalloc_peak=peak, t=time.perf_counter())
    return out


def digest_result(result):
    h = hashlib.sha256()
    for name, est in result.estimates.items():
        h.update(name.encode())
        for field in ("psi", "variance"):
            h.update(np.asarray(getattr(est, field), dtype=float).tobytes())
        h.update(np.ascontiguousarray(est.influence_curve, dtype=float).tobytes())
        h.update(repr(est.inference).encode())
        h.update(repr(est.support).encode())
    h.update(repr(result.summary()).encode())
    # The band itself, bitwise (acceptance review M1): critical value, each band's limits and the
    # per-draw critical values, as exact hex.
    band = getattr(result, "simultaneous", None)
    if band is not None:
        h.update(float(band.critical_value).hex().encode())
        for name, limits in sorted(band.bands.items()):
            h.update(name.encode() + b"".join(float(x).hex().encode() for x in limits))
        h.update(b"".join(float(x).hex().encode() for x in band.draw_critical_values))
    emit(event="band", present=band is not None,
         critical=None if band is None else float(band.critical_value).hex())
    return h.hexdigest()


def conditional_frame(n, clusters=None):
    rng = np.random.default_rng(721)
    w = rng.uniform(-1, 1, (n, 2))
    a = rng.binomial(1, 0.5, n)
    y = rng.binomial(1, 0.25 + 0.05 * w[:, 1] + a * (0.15 + 0.05 * w[:, 0]))
    frame = pd.DataFrame({"Y": y, "A": a, "W1": w[:, 0], "W2": w[:, 1]})
    if clusters:
        frame["G"] = rng.integers(0, clusters, n)
    return frame


def conditional_fit(n, clusters=None, **extra):
    from sklearn.linear_model import LogisticRegression
    from cleverly import CausalStudy, ConditionalContrast, PointTreatment
    from cleverly.bases import Linear, Modifiers
    frame = stage("fixture", lambda: conditional_frame(n, clusters))
    design = PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"), **({"cluster": "G"} if clusters else {}))
    question = ConditionalContrast(Modifiers(["W1"], domains={"W1": (-1, 1)}), model=Linear(["W1"]))
    effect = stage("construct_identify", lambda: CausalStudy(frame, design=design).identify(question))
    fit = stage("estimate", lambda: effect.estimate(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=721, **extra))
    return fit


def single(fit):
    return fit.single() if hasattr(fit, "single") else fit


def kern(n):
    buffer = np.empty((40, n))
    rng = np.random.default_rng(61)
    multiplier._fill_multipliers(rng, buffer, "mammen")  # warm-up, also the digest's block
    digest = hashlib.sha256(buffer.tobytes()).hexdigest()

    def five():
        times = []
        for _ in range(5):
            s = time.perf_counter()
            multiplier._fill_multipliers(rng, buffer, "mammen")
            times.append(time.perf_counter() - s)
        return times
    stage("fill", five, seconds=statistics.median)
    emit(event="result", digest=digest + hashlib.sha256(buffer.tobytes()).hexdigest())


def point(n):
    from sklearn.linear_model import LogisticRegression
    from cleverly import CausalStudy, CounterfactualMean, PointTreatment
    from cleverly.learners import GLM
    rng = np.random.default_rng(20261115)
    w = rng.normal(size=(n, 3))
    a = rng.integers(0, 3, n)
    y = rng.binomial(1, 1 / (1 + np.exp(-(-0.4 + 0.3 * a + 0.3 * w[:, 0] - 0.2 * w[:, 2]))))
    frame = pd.DataFrame({"Y": y, "A": a, "W1": w[:, 0], "W2": w[:, 1], "W3": w[:, 2]})
    effect = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2", "W3"])).identify(CounterfactualMean())
    fit = stage("estimate", lambda: effect.estimate("tmle", outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000), n_folds=3, random_state=20261115))
    result = fit.single() if hasattr(fit, "single") else fit
    emit(event="result", digest=digest_result(result), estimands=sorted(result.estimates))


if case == "kern":
    kern(n)
elif case == "pub":
    emit(event="result", digest=digest_result(single(conditional_fit(n))))
elif case == "point":
    point(n)
elif case == "cluster":
    emit(event="result", digest=digest_result(single(conditional_fit(n, clusters=n // 10 + 3))))
elif case == "curveband":
    curve = conditional_fit(n, simultaneous=False).effect_curve().model
    band = stage("band", lambda: curve.band({"W1": np.linspace(-0.9, 0.9, 13)}, n_replicates=2000, kind="mammen", random_state=68))
    h = hashlib.sha256(np.concatenate([band.estimate, band.lower, band.upper, [band.critical_value]]).tobytes())
    emit(event="result", digest=h.hexdigest(), critical=float(band.critical_value).hex())
else:
    raise SystemExit(f"unknown case {case}")
