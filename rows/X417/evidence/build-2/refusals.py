"""Compare the exact return bytes on invalid and ill-conditioned designs."""

import hashlib
from collections import Counter
import numpy as np
from cleverly._model_scope import _row_support

rng = np.random.default_rng(741848)
stats = Counter()
h = hashlib.sha256()
for p in range(2, 10):
    for n in (p - 1, p, p + 7, 80):
        for case in (
            "plain",
            "zero",
            "empty",
            "nan",
            "singular",
            "close",
            "zero slope",
            "bad slope",
            "weight",
            "mass",
            "dead",
            "partial",
        ):
            x = rng.normal(size=(n, 1, p))
            w = np.ones(n)
            m = np.ones((n, 1))
            s = m.copy()
            if case == "zero":
                x[:, 0, 0] = 0
            if case == "empty":
                w[:] = 0
            if case == "nan":
                x[0, 0, 0] = np.nan
            if case == "singular":
                x[:, 0, 0] = x[:, 0, 1]
            if case == "close":
                x[:, 0, 0] = x[:, 0, 1] + 1e-10 * x[:, 0, 0]
            if case == "zero slope":
                s[0] = 0
            if case == "bad slope":
                s[0] = np.nan
            if case == "weight":
                w[:2] = 0
            if case == "mass":
                m[:2] = 0
            if case == "dead":
                x[:2] = 0
            if case == "partial":
                x[:, 0, -1] = 0
                x[-1, 0, :] = 0
                x[-1, 0, -1] = 1
                s[0] = 0
            g, l, f = _row_support(x, w, m, s)
            stats["full" if f.all() else "partial" if f.any() else "none"] += 1
            h.update(l.tobytes() + f.tobytes() + (g < 0).tobytes())
print(stats, h.hexdigest())
