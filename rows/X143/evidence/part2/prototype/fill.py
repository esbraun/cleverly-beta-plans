import time, numpy as np
n, C = 100000, 405
cols = [np.random.default_rng(j).standard_normal(n) for j in range(C)]
for trial in range(2):
    t = time.time(); M = np.empty((n, C))
    for j, c in enumerate(cols): M[:, j] = c
    a = time.time() - t
    for R in (1024, 4096):
        t = time.time(); M2 = np.empty((n, C))
        for r in range(0, n, R):
            blk = M2[r:r + R]
            for j, c in enumerate(cols): blk[:, j] = c[r:r + R]
        print("col fill", round(a, 3), "row-blocked", R, round(time.time() - t, 3), np.array_equal(M, M2))
        del M2
    del M
