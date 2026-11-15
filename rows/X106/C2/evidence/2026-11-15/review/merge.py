import numpy as np
rng = np.random.default_rng(2)
for n in (999, 100_000, 1_000_003):
    for P in (2, 4, 12, 200):
        Z = rng.normal(size=(n, P)) + 0.3
        ref_sum, ref_mean = Z.sum(axis=0), Z.mean(axis=0)
        ok = True
        for c in (1, 7, 655, 4096):
            acc = Z[:c].sum(axis=0) if c > 1 else Z[0].copy()
            for s in range(c, n, c):
                acc = np.add.reduce(np.concatenate([acc[None], Z[s:s+c]]), axis=0)
            ok &= np.array_equal(acc, ref_sum) and np.array_equal(acc / n, ref_mean)
        print(f"n={n} P={P} carried row-sequential accumulator == full axis-0 sum/mean: {ok}")
