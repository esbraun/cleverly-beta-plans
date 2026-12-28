"""The base's between-cluster check against the prototype's, on designs a fit accepts: python checks.py   (run on the prototype, with the base's
longitudinal/_estimand_kinds.py given as BASE_KINDS)

Also prints the share examples of the report: .75197645 and 22/30, and the coverage of the second.
"""
import importlib.util, os, sys, types
import numpy as np
from scipy.stats import binom
from cleverly import _model_scope as N
s = importlib.util.spec_from_file_location("cleverly.longitudinal._base_kinds", os.environ["BASE_KINDS"]); B = importlib.util.module_from_spec(s); sys.modules[s.name] = B; s.loader.exec_module(B)
S = types.SimpleNamespace; g = np.random.default_rng(1); agree = {}; same = True
for r in range(3000):
    J, m = int(g.integers(8, 40)), int(g.integers(2, 30)); c = np.repeat(np.arange(J), m); n = J * m; W = g.normal(size=n); Z = g.normal(size=J)[c]
    kind = ["row", "site", "site and row", "mixed"][r % 4]; V = {"row": g.standard_t(3, n), "site": Z, "site and row": W + Z, "mixed": Z + .1 * g.normal(size=n)}[kind]
    x = np.stack([np.column_stack([np.ones(n), np.full(n, a), W, V]) for a in (0., 1.)], 1) * 10. ** g.integers(-3, 4, 4); w = np.ones((n, 2)); o = g.integers(0, 3, n).astype(float) if r % 3 == 0 else np.ones(n)
    ns = S(weights=o, cluster=c); mod = S(design=x, weights=w); a, b = B._between_cluster_term(x, ns), N.between_cluster_term(x, c, o)
    agree.setdefault(kind, []).append((a, b)); same &= np.array_equal(B._cluster_shares(mod, ns), N.cluster_shares(x, w, c, o)) and np.array_equal(B.cells_read(mod, ns), N.cells_read(x, w, o))
for k, v in agree.items(): v = np.array(v); print(f"{k:13s} base fires {v[:, 0].mean():.3f}  prototype {v[:, 1].mean():.3f}  disagree {np.sum(v[:, 0] != v[:, 1])} of {len(v)}")
print("shares and cells identical:", same)
print("near-collinear W, W + bS over 40 seeds, share found:")
for b in (1e-2, 1e-3, 1e-4, 5e-5, 3e-5, 1e-5, 1e-6, 1e-7):
    q = []
    for r in range(40):
        g = np.random.default_rng(r); c = np.repeat(np.arange(32), 40); W = g.normal(size=1280); T = np.where(c % 2, 1., -1.); E = g.normal(size=1280)
        d = lambda t: np.stack([np.column_stack([np.ones(1280), np.full(1280, a), W, W + b * t]) for a in (0., 1.)], 1)
        G = np.einsum("icp,icq->pq", d(T), d(T)); ns = S(weights=np.ones(1280), cluster=c)
        q.append((1 / np.linalg.cond(G) >= 1e-10, B._between_cluster_term(d(T), ns), N.between_cluster_term(d(T), c, ns.weights), N.between_cluster_term(d(E), c, ns.weights)))
    q = np.mean(q, 0); print(f"  b={b:g}: fit accepts {q[0]:.2f}  base finds the site direction {q[1]:.2f}  prototype {q[2]:.2f}  prototype on a row direction {q[3]:.2f}")
print("share of the slope, |V| 1 and .52:", (1 + .52**2)**2 / (2 * (1 + .52**4)), " 22 of 30:", 22 / 30, " its coverage:", 1 - 2 * binom.cdf(6, 22, .5))
v = []
for r in range(500):
    g = np.random.default_rng(r); m = g.choice([10, 20, 40, 90], 8); c = np.repeat(np.arange(8), m); n = len(c); x = np.stack([np.ones(n), np.random.default_rng(r).normal(size=n) + g.normal(size=8)[c]], 1)[:, None]
    v.append(N.cluster_shares(x, np.ones((n, 1)), c, np.ones(n)))
print("eight unequal clusters, share above 1 (intercept, slope):", (np.array(v) > 1).mean(0), "largest", np.array(v).max(0))
