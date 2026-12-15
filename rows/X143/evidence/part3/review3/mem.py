import sys, time, threading, warnings, os, resource, psutil
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
from harness import data
from harness.learners import l0
import cleverly, numpy as np
from cleverly.sensitivity import covariate_balance
n, p = int(sys.argv[1]), int(sys.argv[2])
frame, truth = data.make("point", n=n, p=p, outcome="binary", treatment=sys.argv[3] if len(sys.argv) > 3 else "binary")
eff = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design)).identify(cleverly.ATE())
res = eff.estimate(outcome_learner=l0("classification"), treatment_learner=l0("classification"), random_state=0)
def hwm():
    for line in open("/proc/self/status"):
        if line.startswith("VmHWM"): return int(line.split()[1]) * 1024
proc = psutil.Process(os.getpid())
cols = None
for rep in range(2):
    base = proc.memory_info().rss
    ru_before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    open("/proc/self/clear_refs", "w").write("5")
    peak = [base]; stop = [False]
    def watch():
        while not stop[0]:
            peak[0] = max(peak[0], proc.memory_info().rss); time.sleep(0.05)
    th = threading.Thread(target=watch); th.start()
    t = time.perf_counter(); tab = covariate_balance(res, random_state=1); dt = time.perf_counter() - t
    stop[0] = True; th.join()
    ru = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    cols = len({r.covariate for r in tab.rows}); copy = n * cols * 8
    print({"rep": rep, "s": round(dt, 2), "cols": cols, "psutil_copies": round((peak[0] - base) / copy, 2),
           "ru_maxrss_minus_before_copies": round((ru - base) / copy, 2), "ru_before_minus_base_copies": round((ru_before - base) / copy, 2),
           "vmhwm_copies": round((hwm() - base) / copy, 2)}, flush=True)
