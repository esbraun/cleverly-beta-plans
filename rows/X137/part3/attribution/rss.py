import sys, resource, warnings, time, os
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
sys.path.insert(0, "/tmp/x137/x165")
from harness import data as hdata
from harness.learners import learner_set
from harness.routes import Context
import x165_routes
route, n, p = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
kw = {"snmm": {"censoring": False}, "blip": {"censoring": False}, "learned": {"nodes": 2}}[route]
frame, truth = hdata.make("longitudinal", n=n, p=p, **kw)
ctx = Context(frame=frame, truth=truth, learners=learner_set("L0"), options={})
work = getattr(x165_routes, route)(ctx)
warnings.simplefilter("ignore")
import psutil
proc = psutil.Process()
base = proc.memory_info().rss
pre = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
t = time.time(); work.fit()
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
print(f"{route} n={n} p={p} src={os.environ['PYTHONPATH']} base={base/1e9:.2f}GB peakRSS={peak/1e9:.2f}GB excess={(peak-base)/work.design_bytes:.2f} designs time={time.time()-t:.0f}s premax={pre/1e9:.2f}GB")
