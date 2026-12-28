"""Peak of the pattern scan in this order: cold, warm, with a background thread allocating."""
import sys, threading, time, tracemalloc
from types import SimpleNamespace
import numpy as np
sys.path.insert(0, "tests/unit"); sys.path.insert(0, ".")
import test_exact_hot_paths as T
n, terms = 160_000, 64
design = T._indicator_design(np.arange(n) % terms, terms)
c = SimpleNamespace(design=design, pair=(1.0, 0.0)); a = (np.arange(n) % 2).astype(float); y = ((np.arange(n) // 2) % 2).astype(float); one = np.ones(n, bool)
def peak(f):
    tracemalloc.start()
    try: f(y, a, one, one, msm=None, contrast=c); return tracemalloc.get_traced_memory()[1] / design.nbytes
    finally: tracemalloc.stop()
print("cold", peak(T._coefficients_on_constant_cells), "reference", peak(T._cells_reference))
print("warm", [round(peak(T._coefficients_on_constant_cells), 4) for _ in range(5)], "limit 0.25")
stop = [False]
def noise():
    while not stop[0]: x = np.zeros(int(0.25 * design.nbytes) // 8); time.sleep(.001)
t = threading.Thread(target=noise); t.start(); print("another thread holding 20 MB", peak(T._coefficients_on_constant_cells)); stop[0] = True; t.join()
