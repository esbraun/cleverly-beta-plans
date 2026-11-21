"""One X106 part G4 case in a fresh process. Usage: child.py ARM_ROOT CASE N [--trace].

Writes JSON lines: identity (imported path, HEAD, sentinels), stage markers with the child's RSS,
and a digest of the result. Run with PYTHONPATH=ARM_ROOT/src and thread variables at 1.
Cases (fixtures of fixtures.py, the assessment probe's):
  tip      tipping_gamma(result) on the missing-outcome fit
  tilt     missingness_tilt(result), default grid
  tiprep   tipping_gamma on the missing-outcome fit with repeats=3
  marg     marginal_sensitivity_bounds on the continuous fit refitted with n_jobs=4, pool warmed first
  marg1    the same at n_jobs=1
"""
import hashlib, json, os, subprocess, sys, time, tracemalloc, types

arm_root, case, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
trace = "--trace" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))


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
        elif isinstance(const, frozenset):
            # A set literal's order follows string hashing, which PYTHONHASHSEED randomizes.
            h.update(repr(sorted(map(repr, const))).encode())
        else:
            h.update(repr(const).encode())
    return h.hexdigest()


emit(event="stage_start", stage="import", rss=rss(), t=time.perf_counter())
import numpy as np  # noqa: E402
import cleverly  # noqa: E402
from cleverly import sensitivity as sens  # noqa: E402
from cleverly.sensitivity import _tilt_targeting, marginal  # noqa: E402
emit(event="stage_end", stage="import", rss=rss(), t=time.perf_counter())
sys.path.insert(0, HERE)
import fixtures  # noqa: E402

head = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
imported = os.path.realpath(cleverly.__file__)
g4a = hashlib.sha256((code_hash(_tilt_targeting.solve_tilt.__code__) + code_hash(_tilt_targeting.targeted_tilt_estimates.__code__)).encode()).hexdigest()
emit(event="identity", imported=imported, head=head, arm_root=os.path.realpath(arm_root),
     sentinels={"G4a": g4a, "G4b": code_hash(marginal._draw_sides.__code__)}, numpy=np.__version__)
if not imported.startswith(os.path.realpath(arm_root) + os.sep):
    emit(event="refused", reason="imported path outside the arm worktree")
    sys.exit(3)


def stage(name, call):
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
    emit(event="stage_end", stage=name, seconds=wall, rss=rss(), tracemalloc_peak=peak, t=time.perf_counter())
    return out


def frame_digest(frame):
    frame = frame.to_pandas() if hasattr(frame, "to_pandas") else frame
    h = hashlib.sha256()
    for column in frame.columns:
        values = np.asarray(frame[column])
        h.update(str(column).encode())
        h.update(values.tobytes() if values.dtype != object else repr(list(values)).encode())
    return h.hexdigest()


def missing_fit(repeats=1):
    from sklearn.linear_model import LogisticRegression
    from cleverly.estimators import TMLE
    f, opts, _ = fixtures.frame("missingness", n)
    est = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200),
               missingness_learner=LogisticRegression(max_iter=200), cross_fit=True, n_folds=5,
               simultaneous=False, random_state=4715, repeats=repeats)
    return est.fit(f, outcome="Y", treatment="A", covariates=["W0", "W1"], **opts).single()


def continuous_fit(n_jobs):
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from cleverly.estimators import TMLE
    f, _, _ = fixtures.frame("continuous_marginal", n)
    est = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=200),
               cross_fit=False, n_folds=5, simultaneous=False, random_state=4715, n_jobs=n_jobs)
    return est.fit(f, outcome="Y", treatment="A", covariates=["W0", "W1"]).single()


if case in ("tip", "tiprep"):
    result = stage("fixture", lambda: missing_fit(3 if case == "tiprep" else 1))
    value = stage("tipping_gamma", lambda: sens.tipping_gamma(result))
    emit(event="result", digest=hashlib.sha256(repr(None if value is None else float(value).hex()).encode()).hexdigest(), value=value)
elif case == "tilt":
    result = stage("fixture", lambda: missing_fit())
    tilt = stage("missingness_tilt", lambda: sens.missingness_tilt(result))
    emit(event="result", digest=frame_digest(tilt.to_frame()))
elif case in ("marg", "marg1"):
    jobs = 4 if case == "marg" else 1
    result = stage("fixture", lambda: continuous_fit(jobs))
    if jobs > 1:
        from cleverly.utils.parallel import map_parallel
        map_parallel(abs, list(range(-8, 0)), n_jobs=jobs)  # warm the reusable loky pool
        import psutil
        workers = [c.memory_info().rss for c in psutil.Process().children(recursive=True)]
        emit(event="pool", workers=len(workers), worker_rss=workers)
    bounds = stage("marginal", lambda: sens.marginal_sensitivity_bounds(result))
    emit(event="result", digest=frame_digest(bounds.to_frame()))
else:
    raise SystemExit(f"unknown case {case}")
