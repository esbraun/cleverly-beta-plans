import sys, time, threading, warnings, psutil, os
warnings.simplefilter("ignore")
from harness import data
from harness.learners import l0
import cleverly
from cleverly.sensitivity import omitted_variable_bounds
from sklearn.linear_model import LogisticRegression
n, p = int(sys.argv[1]), int(sys.argv[2])
frame, truth = data.make("point", n=n, p=p, outcome="binary")
eff = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design)).identify(cleverly.ATE())
t = time.perf_counter()
res = eff.estimate(outcome_learner=l0("classification"), treatment_learner=LogisticRegression(C=1.0, max_iter=2000), random_state=0)
print("fit_s", round(time.perf_counter() - t, 1), flush=True)
proc = psutil.Process(os.getpid())
for rep in range(2):
    base = proc.memory_info().rss; peak = [base]; stop = [False]
    def watch():
        while not stop[0]:
            peak[0] = max(peak[0], proc.memory_info().rss); time.sleep(0.05)
    th = threading.Thread(target=watch); th.start()
    t = time.perf_counter(); b = omitted_variable_bounds(res, "ate", nu2_estimator="plugin"); dt = time.perf_counter() - t
    stop[0] = True; th.join()
    print({"rep": rep, "s": round(dt, 2), "peak_above_MB": round((peak[0] - base) / 1e6)}, flush=True)
