import numpy as np


def through_package(p):
    """Exact bin masses passed through the package's hazard clip [1e-12, 1 - 1e-12] and its
    log-space product (density.py _hazard_matrix, _probabilities_from_hazards)."""
    p = np.asarray(p, float)
    below = np.cumsum(p, axis=1)[:, :-1] - p[:, :-1]
    surv = 1.0 - below
    h = np.divide(p[:, :-1], surv, out=np.ones_like(surv), where=surv > 1e-15)
    h = np.clip(h, 1e-12, 1 - 1e-12)
    ls = np.cumsum(np.log1p(-h), axis=1)
    lead = np.log(h); lead[:, 1:] += ls[:, :-1]
    return np.exp(np.column_stack([lead, ls[:, -1]]))
