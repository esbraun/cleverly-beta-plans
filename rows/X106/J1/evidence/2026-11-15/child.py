"""One X106 J1 case in a fresh process. Usage: child.py ARM_ROOT CASE N [--trace].

Writes JSON lines to stdout: identity (imported path, HEAD, sentinel), stage markers with the
child's own RSS, and digests of the fit. Run with PYTHONPATH=ARM_ROOT/src and thread variables 1.
CASE: timing (the assessment probe's survival_ctmle call), s1 (p = 6, four nodes), s1p2 (s1's law
without the four added columns: p = 2, four nodes), s2 (five selection folds), or a witness name w1..w9 (see the comparison plan).
"""
import dataclasses, hashlib, json, os, subprocess, sys, time, tracemalloc, types, warnings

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
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import cleverly  # noqa: E402
from cleverly.longitudinal import collaborative, LongitudinalData, SurvivalCTMLE  # noqa: E402
from cleverly.learners import GLM  # noqa: E402
from cleverly.datasets import make_point_survival  # noqa: E402
emit(event="stage_end", stage="import", rss=rss(), t=time.perf_counter())

head = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
imported = os.path.realpath(cleverly.__file__)
emit(event="identity", imported=imported, head=head, arm_root=os.path.realpath(arm_root),
     sentinels={"J1": code_hash(collaborative._HazardSelector.path.__code__)}, numpy=np.__version__)
if not imported.startswith(os.path.realpath(arm_root) + os.sep):
    emit(event="refused", reason="imported path outside the arm worktree")
    sys.exit(3)

NEW_FIELDS = {"target_solves", "candidate_pairs"}


def feed(h, v, seen=None):
    """Hash ``v`` with no depth cutoff; an object with no data form is refused."""
    seen = set() if seen is None else seen
    if isinstance(v, np.ndarray):
        h.update(f"{v.dtype}{v.shape}".encode())
        h.update(np.ascontiguousarray(v).tobytes() if v.dtype != object else repr(v.tolist()).encode())
        return
    if isinstance(v, (int, float, str, bool, bytes, type(None), np.generic)):
        h.update(repr(v).encode()); return
    if id(v) in seen:
        h.update(b"<cycle>"); return
    seen = seen | {id(v)}
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        h.update(type(v).__name__.encode())
        for f in dataclasses.fields(v):
            if f.name in NEW_FIELDS:
                continue
            h.update(f.name.encode()); feed(h, getattr(v, f.name), seen)
    elif isinstance(v, dict):
        for k in sorted(v, key=repr):
            h.update(repr(k).encode()); feed(h, v[k], seen)
    elif isinstance(v, (list, tuple, frozenset, set)):
        items = sorted(v, key=repr) if isinstance(v, (set, frozenset)) else v
        h.update(f"{type(v).__name__}{len(v)}".encode())
        for x in items:
            feed(h, x, seen)
    elif hasattr(v, "__dict__") and not callable(v):
        h.update(type(v).__name__.encode()); feed(h, vars(v), seen)
    elif hasattr(v, "__slots__"):
        h.update(type(v).__name__.encode())
        feed(h, {s: getattr(v, s, None) for s in v.__slots__}, seen)
    elif "0x" not in repr(v):
        h.update(repr(v).encode())
    else:
        raise TypeError(f"no data form to hash for {type(v).__name__}")


def sha(v):
    h = hashlib.sha256(); feed(h, v); return h.hexdigest()


def frame_of(case, n):
    times = 4 if case in ("s1", "s1p2") else 2
    frame, _ = make_point_survival(n=n, seed=20261114, n_times=times)
    base = ["W1", "W2"]
    if case == "s1":
        extra = np.random.default_rng(20261115).normal(size=(n, 4))
        for j in range(4):
            frame[f"X{j + 3}"] = extra[:, j]; base.append(f"X{j + 3}")
    return frame, base, list(range(1, times + 1))


def build(case, n):
    regimens = {"always": 1, "never": 0}
    settings = dict(outcome_learner=GLM(family="binomial"), n_folds=3, random_state=20261114,
                    simultaneous=False, survival_model="hazard", selection_folds=3)
    if case in ("timing", "s1", "s1p2", "s2"):
        frame, base, grid = frame_of(case, n)
        data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                                   baseline=base, grid=grid)
        settings["horizons"] = grid
        if case == "s2":
            settings["selection_folds"] = 5
        return data, regimens, settings
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import witnesses  # noqa: E402
    return witnesses.build(case, n)


emit(event="stage_start", stage="fixture", rss=rss(), t=time.perf_counter())
data, regimens, settings = build(case, n)
emit(event="stage_end", stage="fixture", rss=rss(), t=time.perf_counter())

emit(event="stage_start", stage="fit", rss=rss(), t=time.perf_counter())
if trace:
    tracemalloc.start()
start = time.perf_counter()
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    result = SurvivalCTMLE(regimens, **settings).fit(data)
seconds = time.perf_counter() - start
peak = tracemalloc.get_traced_memory()[1] if trace else None
if trace:
    tracemalloc.stop()
import resource  # noqa: E402
emit(event="stage_end", stage="fit", seconds=seconds, rss=rss(), tracemalloc_peak=peak,
     ru_maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024, t=time.perf_counter())

emit(event="stage_start", stage="digest", rss=rss(), t=time.perf_counter())
parts = {name: sha(getattr(result, name)) for name in ("estimates", "fits", "selection")}
parts["mechanism"] = sha(result.mechanism)
parts["warnings"] = hashlib.sha256(repr(sorted(f"{w.category.__name__}: {w.message}" for w in caught)).encode()).hexdigest()
parts["fit_warnings"] = sha(result.fit_warnings)
for name in ("inference_status", "identified_effect", "fitted_method"):
    value = getattr(result, name)
    parts[name] = sha(value() if callable(value) else value)
parts["summary"] = hashlib.sha256(str(result.summary()).encode()).hexdigest()
records = {}
for key, rec in result.selection.items():
    # The record's summary without the new "Solves" row: the baseline has no such row.
    bare = dataclasses.replace(rec, target_solves=()) if hasattr(rec, "target_solves") else rec
    records[repr(key)] = hashlib.sha256(str(bare.summary()).encode()).hexdigest()
parts["record_summaries"] = sha(records)
digest = hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()
counts = {repr(k): [list(getattr(v, f, ()) or ()) for f in ("target_solves", "candidate_pairs")]
          for k, v in result.selection.items()}
emit(event="stage_end", stage="digest", rss=rss(), t=time.perf_counter())
emit(event="result", digest=digest, parts=parts, counts=counts,
     psi={k: float(e.psi) for k, e in result.estimates.items()},
     warning_texts=sorted(f"{w.category.__name__}: {w.message}" for w in caught),
     restarts=any(any(s > 0 for s in v.n_steps) for v in result.selection.values()))
