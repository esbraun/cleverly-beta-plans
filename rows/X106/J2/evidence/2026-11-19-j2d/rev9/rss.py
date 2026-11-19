"""J2d rev 9 (finding 7): cold-process peak RSS against the traced peak. Usage: rss.py N OUT.jsonl THREADS

One fresh process per cell (this script re-runs itself per cell): imports, builds the fixture, reads
its RSS, then fits once with no warm-up while a thread polls its RSS every 10 ms.  Records the RSS
rise over the fit (peak minus the RSS before the fit) and the ru_maxrss.  THREADS is "1" (every
BLAS/OpenMP variable at 1) or "default" (none set).  The traced peak of the same cell and n is the
grid's (g20*.jsonl, g100.jsonl), read by the packet.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CELLS = [
    dict(est="ltmle_surv", T=8, R=4, folds=3, H=8),
    dict(est="mtp", T=4, R=2, folds=3, H=1, B=20),
    dict(est="sdr", T=8, R=4, folds=3, H=1),
    dict(est="sdr_mtp", T=4, R=2, folds=3, H=1, B=20),
    dict(est="ipsi", T=8, R=4, folds=3, H=1),
    dict(est="hz_point", T=8, R=2, folds=3, H=8, J=2),
    dict(est="hz_back", T=4, R=2, folds=3, H=4),
    dict(est="hz_path", T=8, R=2, folds=3, H=8),
]
if os.environ.get("J2D_RSS") == "rev10":  # rev 10: the LTMLE 20k twin and the separable family
    CELLS = [dict(est="ltmle_surv", T=8, R=4, folds=3, H=8, outcome="linear"),
             dict(est="hz_separable", T=4, R=4, folds=3, H=4, J=2)]
if os.environ.get("J2D_RSS") == "rev10b":  # rev 10 (review finding 3): binding cells per family at 20k
    CELLS = [dict(est="mtp", T=8, R=1, folds=1, H=1, B=0), dict(est="sdr_mtp", T=8, R=2, folds=1, H=1, B=0),
             dict(est="msm", T=8, R=4, folds=3, H=8, surv=True, outcome="linear"),
             dict(est="sdr_surv", T=8, R=4, folds=3, H=8, outcome="linear"),
             dict(est="ipsi_surv", T=8, R=4, folds=3, H=8),
             dict(est="hz_separable", T=8, R=4, folds=3, H=8, J=2)]
if os.environ.get("J2D_RSS") == "rev11c":  # rev 11c: the registered studies' shape at B 320
    CELLS = [dict(est="mtp", T=2, R=4, folds=1, H=1, B=320), dict(est="sdr_mtp", T=2, R=4, folds=1, H=1, B=320)]
if os.environ.get("J2D_RSS") == "rev11d":  # rev 11d: the index-only route at B 320
    CELLS = [dict(est="mtp", T=2, R=4, folds=1, H=1, B=320, density="index"), dict(est="sdr_mtp", T=2, R=4, folds=1, H=1, B=320, density="index")]
THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")

if len(sys.argv) == 4:
    n, out, threads = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    env = {k: v for k, v in os.environ.items() if k not in THREAD_VARS}
    if threads == "1":
        env.update({k: "1" for k in THREAD_VARS})
    for i in range(len(CELLS)):
        subprocess.run([sys.executable, __file__, str(n), out, threads, str(i)], env=env, check=False)
    sys.exit(0)

n, out, threads, i = int(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4])
import resource, threading, time, warnings  # noqa: E402
import psutil  # noqa: E402
sys.path.insert(0, HERE)
from cases import DEFAULTS, build  # noqa: E402

me = psutil.Process()
case = {**DEFAULTS, **CELLS[i]}
engine, call = build(case, n)
before = me.memory_info().rss
peak = [before]
stop = threading.Event()


def poll():
    while not stop.is_set():
        peak[0] = max(peak[0], me.memory_info().rss)
        time.sleep(0.01)


t = threading.Thread(target=poll, daemon=True); t.start()
status, err = "ok", None
start = time.perf_counter()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    try:
        call()
    except Exception as e:
        status, err = "refused", f"{type(e).__name__}: {str(e)[:200]}"
seconds = time.perf_counter() - start
stop.set(); t.join()
rec = dict(case, n=n, threads=threads, status=status, error=err, rss_before=before, rss_peak=peak[0],
           rss_rise=peak[0] - before, ru_maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024,
           seconds=round(seconds, 2))
with open(out, "a") as fh:
    fh.write(json.dumps(rec) + "\n")
print(case["est"], n, threads, status, round(rec["rss_rise"] / 2**20, 1), "MiB", flush=True)
