"""Wrong verdicts of the site-level check on models that a fit accepts, over the shift of a covariate.
Row: V = c + W, terms (1, a, V, a (V - c)) and (1, a, V, aV). No site direction: the check must not fire.
Site: V = c + S for a site normal S, and V = c + W + b S beside c + W. The check must fire."""
import sys, numpy as np
from cleverly import _model_scope as m
from cleverly.msm import check_projection_rank
def joint(f):  # terms of both arms side by side, and whether a fit accepts them
    Z = np.stack([np.column_stack([np.broadcast_to(np.asarray(p, float), n) for p in f(a)]) for a in (0., 1.)], 1)
    try: check_projection_rank(np.einsum("iap,iaq->pq", Z, Z)/n, ["t"]*Z.shape[2]); ok = True
    except Exception: ok = False
    return Z.reshape(n, -1), ok
for n, G in ((1280, 32), (100_000, 30)):
    wrong = {}; seen = {}
    for seed in range(12 if n > 5000 else 60):
        rng = np.random.default_rng([339, n, seed]); g = np.arange(n) % G; o = np.ones(n)
        for e in np.arange(0, 7.1, .5):
            c = 10**e*rng.uniform(1, 2); W = rng.normal(size=n); S = rng.normal(size=G)[g]
            V = c + W; U = c + S; b = 10**rng.uniform(-4.5, 0); X = V + b*S
            for name, f, want in (("row, centred interaction", lambda a: (1, a, V, a*(V-c)), False),
                                  ("row, plain interaction", lambda a: (1, a, V, a*V), False),
                                  ("row, V and rescaled V by arm", lambda a: (1, a, V if a else V/1.8-32, 1e-3*W**2), False),
                                  ("site, plain interaction", lambda a: (1, a, U, a*U), True),
                                  ("site, centred interaction", lambda a: (1, a, U, a*(U-c)), True),
                                  ("combined site part", lambda a: (1, a, V-c, X-c), True)):
                z, ok = joint(f)
                if ok:
                    seen[name] = seen.get(name, 0)+1
                    wrong[name] = wrong.get(name, 0) + (m.between_cluster_direction(z, g, o) != want)
    print("rows", n, {k: f"{wrong[k]} wrong of {seen[k]}" for k in seen})
