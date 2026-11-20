"""fit_counts cost at n: traced bytes and seconds of the guard's count call. Usage: alloc.py N"""
import sys, time, tracemalloc, warnings
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9")
from cases import DEFAULTS, build
from cleverly.longitudinal import _memory_guard as G
n = int(sys.argv[1]); real = G.fit_counts; out = []
class Stop(Exception): pass
def spy(*a, **k):
    real(*a, **k)  # warm
    tracemalloc.start(); t = time.perf_counter(); c = real(*a, **k); s = time.perf_counter() - t
    peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop(); out.append((c.width, peak, s)); raise Stop
G.fit_counts = spy
for case in (dict(est="ltmle_eos", T=8, R=1, folds=3, H=1, P=128), dict(est="mtp", T=4, R=2, folds=3, H=1, B=20), dict(est="hz_path", T=8, R=2, folds=3, H=8)):
    e, call = build({**DEFAULTS, **case}, n)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try: call()
        except Stop: pass
    w, peak, s = out[-1]
    print(case["est"], "n", n, "width", w, "traced KiB", round(peak / 1024, 1), "ms", round(1000 * s, 3), flush=True)
