"""Resident memory of the default-library cells, beside their traced peaks (review M1 of the allowance).

Usage: rss_gap.py OUT.jsonl CASES.json  (drives: one fresh process per case and n_jobs; resumes)
       rss_gap.py OUT.jsonl CASE_JSON N JOBS  (one child)

CASES.json holds [{"n": N, "jobs": J, ...case}].  The child builds the case with the D recal
``cases.build`` (no tracemalloc), records the guard counts of the fit's own preflight, and samples
every 20 ms the RSS of itself and of every child process.  ``rise`` is the largest sum over the
fit less the parent's RSS just before it; worker processes count whole (their import baseline
included).  The scikit-learn tree arrays a random forest allocates in C are resident but not
traced, which is why this run exists.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RECAL = os.path.join(HERE, "..", "2026-11-25-j2d-recal")
THREADS = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                            "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")}

if len(sys.argv) == 3:
    out, spec = sys.argv[1], json.load(open(sys.argv[2]))
    done = set()
    if os.path.exists(out):
        for line in open(out):
            r = json.loads(line)
            done.add((json.dumps(r["case"], sort_keys=True), r["n"], r["jobs"]))
    for item in spec:
        item = dict(item)
        n, jobs = item.pop("n"), item.pop("jobs", 1)
        key = json.dumps(item, sort_keys=True)
        if (key, n, jobs) not in done:
            subprocess.run([sys.executable, __file__, out, key, str(n), str(jobs)],
                           env={**os.environ, **THREADS}, check=False)
    sys.exit(0)

import threading, time, warnings  # noqa: E402

import psutil  # noqa: E402

sys.path.insert(0, RECAL)
from cases import DEFAULTS, build  # noqa: E402
from cleverly.longitudinal import _memory_guard  # noqa: E402

out, key, n, jobs = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
case = {**DEFAULTS, **json.loads(key), "n_jobs": jobs}
seen = []
original = _memory_guard.fit_counts


def spy(*args, **kwargs):
    counts = original(*args, **kwargs)
    seen.append(counts)
    return counts


_memory_guard.fit_counts = spy
_, call = build(case, n)
me = psutil.Process()
before = me.memory_info().rss
peak = [before, 0]  # parent and children RSS at the instant of the largest sum
stop = threading.Event()


def sample():
    while not stop.is_set():
        try:
            parent = me.memory_info().rss
            children = 0
            for child in me.children(recursive=True):
                try:
                    children += child.memory_info().rss
                except psutil.Error:
                    pass
        except psutil.Error:
            continue
        if parent + children > peak[0] + peak[1]:
            peak[:] = [parent, children]
        time.sleep(0.02)


thread = threading.Thread(target=sample, daemon=True)
thread.start()
start = time.time()
status, error = "ok", None
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    try:
        call()
    except Exception as exc:  # noqa: BLE001
        status, error = type(exc).__name__, str(exc)[:300]
stop.set()
thread.join()
counts = None
if seen:
    import dataclasses
    counts = dataclasses.asdict(seen[0])
row = dict(case=json.loads(key), n=n, jobs=jobs, status=status, error=error,
           seconds=round(time.time() - start, 1), rss_before=before, rss_parent=peak[0],
           rss_children=peak[1], rise=peak[0] + peak[1] - before, counts=counts)
with open(out, "a") as fh:
    fh.write(json.dumps(row) + "\n")
print(row["status"], n, jobs, case.get("est"), case.get("B"), round(row["rise"] / 2**20, 1), "MiB", row["seconds"], "s")
