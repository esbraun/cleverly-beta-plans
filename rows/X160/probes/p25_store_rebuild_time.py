"""X160-F2 review-1 M1: wall time of one store rebuild at R0 width (100,000 x 435, F-order)."""
import time, numpy as np
n, k = 100_000, 435
cols = [np.random.default_rng(j).normal(size=n) for j in range(k)]
for c in cols: c.setflags(write=False)
ts = []
for _ in range(5):
    t = time.perf_counter()
    out = np.empty((n, k), order="F")
    for j, c in enumerate(cols): out[:, j] = c
    ts.append(time.perf_counter() - t); del out
print("rebuild 100000 x 435 F-order:", [round(x, 3) for x in ts])
