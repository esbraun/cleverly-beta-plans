import numpy as np
rng = np.random.default_rng(1)
for n in (999, 100000):
    Z = rng.normal(size=(n, 200)) + 0.3
    full_m = Z.mean(axis=0); full_s = np.sqrt(np.mean(Z**2, axis=0))
    ok = True
    for g in (1, 2, 3, 8, 50, 199):
        for s in range(0, 200, g):
            sub = np.ascontiguousarray(Z[:, s:s+g])
            if not (np.array_equal(sub.mean(axis=0), full_m[s:s+g]) and np.array_equal(np.sqrt(np.mean(sub**2, axis=0)), full_s[s:s+g])):
                ok = False; print("differs n", n, "g", g); break
    print(n, "column-group invariant:", ok)
