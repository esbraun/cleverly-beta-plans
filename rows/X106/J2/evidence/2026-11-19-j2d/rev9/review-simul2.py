import sys, warnings, tracemalloc
sys.path.insert(0, "/tmp/claude-0/wt_j2d")
from cleverly.longitudinal import _memory_guard as mg
from tests.unit import _longitudinal_memory_guard_support as support
def run(case, n, **ov):
    _, call = support.build(case, n, max_memory_bytes=10**12, **ov)
    with support.captured_counts() as seen, warnings.catch_warnings():
        warnings.simplefilter("ignore"); tracemalloc.start(); call(); peak=tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    c=seen[0]; p=mg.predicted_bytes(c); return c.family, round(p/2**20,1), round(peak/2**20,1), round(p/peak,2), mg.in_range(c)
run({"est":"mtp","T":2,"R":4,"folds":1,"H":1,"B":20}, 1000)  # warm-up
for n in (2000, 20000):
  for case,ov0 in (({"est":"mtp","T":2,"R":4,"folds":1,"H":1,"B":20},{"ratio":"classifier"}),({"est":"ltmle_eos","T":4,"R":4,"folds":1,"H":1},{}),({"est":"ltmle_eos","T":4,"R":1,"folds":1,"H":1},{})):
    for sim in (False, True):
        print(n, case["est"], case["R"], ov0, sim, run(case, n, simultaneous=sim, **ov0), flush=True)
