import numpy as np
rng = np.random.default_rng(0)
bad = 0; tot = 0
for n in (7, 100, 1000, 4097, 100000):
    for C in (1, 3, 8, 33, 355, 1065):
        if n * C > 4e7: continue
        M = rng.lognormal(size=(n, C)); w = rng.uniform(0, 2, size=n)
        full = w @ M
        for width in (1, 2, 3, 4, 5, 8, 16, 64, 256):
            for a in range(0, C, width):
                b = min(C, a + width)
                part = w @ np.ascontiguousarray(M[:, a:b])
                tot += 1
                if part.tobytes() != full[a:b].tobytes():
                    bad += 1
print(bad, tot)
import numpy; numpy.show_config() if False else None
