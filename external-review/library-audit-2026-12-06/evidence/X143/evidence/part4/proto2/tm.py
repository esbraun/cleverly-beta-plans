import os, pickle, sys, tracemalloc, warnings, psutil
warnings.simplefilter("ignore")
from cleverly.sensitivity import omitted_variable_bounds
import cleverly.sensitivity.omitted_variable as ov
import stream2
ov.plugin_mechanism_term = stream2.plugin_mechanism_term
small = pickle.load(open(os.environ["P4_WARMUP"], "rb"))
omitted_variable_bounds(small, "ate", nu2_estimator="plugin"); del small
res = pickle.load(open(sys.argv[1], "rb"))
proc = psutil.Process(); base = proc.memory_info().rss
tracemalloc.start(8)
b = omitted_variable_bounds(res, "ate", nu2_estimator="plugin")
cur, peak = tracemalloc.get_traced_memory()
print("traced current MB", cur / 1e6, "traced peak MB", peak / 1e6, "rss above", (proc.memory_info().rss - base) / 1e6)
for s in tracemalloc.take_snapshot().statistics("traceback")[:4]:
    print(round(s.size / 1e6, 1), "MB"); print("\n".join(s.traceback.format()[-6:]))
