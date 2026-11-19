"""J2d rev 9 (finding 5): per-worker RSS and the parent's traced peak at n_jobs 1, 2, 4. Usage: workers.py N OUT.jsonl

Copy of ../workers.py on the rev 9 builders (cases.py), plus the parent's tracemalloc peak over the
fit (``parent_traced``), and the hazard families and a bootstrap at F 10 (the larger phase).

For each case and n_jobs, runs one fit in this process with a thread polling the RSS of this process
and of every child (loky workers) every 20 ms. Workers are started and warmed by a small fit at the
same n_jobs first, and the reading is the peak of each child's RSS above its idle RSS before the fit
(max over children: the per-worker figure) and the parent's peak RSS above its RSS before the fit.
"""
import gc, json, sys, threading, time, tracemalloc, warnings
import psutil
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9")
from cases import build  # noqa: E402


def build_case(case, n):
    return build(case, n)[1]

n, out = int(sys.argv[1]), sys.argv[2]
me = psutil.Process()


def children():
    return {c.pid: c for c in me.children(recursive=True)}


def poll(stop, peaks, idle=None):
    while not stop.is_set():
        try:
            total = 0
            parent = me.memory_info().rss
            peaks["parent"] = max(peaks["parent"], parent)
            for pid, c in children().items():
                try:
                    rss = c.memory_info().rss
                    peaks.setdefault(pid, 0)
                    peaks[pid] = max(peaks[pid], rss)
                    total += rss - (idle or {}).get(pid, 0)
                except psutil.Error:
                    pass
            # rev 10c: the concurrent footprint, parent rise plus every child's RSS above its idle
            # RSS (a child started during the fit counts whole), at one instant.
            peaks["concurrent"] = max(peaks.get("concurrent", 0), parent - peaks["before"] + total)
        except psutil.Error:
            pass
        time.sleep(0.02)


import os
CASES_F3 = [dict(est="ltmle_eos", T=8, R=2, folds=3, H=1), dict(est="ltmle_surv", T=8, R=1, folds=3, H=8),
         dict(est="sdr", T=8, R=2, folds=3, H=1), dict(est="ipsi", T=8, R=2, folds=3, H=1),
         dict(est="ltmle_eos", T=4, R=2, folds=3, H=1, boot=4), dict(est="ltmle_eos", T=4, R=2, folds=10, H=1, boot=2),
         dict(est="mtp", T=4, R=2, folds=3, H=1, B=20), dict(est="hz_point", T=8, R=2, folds=3, H=8),
         dict(est="hz_back", T=4, R=2, folds=3, H=4), dict(est="hz_path", T=8, R=2, folds=3, H=8)]
#: rev 10 (design review of rev 9, finding 2): the default ten folds.
CASES_F10 = [dict(est="ltmle_eos", T=8, R=2, folds=10, H=1), dict(est="sdr", T=8, R=2, folds=10, H=1),
             dict(est="ipsi", T=8, R=2, folds=10, H=1), dict(est="mtp", T=4, R=2, folds=10, H=1, B=20),
             dict(est="hz_point", T=8, R=2, folds=10, H=8), dict(est="hz_separable", T=4, R=4, folds=10, H=4, J=2),
             dict(est="sdr_mtp", T=4, R=2, folds=10, H=1, B=20)]
CASES_F5 = [dict(est="sdr", T=8, R=2, folds=5, H=1), dict(est="ipsi", T=8, R=2, folds=5, H=1)]  # rev 10: shape in F
#: rev 10c: the concurrent footprint where the sum of per-worker peaks exceeded the prediction.
CASES_CONC = [dict(est=e, T=8, R=2, folds=F, H=1) for e in ("sdr", "ipsi") for F in (3, 5, 10)] + [
    dict(est="sdr_mtp", T=4, R=2, folds=10, H=1, B=20), dict(est="ltmle_eos", T=8, R=2, folds=10, H=1)]
CASES_R = [dict(est=e, T=8, R=2, folds=F, H=1) for e in ("sdr", "ipsi") for F in (10, 20)]
CASES = {"rev": CASES_R, "f10": CASES_F10, "f5": CASES_F5, "conc": CASES_CONC}.get(os.environ.get("J2D_WORKERS"), CASES_F3)
import os.path
done = set()
if os.path.exists(out):  # rev 10: resume after a container restart (same case and n_jobs skipped)
    for line in open(out):
        r = json.loads(line)
        done.add((r["est"], r["T"], r["folds"], r.get("boot", 0), r["n_jobs"]))
with open(out, "a") as fh:
    for case in CASES:
        for jobs in (1, 2, 4):
            if (case["est"], case["T"], case["folds"], case.get("boot", 0), jobs) in done:
                continue
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                build_case(dict(case, T=2, H=min(case["H"], 2), n_jobs=jobs), 2000)()  # start and warm the workers (T = 2: a T = 8 fit at 2,000 rows is singular)
            call = build_case(dict(case, n_jobs=jobs), n)
            gc.collect()
            idle = {pid: c.memory_info().rss for pid, c in children().items()}
            before = me.memory_info().rss
            peaks = {"parent": before, "before": before}
            stop = threading.Event(); t = threading.Thread(target=poll, args=(stop, peaks, idle)); t.start()
            tracemalloc.start(); traced_base = tracemalloc.get_traced_memory()[0]
            start = time.perf_counter()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                result = call()
            seconds = time.perf_counter() - start
            parent_traced = tracemalloc.get_traced_memory()[1] - traced_base
            tracemalloc.stop()
            stop.set(); t.join()
            concurrent = peaks.pop("concurrent", 0); peaks.pop("before")
            per_worker = [peaks[pid] - idle.get(pid, 0) for pid in peaks if pid != "parent"]
            rec = dict(case, n=n, n_jobs=jobs, parent=peaks["parent"] - before, workers=len(per_worker),
                       worker_max=max(per_worker, default=0), worker_sum=sum(per_worker), new_workers=sum(pid not in idle for pid in peaks if pid != "parent"), parent_traced=parent_traced, concurrent=concurrent, seconds=seconds)
            del result, call
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            print(rec, flush=True)
