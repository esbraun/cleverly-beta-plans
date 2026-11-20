"""One X106 J2 case in a fresh process (J2g copy of 2026-11-19-j2e/child.py, plus path_t12). Usage: child.py ARM_ROOT CASE N [--trace].

Writes JSON lines to stdout: identity (imported path, HEAD, sentinels), stage markers with the
child's own RSS, and a digest of the result. Run with PYTHONPATH=ARM_ROOT/src and thread variables
at 1. A warm-up fit (n = 2,000, T = 2) runs before the timed stage, so imports are outside it.

CASE: s8 (LTMLE survival, T = 8, horizons 1..8), e8 (LTMLE end of study, T = 8), d8 (SDR, T = 8),
i8 (IPSI, T = 8), i32 (IPSI end of study, T = 32), the assessment probe cases long_tmle, long_sdr, long_ipsi, hazard, hazard_t8,
mtp, learned, msm, and k_presence (LongitudinalData.from_frame on the i8 panel, median of three
builds after one warm-up build).
"""
import dataclasses, gc, hashlib, json, os, subprocess, sys, time, tracemalloc, types, warnings

arm_root, case, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
trace = "--trace" in sys.argv
#: rev 4: --laps K times K fits after one warm fit at the same n and reports their median.
laps = int(sys.argv[sys.argv.index("--laps") + 1]) if "--laps" in sys.argv else 0
HERE = os.path.dirname(os.path.abspath(__file__))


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
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.special import expit  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402
import cleverly  # noqa: E402
from cleverly.learners import GLM  # noqa: E402
from cleverly.longitudinal import LTMLE, SDR, IPSI, LongitudinalData  # noqa: E402
from cleverly.longitudinal import hazard as hazard_module  # noqa: E402
from cleverly.interventions import Incremental  # noqa: E402
emit(event="stage_end", stage="import", rss=rss(), t=time.perf_counter())

head = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
imported = os.path.realpath(cleverly.__file__)
cache_file = os.path.join(os.path.dirname(imported), "longitudinal", "_fit_cache.py")
sentinels = {
    "J2a": hashlib.sha256(open(cache_file, "rb").read()).hexdigest() if os.path.exists(cache_file) else "absent",
    "J2c": code_hash(hazard_module._target.__code__) + f"/{hazard_module.PATH_STATE_BYTES}/"
    + str("max_memory_bytes" in hazard_module.path_slots.__code__.co_varnames),
    "J2e": code_hash(hazard_module._cell_fits.__code__),
    "J2g": code_hash(hazard_module._held_cells.__code__),
}
emit(event="identity", imported=imported, head=head, arm_root=os.path.realpath(arm_root),
     sentinels=sentinels, numpy=np.__version__)
if not imported.startswith(os.path.realpath(arm_root) + os.sep):
    emit(event="refused", reason="imported path outside the arm worktree")
    sys.exit(3)

sys.path.insert(0, HERE)
from tfix import make  # noqa: E402

SKIP = {"provenance"}
#: J2c adds LTMLE.max_memory_bytes (None by default), absent at baseline; skipped only at None.
NEW_NONE = {"max_memory_bytes"}

#: J2e (rev 5): ``RegimenFit.hazard_clever`` is hashed as its first ``horizon`` columns. The
#: baseline must hold exact zeros from column ``horizon`` on; the candidate must hold exactly
#: ``horizon`` read-only columns. Either failure raises. NORMALISED counts the records.
NORMALISED = [0]
CANDIDATE = [None]


def clever_columns(fit, value):
    t = int(fit.horizon)
    if CANDIDATE[0] is None:
        from cleverly.longitudinal import hazard as _hazard
        CANDIDATE[0] = hasattr(_hazard, "frozen")
    if CANDIDATE[0]:
        if value.shape[1] != t or value.flags.writeable:
            raise AssertionError(f"candidate hazard_clever {value.shape} writeable={value.flags.writeable} at t={t}")
    elif value.shape[1] < t or np.any(value[:, t:] != 0.0):
        raise AssertionError(f"baseline hazard_clever {value.shape} has a nonzero tail from t={t}")
    NORMALISED[0] += 1
    return np.ascontiguousarray(value[:, :t])


def feed(h, v, seen):
    """Hash ``v`` by content with no depth cutoff; provenance (timestamps) is skipped."""
    if isinstance(v, np.ndarray):
        h.update(f"{v.dtype}{v.shape}".encode())
        h.update(np.ascontiguousarray(v).tobytes() if v.dtype != object else repr(v.tolist()).encode())
        return
    if isinstance(v, (int, float, str, bool, bytes, type(None), np.generic)):
        h.update(repr(v).encode()); return
    if id(v) in seen:
        h.update(b"<seen>"); return
    seen.add(id(v))
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        h.update(type(v).__name__.encode())
        for f in dataclasses.fields(v):
            if f.name in SKIP:
                continue
            try:
                value = getattr(v, f.name)
            except Exception as error:  # a field that raises is hashed by its error type
                value = f"<{type(error).__name__}>"
            if f.name == "hazard_clever" and isinstance(value, np.ndarray) and type(v).__name__ == "RegimenFit":
                value = clever_columns(v, value)
            h.update(f.name.encode()); feed(h, value, seen)
    elif isinstance(v, dict):
        for k in sorted(v, key=repr):
            h.update(repr(k).encode()); feed(h, v[k], seen)
    elif isinstance(v, (list, tuple, frozenset, set)):
        items = sorted(v, key=repr) if isinstance(v, (set, frozenset)) else v
        h.update(f"{type(v).__name__}{len(v)}".encode())
        for x in items:
            feed(h, x, seen)
    elif isinstance(v, pd.DataFrame):
        h.update(pd.util.hash_pandas_object(v, index=True).values.tobytes()); h.update(repr(list(v.columns)).encode())
    elif isinstance(v, (pd.Series, pd.Index)):
        h.update(pd.util.hash_pandas_object(v).values.tobytes()); h.update(repr(getattr(v, "name", None)).encode())
    elif not callable(v) and type(v).__module__.split(".")[0] in ("cleverly", "sklearn"):
        # cleverly objects and fitted scikit-learn models: every attribute, from __dict__ and
        # from __slots__ along the MRO.
        h.update(type(v).__name__.encode())
        state = dict(vars(v)) if hasattr(v, "__dict__") else {}
        for klass in type(v).__mro__:
            for name in getattr(klass, "__slots__", ()):
                if name not in ("__dict__", "__weakref__") and hasattr(v, name):
                    state[name] = getattr(v, name)
        feed(h, {k: x for k, x in state.items() if k not in SKIP and not (k in NEW_NONE and x is None)}, seen)
    else:
        h.update(type(v).__name__.encode())


def sha(v):
    """The digest; a structure deeper than the recursion limit raises rather than truncating."""
    sys.setrecursionlimit(20_000)
    h = hashlib.sha256(); feed(h, v, set()); return h.hexdigest()


CHEAP = dict(outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000),
             n_folds=3, random_state=20261114, simultaneous=False, pseudo_learner=LinearRegression())


def panel(nn, T, survival):
    frame, tv = make(nn, T, survival=survival)
    out = [f"Y{t}" for t in range(1, T + 1)] if survival else "Y"
    return frame, dict(outcome=out, treatment=[f"A{t}" for t in range(1, T + 1)], baseline=["W1", "W2"], time_varying=tv)


def build(case, nn):
    """(callable doing the fit, label)."""
    if case in ("s8", "e8", "d8", "i8", "i32"):
        survival = case == "s8"
        frame, cols = panel(nn, 32 if case == "i32" else 8, survival)
        cls = {"s8": LTMLE, "e8": LTMLE, "d8": SDR, "i8": IPSI, "i32": IPSI}[case]
        regimens = {"double": Incremental(2.0), "half": Incremental(0.5)} if case.startswith("i") else {"always": 1, "never": 0}
        engine = cls(regimens, **CHEAP)
        return lambda: engine.fit(frame, **cols)
    if case == "path_t12":
        # J2g: a deterministic multi-node hazard path fit at 12 nodes (bitcells.py coin_panel).
        sys.path.insert(0, HERE)
        rng = np.random.default_rng(0)
        data = {"W": rng.normal(size=nn)}
        alive = np.ones(nn, dtype=bool); arm = rng.integers(0, 2, nn)
        for k in range(1, 13):
            arm = np.where(rng.random(nn) < 0.1, 1 - arm, arm)
            data[f"A{k}"] = np.where(alive, arm, np.nan); data[f"C{k}"] = np.where(alive, 1.0, np.nan)
            event = rng.random(nn) < 0.02
            data[f"Y{k}"] = np.where(alive, event, np.nan); alive &= ~event
        import pandas as pd
        from sklearn.linear_model import LogisticRegression
        nodes = range(1, 13)
        cols = dict(treatment=[f"A{k}" for k in nodes], outcome=[f"Y{k}" for k in nodes],
                    censoring=[f"C{k}" for k in nodes], baseline=["W"])
        frame = pd.DataFrame(data)
        logit = lambda: LogisticRegression(max_iter=1000)  # noqa: E731
        engine = LTMLE({"always": 1, "never": 0}, outcome_learner=logit(), treatment_learner=logit(),
                       censoring_learner=logit(), survival_model="hazard", horizons=list(nodes), n_folds=3,
                       random_state=20261114, simultaneous=False)
        return lambda: engine.fit(frame, **cols)
    if case == "path_tfix_t12":
        # J2g rev 9a (M1b): the J2d grid's hz_path fixture at 12 nodes, the fixture of design-review
        # finding 2: tfix9.make survival panel, no covariate after baseline, two static regimens.
        sys.path.insert(0, HERE)
        from tfix9 import make as make9
        import pandas as pd  # noqa: F401
        from sklearn.linear_model import LogisticRegression
        frame, _ = make9(nn, 12, survival=True)
        nodes = range(1, 13)
        cols = dict(outcome=[f"Y{t}" for t in nodes], treatment=[f"A{t}" for t in nodes],
                    baseline=["W1", "W2"], time_varying=[[] for _ in nodes])
        logit = lambda: LogisticRegression(max_iter=1000)  # noqa: E731
        engine = LTMLE({"always": 1, "never": 0}, outcome_learner=logit(), treatment_learner=logit(),
                       censoring_learner=logit(), survival_model="hazard", horizons=list(nodes), n_folds=3,
                       random_state=20261114, simultaneous=False)
        return lambda: engine.fit(frame, **cols)
    if case == "k_presence":
        frame, cols = panel(nn, 8, False)
        return lambda: LongitudinalData.from_frame(frame, **cols)
    sys.path.insert(0, os.path.join(HERE, "assessment"))
    import probe_cases  # noqa: E402
    return probe_cases.build(case, nn)


def warm():
    frame, cols = panel(2000, 2, False)
    LTMLE({"always": 1, "never": 0}, **CHEAP).fit(frame, **cols)
    if case in ("hazard", "hazard_t8", "mtp", "learned", "msm", "path_t12", "path_tfix_t12") or case.startswith("long_"):
        # path_tfix_t12: no unit follows 'always' through 12 nodes in a fold at 2,000; warm at n.
        build(case, n if case == "path_tfix_t12" else 2000)()


with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    warm()

emit(event="stage_start", stage="fixture", rss=rss(), t=time.perf_counter())
call = build(case, n)
emit(event="stage_end", stage="fixture", rss=rss(), t=time.perf_counter())
gc.collect()
emit(event="stage_start", stage="fit", rss=rss(), t=time.perf_counter())
if trace:
    tracemalloc.start(); before = tracemalloc.get_traced_memory()[0]
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    if case == "k_presence" or laps:
        call()  # warm-up build (or fit)
        times = []
        for _ in range(laps or 3):
            start = time.perf_counter(); result = call(); times.append(time.perf_counter() - start)
        seconds = float(np.median(times))
    else:
        start = time.perf_counter(); result = call(); seconds = time.perf_counter() - start
peak = retained = None
if trace:
    peak = tracemalloc.get_traced_memory()[1] - before
    gc.collect()
    retained = tracemalloc.get_traced_memory()[0] - before
    tracemalloc.stop()
import resource  # noqa: E402
emit(event="stage_end", stage="fit", seconds=seconds, rss=rss(), tracemalloc_peak=peak, tracemalloc_retained=retained,
     ru_maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024, t=time.perf_counter())

emit(event="stage_start", stage="digest", rss=rss(), t=time.perf_counter())
digest = sha(result)
summary = hashlib.sha256(str(result.summary()).encode()).hexdigest() if hasattr(result, "summary") else None
warning_texts = sorted(f"{w.category.__name__}: {w.message}" for w in caught)
emit(event="stage_end", stage="digest", rss=rss(), t=time.perf_counter())
psi = {k: float(e.psi) for k, e in result.estimates.items()} if hasattr(result, "estimates") else {}
emit(event="normalised", records=NORMALISED[0], candidate=CANDIDATE[0])
emit(event="result", digest=hashlib.sha256(f"{digest}{summary}{warning_texts}".encode()).hexdigest(),
     parts={"result": digest, "summary": summary, "warnings": hashlib.sha256(repr(warning_texts).encode()).hexdigest()},
     psi=psi, warning_texts=warning_texts)
