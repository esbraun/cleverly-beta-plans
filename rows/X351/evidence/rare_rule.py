"""X351: residual of a coefficient in standard errors where each joint rule stops the walk; solver level, one block."""
import numpy as np, hard, prototype
from cleverly.fluctuation import InitialFit
from cleverly.fluctuation._score import StopContext
from cleverly.fluctuation.submodel import Submodel
prototype.METRIC = "info"
for kind in ("rare", "binary", "overlap", "weights"):
    for rule in ("scaled_var", "sample_size"):
        res = []
        for seed in range(40):
            y, q0, p, c, g, w, a = hard.make(kind, seed)
            sm = Submodel(c, {1.0: p / g[:, None], 0.0: -p / (1 - g)[:, None]}, ("a", "b", "c"), "effect_modification")
            f = prototype.solve(y, InitialFit(q0, {1.0: q0, 0.0: q0}), sm, w, stopping=rule, stop=StopContext(None, 1.0))
            M = np.linalg.inv((w[:, None] * p).T @ p / len(y))
            ic = (w * (y - f.targeted.observed))[:, None] * (c @ M)
            res.append(np.abs(ic.mean(0)) / (ic.std(0, ddof=1) / np.sqrt(len(y))))
        print(kind, rule, f"largest residual/SE: median {np.median(np.max(res, 1)):.3f} max {np.max(res):.3f}; bound of scaled_var {1 / np.log(500):.3f}")
