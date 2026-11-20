"""J2d rev 11 (design review of rev 10, findings 2 and 6): the cold worker footprint.

Usage: coldworkers.py OUT.jsonl  (drives); coldworkers.py OUT.jsonl CASE_JSON N JOBS  (one child).

One fresh process per case, n and n_jobs, with the loky executor cold, so the workers start during the
fit. A thread samples every 20 ms the parent's RSS and every child's full RSS (each child is new). At
the instant of the largest sum it records the parent's part (RSS rise over the RSS before the fit) and
the children's part (their whole RSS, import baseline included). The parent's tracemalloc peak is
recorded too, and ``adjusted`` = max(parent part, parent traced peak) + children part, so the parent
counts at least its traced peak.  After the fit the idle RSS of each child is recorded (the baseline a
started worker holds).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
THREADS = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")}
F_SDR = (3, 5, 10, 20)
CASES = ([(dict(est=e, T=8, R=2, folds=F, H=1), n) for e in ("sdr", "ipsi") for F in F_SDR for n in (20000,)]
         + [(dict(est=e, T=8, R=2, folds=F, H=1), 100000) for e in ("sdr", "ipsi") for F in (3, 10)]
         + [(c, n) for c in (dict(est="ltmle_eos", T=8, R=2, folds=10, H=1), dict(est="mtp", T=4, R=2, folds=10, H=1, B=20),
                             dict(est="sdr_mtp", T=4, R=2, folds=10, H=1, B=20), dict(est="hz_point", T=8, R=2, folds=10, H=8),
                             dict(est="hz_back", T=4, R=2, folds=10, H=4), dict(est="hz_path", T=8, R=2, folds=10, H=8),
                             dict(est="hz_separable", T=4, R=4, folds=10, H=4, J=2)) for n in (20000,)]
         + [(dict(est="mtp", T=4, R=2, folds=10, H=1, B=20), 100000), (dict(est="hz_path", T=8, R=2, folds=10, H=8), 100000)]
         + [(dict(est="ltmle_eos", T=4, R=2, folds=3, H=1, boot=4), 20000), (dict(est="sdr", T=8, R=2, folds=10, H=1, boot=4), 20000)])

#: rev 11b (design review of rev 11, findings 1 and 2): j > F, j > B, and 5k.
CASES_B = ([(dict(est=e, T=4, R=2, folds=2, H=h), 5000) for e, h in (("ltmle_eos", 1), ("hz_path", 4), ("hz_point", 4))]
           + [(dict(est="ltmle_eos", T=4, R=2, folds=3, H=1, boot=2), 5000), (dict(est="sdr", T=8, R=2, folds=7, H=1), 5000)]
           + [(dict(est=e, T=8, R=2, folds=F, H=1), 5000) for e in ("sdr", "ipsi") for F in (3, 10)]
           + [(dict(est="hz_path", T=8, R=2, folds=3, H=8), 20000), (dict(est="ltmle_surv", T=4, R=2, folds=3, H=4), 20000)])
#: rev 11c: high density-bin counts (checks against rev 11b's flat continuous (w, m)).
CASES_C = [(dict(est=e, T=2, R=4, folds=5, H=1, B=B), 2000) for e in ("mtp", "sdr_mtp") for B in (160, 320)]
#: rev 11d: the index-only and classifier density routes (20k F 10 derive w, m; 5k F 3 check).
CASES_D = ([(dict(est=e, T=4, R=2, folds=10, H=1, B=80, density=d), 20000) for e in ("mtp", "sdr_mtp") for d in ("index", "classifier")]
           + [(dict(est=e, T=4, R=2, folds=3, H=1, B=80, density=d), 5000) for e in ("mtp", "sdr_mtp") for d in ("index", "classifier")])
if os.environ.get("J2D_COLD") == "d":
    CASES = CASES_D
if os.environ.get("J2D_COLD") == "c":
    CASES = CASES_C
if os.environ.get("J2D_COLD") == "b":
    CASES = CASES_B
if len(sys.argv) == 2:
    out = sys.argv[1]
    done = set()
    if os.path.exists(out):
        for line in open(out):
            r = json.loads(line); done.add((r["case"], r["n"], r["n_jobs"]))
    for case, n in CASES:
        for jobs in (1, 2, 4):
            key = json.dumps(case, sort_keys=True)
            if (key, n, jobs) in done:
                continue
            subprocess.run([PY, __file__, out, key, str(n), str(jobs)], env={**os.environ, **THREADS}, check=False)
    sys.exit(0)

import gc, threading, time, tracemalloc, warnings  # noqa: E402
import psutil  # noqa: E402
sys.path.insert(0, HERE)
from cases import DEFAULTS, build  # noqa: E402

out, key, n, jobs = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
case = {**DEFAULTS, **json.loads(key), "n_jobs": jobs}
me = psutil.Process()
engine, call = build(case, n)
gc.collect()
before = me.memory_info().rss
best = {"sum": 0, "parent": 0, "children": 0, "count": 0}
stop = threading.Event()


def poll():
    while not stop.is_set():
        try:
            parent = me.memory_info().rss - before
            kids = 0; count = 0
            for c in me.children(recursive=True):
                try:
                    kids += c.memory_info().rss; count += 1
                except psutil.Error:
                    pass
            if parent + kids > best["sum"]:
                best.update(sum=parent + kids, parent=parent, children=kids, count=count)
        except psutil.Error:
            pass
        time.sleep(0.02)


t = threading.Thread(target=poll, daemon=True); t.start()
tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
status, err = "ok", None
start = time.perf_counter()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    try:
        call()
    except Exception as e:
        status, err = "refused", f"{type(e).__name__}: {str(e)[:200]}"
seconds = time.perf_counter() - start
traced = tracemalloc.get_traced_memory()[1] - base
tracemalloc.stop(); stop.set(); t.join()
idle = []
for c in me.children(recursive=True):
    try:
        idle.append(c.memory_info().rss)
    except psutil.Error:
        pass
rec = dict(case=key, n=n, n_jobs=jobs, status=status, error=err, parent_traced=traced, concurrent=best["sum"],
           parent_part=best["parent"], children_part=best["children"], children_at_peak=best["count"],
           adjusted=max(best["parent"], traced) + best["children"], idle_children=idle, seconds=round(seconds, 2))
with open(out, "a") as fh:
    fh.write(json.dumps(rec) + "\n")
print(json.loads(key)["est"], json.loads(key)["folds"], n, jobs, status, round(rec["adjusted"] / 2**20, 1), "MiB", flush=True)
