"""Peak of omitted_variable_bounds outside the stack: plugin_mechanism_term replaced by a probe that
records RSS on entry and returns the head's value (stream2), with the stack's own peak separated."""
import gc, os, pickle, sys, threading, time, warnings, json
import psutil
warnings.simplefilter("ignore")
from cleverly.sensitivity import omitted_variable_bounds
import cleverly.sensitivity.omitted_variable as ov
import stream2
proc = psutil.Process()
peak = [0]
marks = {}
orig = stream2.plugin_mechanism_term
def probe(*a, **k):
    marks["enter"] = proc.memory_info().rss
    marks["peak_before_enter"] = peak[0]
    out = orig(*a, **k)
    marks["exit"] = proc.memory_info().rss
    marks["peak_at_exit"] = peak[0]
    return out
ov.plugin_mechanism_term = probe
with open(os.environ["P4_WARMUP"], "rb") as fh:
    small = pickle.load(fh)
omitted_variable_bounds(small, "ate", nu2_estimator="plugin"); del small
res = pickle.load(open(sys.argv[1], "rb"))
gc.collect(); base = proc.memory_info().rss
peak[0] = base; stop = [False]; marks.clear()
def sample():
    while not stop[0]:
        peak[0] = max(peak[0], proc.memory_info().rss); time.sleep(0.01)
th = threading.Thread(target=sample, daemon=True); th.start()
b = omitted_variable_bounds(res, "ate", nu2_estimator="plugin")
stop[0] = True; th.join()
mb = lambda v: round((v - base) / 1e6)
print(json.dumps({k: mb(v) for k, v in marks.items()} | {"peak_total": mb(peak[0])}))
