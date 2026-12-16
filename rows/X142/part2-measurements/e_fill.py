"""E-fill (plan-part2 section 5): _long_expansion alone, one run; prints wall and tracemalloc peak.

usage: PYTHONPATH=<src> python e_fill.py
"""
import time, tracemalloc, numpy as np
import cleverly.learners.density as dm
rng = np.random.default_rng(0)
cov = rng.normal(size=(60000, 355)); bins = rng.integers(0, 34, 60000)
t = time.perf_counter(); d, y, r = dm._long_expansion(cov, bins, 34); wall = time.perf_counter() - t
h = hash(d[::997].tobytes()) ^ hash(y.tobytes())
del d, y, r
tracemalloc.start(); d, y, r = dm._long_expansion(cov, bins, 34); pk = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
print(f"wall {wall:.3f} s; peak {pk/2**20:.0f} MiB; table {d.nbytes/2**20:.0f} MiB; shape {d.shape}")
