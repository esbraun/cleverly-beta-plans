"""D2c probe: row-tiled gemv against the whole gemv (tiles of 64-row multiples from row 0)."""

import numpy as np

rng = np.random.default_rng(2)
bad = tot = 0
for n in (1000, 4001, 4002, 4003, 8000, 33333, 100001):
    for k in (24, 80, 160, 320, 560, 1120, 1777, 2272, 3600):
        x = rng.random((n, k))
        w = rng.random(k) * (rng.random(k) > 0.3)
        full = x @ w
        for tile in (64, 256, 1024, 4096):
            out = np.concatenate([x[s : s + tile] @ w for s in range(0, n, tile)])
            tot += 1
            bad += not np.array_equal(out, full)
print(bad, "of", tot, "differ")  # 2026-11-25, OpenBLAS (NumPy 2.5.5), threads 1: 0 of 252
