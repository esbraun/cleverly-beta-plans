"""One X106 J3 case in a fresh process. Usage: child.py ARM_ROOT CASE N EXTRA [--trace].

CASE sdr: SurvivalDRTMLE on make_point_survival(n, n_times=EXTRA), the probe's learners, stage
"fit"; --trace adds the traced peak of the last horizon's target_drift above its entry.
CASE weights: plotting.weights on the pickled fit EXTRA (n is the fit's size, a label only), three
of its regimens, after one warm-up call; stage "construct"; --trace adds the call's traced peak.
CASE learned: LTMLE(LearnedRegimen()) on make_longitudinal(n) with n_folds=EXTRA, stage "fit".
Writes JSON lines: identity (imported path, HEAD, sentinels), stage markers with RSS, a digest.
"""
import hashlib, io, json, os, subprocess, sys, time, tracemalloc, types, warnings

arm_root, case, n, extra = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
trace = "--trace" in sys.argv
repeats = int(sys.argv[sys.argv.index("--repeats") + 1]) if "--repeats" in sys.argv else 1


def emit(**record):
    print(json.dumps(record), flush=True)


def maxrss():
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024


def rss():
    import psutil
    return psutil.Process().memory_info().rss


def code_hash(code):
    h = hashlib.sha256(code.co_code)
    for const in code.co_consts:
        h.update(code_hash(const).encode() if isinstance(const, types.CodeType) else repr(const).encode())
    return h.hexdigest()


emit(event="stage_start", stage="import", rss=rss(), t=time.perf_counter())
import numpy as np  # noqa: E402
import cleverly  # noqa: E402
from cleverly.longitudinal import _kernel, drift, learned, weights as _lw  # noqa: E402
from cleverly.plotting import _weights  # noqa: E402
emit(event="stage_end", stage="import", rss=rss(), t=time.perf_counter())
head = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
imported = os.path.realpath(cleverly.__file__)
sentinels = {
    "J3a": code_hash(drift.fit_coefficients.__code__) + code_hash(_kernel._bin.__code__),
    "J3b": hashlib.sha256(open(_weights.__file__, "rb").read() + open(sys.modules["cleverly.longitudinal.weights"].__file__, "rb").read()).hexdigest(),
    "J3d": code_hash(learned.learned_regimen_record.__code__),
}
emit(event="identity", imported=imported, head=head, arm_root=os.path.realpath(arm_root), sentinels=sentinels, numpy=np.__version__)
if not imported.startswith(os.path.realpath(arm_root) + os.sep):
    emit(event="refused", reason="imported path outside the arm worktree")
    sys.exit(3)
warnings.simplefilter("ignore")
h = hashlib.sha256()


def feed_estimates(result):
    for k, e in result.estimates.items():
        h.update(k.encode()); h.update(np.float64(e.psi).tobytes()); h.update(np.float64(e.variance).tobytes())
        h.update(np.asarray(e.influence_curve, dtype=float).tobytes())


if case == "sdr":
    from sklearn.linear_model import LogisticRegression
    from cleverly.learners import GLM
    from cleverly.datasets import make_point_survival
    from cleverly.longitudinal import LongitudinalData, SurvivalDRTMLE
    T = int(extra); grid = list(range(1, T + 1))
    frame, _ = make_point_survival(n=n, seed=20261114, n_times=T)
    data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A", baseline=["W1", "W2"], grid=grid)
    engine = SurvivalDRTMLE({"always": 1, "never": 0}, outcome_learner=GLM(family="binomial"),
                            treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000),
                            n_folds=3, random_state=20261114, simultaneous=False, horizons=grid, survival_model="hazard")
    peaks = []
    if trace:
        original = drift.target_drift

        def traced(view, tau, **kw):
            before, _ = tracemalloc.get_traced_memory(); tracemalloc.reset_peak()
            out = original(view, tau, **kw)
            peaks.append((int(tau), tracemalloc.get_traced_memory()[1] - before))
            return out

        drift.target_drift = traced
        tracemalloc.start()
    emit(event="stage_start", stage="fit", rss=rss(), t=time.perf_counter())
    t0 = time.perf_counter(); result = engine.fit(data); seconds = time.perf_counter() - t0
    emit(event="stage_end", stage="fit", rss=rss(), t=time.perf_counter(), seconds=seconds, ru_maxrss=maxrss(),
         tracemalloc_peak=max((p for tau, p in peaks if tau == T), default=None))
    feed_estimates(result)
    for k, v in sorted(result.drift.items(), key=lambda kv: str(kv[0])):
        h.update(repr(k).encode()); h.update(np.asarray(v.epsilon).tobytes()); h.update(repr(v.reductions).encode())
        h.update(repr((v.n_iter, v.converged, v.scores)).encode())
elif case == "weights":
    import pickle
    import matplotlib
    matplotlib.use("Agg"); matplotlib.rcParams["svg.hashsalt"] = "x"
    import matplotlib.pyplot as plt
    from cleverly import plotting
    blob = open(extra, "rb").read()
    emit(event="input", sha256=hashlib.sha256(blob).hexdigest())
    result = pickle.loads(blob); del blob
    plt.rcParams["figure.max_open_warning"] = 0
    emit(event="stage_start", stage="cold", rss=rss(), t=time.perf_counter())
    t0 = time.perf_counter()
    labels = list(dict.fromkeys(f.regimen.label for f in result.repeats[0].fits.values()))
    chosen = [labels[0], labels[len(labels) // 2], labels[-1]] if len(labels) >= 3 else labels
    plt.close(plotting.weights(result, regimens=chosen[:1]))
    emit(event="stage_end", stage="cold", rss=rss(), t=time.perf_counter(), seconds=time.perf_counter() - t0)
    if trace:
        tracemalloc.start()
    emit(event="stage_start", stage="construct", rss=rss(), t=time.perf_counter())
    times = []
    for i in range(repeats):  # the median of warm calls (F R1); one call by default
        if i:
            plt.close(fig)
        t0 = time.perf_counter(); fig = plotting.weights(result, regimens=chosen); times.append(time.perf_counter() - t0)
    seconds = float(np.median(times))
    peak = tracemalloc.get_traced_memory()[1] if trace else None
    emit(event="stage_end", stage="construct", rss=rss(), t=time.perf_counter(), seconds=seconds, ru_maxrss=maxrss(), tracemalloc_peak=peak)
    if trace:
        tracemalloc.stop()
    for fmt in ("png", "svg"):
        buf = io.BytesIO(); fig.savefig(buf, format=fmt, metadata={"Date": None} if fmt == "svg" else {"Software": None}); h.update(buf.getvalue())
    h.update(repr(plotting.notes(fig)).encode())
elif case == "learned":
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from cleverly.learners import GLM
    from cleverly.datasets import make_longitudinal
    from cleverly.longitudinal import LTMLE, LearnedRegimen
    frame, _ = make_longitudinal(n=n, seed=20261114, censoring=False)
    engine = LTMLE(LearnedRegimen(), outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000),
                   n_folds=int(extra), random_state=20261114, simultaneous=False, pseudo_learner=LinearRegression())
    if trace:
        tracemalloc.start()
    emit(event="stage_start", stage="fit", rss=rss(), t=time.perf_counter())
    t0 = time.perf_counter()
    times = []
    for _ in range(repeats):  # the median of repeated fits (F R1); one fit by default
        t0 = time.perf_counter()
        result = engine.fit(frame, outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
        times.append(time.perf_counter() - t0)
    seconds = float(np.median(times))
    emit(event="stage_end", stage="fit", rss=rss(), t=time.perf_counter(), seconds=seconds, ru_maxrss=maxrss(),
         tracemalloc_peak=tracemalloc.get_traced_memory()[1] if trace else None)
    feed_estimates(result)
    rec = result.learned_regimen
    h.update(rec.fold_rules.tobytes()); h.update(str(rec.fold_rules.dtype).encode()); h.update(rec.fold_blips.tobytes())
    h.update(repr((rec.fold_sizes, rec.nodes, rec.seed, rec.label)).encode())
    for f in result.repeats[0].fits.values():
        h.update(np.asarray(f.assignment, dtype=float).tobytes())
else:
    raise SystemExit(f"unknown case {case}")
emit(event="result", digest=h.hexdigest())
