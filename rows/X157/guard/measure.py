"""X157-F7 (plan rev 3): cold whole-tree memory of parallel IPSI and SDR, beside the guard's prediction.

Usage:
    python measure.py OUT_DIR            drive every cell not yet recorded (resume-safe)
    python measure.py OUT_DIR CELL_JSON  one cell, in a fresh process (the driver calls this)

Method: archived X106 ``coldworkers.py`` (plans b0e199f, rev9), one fresh process per cell with the
loky executor cold, extended for the plan's records. ``cases.py`` and ``tfix.py`` are byte copies of
the archived builders. A thread samples every ``rss_ms`` (20 ms) the parent's RSS rise over its pre-fit
RSS and every child's whole RSS; a second thread samples every ``pss_ms`` (100 ms) the whole tree's
PSS and USS (``memory_full_info``). Each keeps its own peak and the parts at that peak. The guard's
``check_fit`` is wrapped to record its ``Prediction`` (``max_memory_bytes`` is set high so no cell is
refused; admission at the default budget and at 15e9 is computed from the prediction). Each finished
cell appends one JSON line to OUT_DIR/records.jsonl.
"""
import json, os, platform, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
THREADS = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")}
WATCHDOG = 13.5e9  # whole-tree RSS at which a cell is stopped and recorded as oom
#: Baseline columns that give widest-history widths of about 20, 55 and 155 at T 5 with the J2d panel
#: (P baseline + 4 time-varying + 5 treatments + censoring); the record carries the guard's width.
WIDTH_P = (11, 46, 146)


def cells():
    if os.environ.get("X157_RUN") == "3":
        return run3_cells(os.environ.get("X157_CODE", "current"))
    out = []
    ladder = dict(est="ipsi", T=5, R=3, H=1, censor=True)
    # j 1 first (traced draws), narrow to wide
    for jobs in (1, 2, 4):
        for P in WIDTH_P:
            for n in (20000, 100000):
                for F in (5, 10, 20):
                    if F == 5 and n == 20000:
                        continue
                    reps = 3 if F == 10 else 1
                    for rep in range(reps):
                        out.append(dict(kind="case", case={**ladder, "P": P, "folds": F}, n=n, jobs=jobs, rep=rep))
    # one-factor checks at width 155, 100k, F 10
    for jobs in (1, 4):
        out.append(dict(kind="case", case={**ladder, "P": 146, "folds": 10, "censor": False}, n=100000, jobs=jobs, rep=0, tag="uncensored"))
        out.append(dict(kind="case", case={**ladder, "P": 146, "folds": 10, "R": 2}, n=100000, jobs=jobs, rep=0, tag="two_tilts"))
    # SDR at its archived 10-fold 100k shape, cold
    for jobs in (1, 2, 4):
        out.append(dict(kind="case", case=dict(est="sdr", T=8, R=2, folds=10, H=1), n=100000, jobs=jobs, rep=0, tag="sdr_archived"))
    # drift anchor: the archived IPSI cold cell
    out.append(dict(kind="case", case=dict(est="ipsi", T=8, R=2, folds=10, H=1), n=100000, jobs=4, rep=0, tag="anchor"))
    # the exact audit cell through the harness route, 3 repeats, plus one at 20 ms PSS sampling
    for rep in range(3):
        out.append(dict(kind="audit", n=100000, p=100, jobs=4, rep=rep, tag="audit"))
    out.append(dict(kind="audit", n=100000, p=100, jobs=4, rep=0, pss_ms=20, tag="audit_pss20"))
    out.append(dict(kind="audit", n=100000, p=100, jobs=2, rep=0, tag="audit"))
    out.append(dict(kind="audit", n=100000, p=100, jobs=1, rep=0, tag="audit"))
    for c in out:
        c["key"] = json.dumps({k: v for k, v in c.items() if k != "key"}, sort_keys=True)
    return out


def run3_cells(code):
    """Plan rev 4 review checks (run 3).  ``X157_CODE=current``: two more audit j 2 repeats and
    the 200k linearity cell; ``X157_CODE=pre-x137``: the drift anchors on the parent of
    ``618890fe`` (X137 part 2a), IPSI j 1 and 4 and SDR j 2."""
    if code == "current":
        out = [dict(kind="audit", n=100000, p=100, jobs=2, rep=rep, tag="audit") for rep in (1, 2)]
        ladder = dict(est="ipsi", T=5, R=3, H=1, censor=True, P=11, folds=10)
        out += [dict(kind="case", case=ladder, n=200000, jobs=j, rep=0, tag="linearity") for j in (1, 2)]
    else:
        out = [dict(kind="case", case=dict(est="ipsi", T=8, R=2, folds=10, H=1), n=100000, jobs=j,
                    rep=0, tag="anchor") for j in (1, 4)]
        out.append(dict(kind="case", case=dict(est="sdr", T=8, R=2, folds=10, H=1), n=100000,
                        jobs=2, rep=0, tag="sdr_archived"))
    for c in out:
        c["code"] = code
        c["key"] = json.dumps({k: v for k, v in c.items() if k != "key"}, sort_keys=True)
    return out


def drive(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "records.jsonl")
    done = set()
    if os.path.exists(path):
        for line in open(path):
            done.add(json.loads(line)["key"])
    todo = [c for c in cells() if c["key"] not in done]
    print(f"{len(done)} recorded, {len(todo)} to run", flush=True)
    for c in todo:
        proc = subprocess.run([PY, __file__, out_dir, c["key"]], env={**os.environ, **THREADS}, check=False)
        written = os.path.exists(path) and any(json.loads(line)["key"] == c["key"] for line in open(path))
        if not written:
            # the child died before writing (killed, segfault): record it so a resume moves on
            with open(path, "a") as fh:
                fh.write(json.dumps(dict(key=c["key"], cell=json.loads(c["key"]), status="died",
                                         exit_code=proc.returncode)) + "\n")


if __name__ == "__main__" and len(sys.argv) == 2:
    drive(sys.argv[1])
    sys.exit(0)

import gc, threading, time, tracemalloc, warnings  # noqa: E402
import psutil  # noqa: E402

sys.path.insert(0, HERE)
out_dir, key = sys.argv[1], sys.argv[2]
cell = json.loads(key)
jobs = cell["jobs"]
N = int(os.environ.get("X157_SMOKE_N", cell["n"]))  # smoke runs only; the record keeps the cell's n

import cleverly  # noqa: E402
from cleverly.longitudinal import _memory_guard as guard  # noqa: E402

captured = {}
_check = guard.check_fit


def _wrapped(estimator, data, **counts):
    estimator.max_memory_bytes = 2**60
    pred = _check(estimator, data, **counts)
    captured["prediction"] = pred
    return pred


guard.check_fit = _wrapped

if cell["kind"] == "case":
    from cases import DEFAULTS, build  # noqa: E402
    case = {**DEFAULTS, **cell["case"], "n_jobs": jobs}
    engine, call = build(case, N)
else:
    harness_root = os.path.normpath(os.path.join(HERE, "..", "..", "..", "external-review", "library-audit-2026-12-06"))
    sys.path.insert(0, harness_root)
    from harness import data as datamod, learners as learnmod, routes as routemod  # noqa: E402
    frame, truth = datamod.make("longitudinal", n=N, p=cell["p"], categorical="codes")
    learners = learnmod.learner_set("L0", truth=learnmod.register_truth("cell", frame, truth), seed=0, instrumented=False)
    ctx = routemod.Context(frame=frame, truth=truth, learners=learners, options={}, n_jobs=jobs, random_state=0,
                           max_memory_bytes=2**60)
    build_route = routemod.resolve(os.path.join(HERE, "..", "probes", "ipsi_route.py") + ":build", None)
    workload = build_route(ctx)
    call = workload.fit

me = psutil.Process()
gc.collect()
before_rss = me.memory_info().rss
before_pss = me.memory_full_info().pss
rss_ms, pss_ms = cell.get("rss_ms", 20) / 1000, cell.get("pss_ms", 100) / 1000
best = {"sum": 0}
best_pss = {"pss": 0}
pids = set()
stop = threading.Event()
oom = threading.Event()


def poll_rss():
    while not stop.is_set():
        try:
            parent = me.memory_info().rss - before_rss
            kids, count = 0, 0
            for c in me.children(recursive=True):
                try:
                    kids += c.memory_info().rss; count += 1; pids.add(c.pid)
                except psutil.Error:
                    pass
            if parent + kids > best["sum"]:
                best.update(sum=parent + kids, parent=parent, children=kids, count=count)
            if parent + before_rss + kids > WATCHDOG:
                oom.set()
                write(dict(key=key, cell=cell, status="oom", rss_peak=parent + kids))
                for c in me.children(recursive=True):
                    try:
                        c.kill()
                    except psutil.Error:
                        pass
                os._exit(3)
        except psutil.Error:
            pass
        time.sleep(rss_ms)


def poll_pss():
    while not stop.is_set():
        try:
            info = me.memory_full_info()
            parent_pss, parent_uss = info.pss - before_pss, info.uss
            kp, ku = 0, 0
            for c in me.children(recursive=True):
                try:
                    ci = c.memory_full_info(); kp += ci.pss; ku += ci.uss
                except psutil.Error:
                    pass
            if parent_pss + kp > best_pss["pss"]:
                best_pss.update(pss=parent_pss + kp, parent_pss=parent_pss, children_pss=kp, parent_uss=parent_uss,
                                children_uss=ku)
        except psutil.Error:
            pass
        time.sleep(pss_ms)


def write(rec):
    with open(os.path.join(out_dir, "records.jsonl"), "a") as fh:
        fh.write(json.dumps(rec) + "\n")


threads = [threading.Thread(target=poll_rss, daemon=True), threading.Thread(target=poll_pss, daemon=True)]
for t in threads:
    t.start()
traced = None
if jobs == 1:
    tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
status, err = "ok", None
start = time.perf_counter()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    try:
        call()
    except Exception as e:
        status, err = "error", f"{type(e).__name__}: {str(e)[:300]}"
seconds = time.perf_counter() - start
if jobs == 1:
    traced = tracemalloc.get_traced_memory()[1] - base
    tracemalloc.stop()
stop.set()
for t in threads:
    t.join()
idle = []
for c in me.children(recursive=True):
    try:
        idle.append(c.memory_info().rss)
    except psutil.Error:
        pass

pred = captured.get("prediction")
parts = None
if pred is not None:
    counts = pred.counts
    w, m = guard.share(counts.family, counts.folds)
    parts = dict(predicted=pred.predicted, draw=pred.draw, pooled=pred.pooled, workers=pred.workers,
                 bootstrap=pred.bootstrap, band=pred.band, learner=pred.learner, share_w=w, share_m=m,
                 family=counts.family, width=counts.width, folds=counts.folds, plans=counts.plans,
                 n_times=counts.n_times, jobs=getattr(counts, "jobs", None), worker_bytes=guard.WORKER_BYTES,
                 helper_bytes=guard.HELPER_BYTES, margin=guard.MARGIN,
                 admitted_15e9=pred.predicted <= 15e9)
parent_part = best.get("parent", 0)
rec = dict(key=key, cell=cell, n_run=N, status=status, error=err, seconds=round(seconds, 2),
           parent_traced=traced, rss_peak=best.get("sum", 0), parent_part=parent_part,
           children_part=best.get("children", 0), children_at_peak=best.get("count", 0),
           adjusted=max(parent_part, traced or 0) + best.get("children", 0),
           respawns=max(0, len(pids) - jobs) if jobs > 1 else 0, worker_pids_seen=len(pids),
           pss_rise_peak=best_pss.get("pss", 0), parent_pss=best_pss.get("parent_pss"),
           children_pss=best_pss.get("children_pss"), parent_uss=best_pss.get("parent_uss"),
           children_uss=best_pss.get("children_uss"), idle_children=idle, before_rss=before_rss,
           prediction=parts,
           versions=dict(cleverly=getattr(cleverly, "__version__", None),
                         cleverly_commit=subprocess.run(["git", "-C", os.path.dirname(cleverly.__file__), "rev-parse", "HEAD"],
                                                        capture_output=True, text=True).stdout.strip(), python=platform.python_version(),
                         numpy=__import__("numpy").__version__, sklearn=__import__("sklearn").__version__,
                         joblib=__import__("joblib").__version__),
           box=dict(cpus=os.cpu_count(), ram=psutil.virtual_memory().total))
write(rec)
print(cell.get("tag", cell["kind"]), cell.get("case", {}).get("P"), cell.get("case", {}).get("folds"), cell["n"], jobs, status,
      round(rec["adjusted"] / 2**30, 2), "GiB adj", round(rec["pss_rise_peak"] / 2**30, 2), "GiB pss",
      None if parts is None else round(parts["predicted"] / 2**30, 2), "GiB pred", flush=True)
