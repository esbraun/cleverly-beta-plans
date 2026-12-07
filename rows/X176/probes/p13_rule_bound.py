"""X176 probe p13: brute-force checks of the closed forms in sensitivity/_rule_bound.py.

Each function is compared with an independent computation on random inputs: dense sampling of
the simplex (Dirichlet draws plus every vertex and edge grid), direct enumeration, and the
defining inequality of the majorant. Prints one line per check with the worst discrepancy.
"""
import itertools

import numpy as np

from cleverly.sensitivity import _rule_bound as rb

rng = np.random.default_rng(176013)


def simplex_points(k, m=4000):
    pts = [rng.dirichlet(np.ones(k) * a, size=m) for a in (0.2, 1.0, 5.0)]
    pts.append(np.eye(k))
    grid = np.linspace(0, 1, 201)
    for i, j in itertools.combinations(range(k), 2):
        e = np.zeros((grid.size, k)); e[:, i] = grid; e[:, j] = 1 - grid
        pts.append(e)
    return np.vstack(pts)


def fine_simplex(k):
    if k == 2:
        t = np.linspace(0, 1, 200_001)
        return np.column_stack([t, 1 - t])
    m = 600
    i, j = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing="ij")
    keep = i + j <= m
    a, b = i[keep] / m, j[keep] / m
    return np.column_stack([a, b, 1 - a - b])


def quad(pi, c, kk):
    return np.sum((pi - kk) ** 2 * c, axis=-1)


worst = {}
for k in (2, 3, 4):
    P = simplex_points(k)
    for rep in range(40):
        n = 25
        c_pos = rng.uniform(1.0, 30.0, size=(n, k))           # second moments, >= 1
        kk = rng.dirichlet(np.ones(k), size=n)
        kk[: n // 3] = np.eye(k)[rng.integers(0, k, n // 3)]   # deterministic comparators too
        # vertex_moments: supremum over the simplex of sum (pi-K)^2 c (convex) at a vertex
        for comp in (None, kk):
            val, dens = rb.vertex_moments(c_pos, comp, natural=False)
            kz = np.zeros_like(c_pos) if comp is None else comp
            brute = np.array([quad(P, c_pos[i], kz[i]).max() for i in range(n)])
            worst["vertex_moments sup"] = max(worst.get("vertex_moments sup", 0), np.max(np.abs(val - brute) / brute))
            worst["vertex_moments attained"] = max(worst.get("vertex_moments attained", 0),
                                                  np.max(np.abs(quad(dens, c_pos, kz) - val) / val))
        val, _ = rb.vertex_moments(c_pos, None, natural=True)
        worst["vertex_moments natural"] = max(worst.get("vertex_moments natural", 0),
                                             np.max(np.abs(val - (c_pos.max(axis=1) - 1))))
        # majorant: sum kappa c - k0 >= largest second moment, for c >= 1
        for comp, nat in ((None, False), (kk, False), (None, True)):
            kap, off = rb.majorant_weights(n, k, comp, nat)
            sup, _ = rb.vertex_moments(c_pos, comp, natural=nat)
            gap = np.sum(kap * c_pos, axis=1) - off - sup
            worst["majorant >= sup (min gap)"] = min(worst.get("majorant >= sup (min gap)", np.inf), gap.min())
        # _value_maximum / _contrast_maximum on indefinite coefficients
        c_any = rng.normal(0, 5, size=(n, k))
        c_any[: n // 4] = -np.abs(c_any[: n // 4])               # all-negative rows (interior max)
        c_any[n // 4: n // 4 + 2, 0] = 0.0                        # zero coefficients
        v, reg = rb._value_maximum(c_any)
        brute = np.array([np.sum(P**2 * c_any[i], axis=1).max() for i in range(n)])
        worst["_value_maximum >= brute"] = min(worst.get("_value_maximum >= brute", np.inf), (v - brute).min())
        worst["_value_maximum attained"] = max(worst.get("_value_maximum attained", 0),
                                              np.max(np.abs(np.sum(reg**2 * c_any, axis=1) - v)))
        worst["_value_maximum regime in simplex"] = max(worst.get("_value_maximum regime in simplex", 0),
                                                       np.max(np.abs(reg.sum(axis=1) - 1)) + max(0, -reg.min()))
        v, reg = rb._contrast_maximum(c_any, kk)
        brute = np.array([quad(P, c_any[i], kk[i]).max() for i in range(n)])
        worst["_contrast_maximum >= brute"] = min(worst.get("_contrast_maximum >= brute", np.inf), (v - brute).min())
        worst["_contrast_maximum attained"] = max(worst.get("_contrast_maximum attained", 0),
                                                 np.max(np.abs(quad(reg, c_any, kk) - v)))
        worst["_contrast_maximum regime in simplex"] = max(worst.get("_contrast_maximum regime in simplex", 0),
                                                          np.max(np.abs(reg.sum(axis=1) - 1)) + max(0, -reg.min()))

# uniform_gains: lambda* = sup_pi nu2_L/nu2_s; check (a) attained ratio equals lambda*,
# (b) no sampled regime beats it, (c) for the value, against a direct per-row search.
for k in (2, 3):
    P = simplex_points(k, 1500)
    for rep in range(20):
        n = 12
        h = rng.uniform(1.0, 10.0, size=(n, k))
        r = h * rng.uniform(0.5, 3.0, size=(n, k))
        w = rng.uniform(0.5, 2.0, size=n)
        for comp in (None, rng.dirichlet(np.ones(k), size=n)):
            g = rb.uniform_gains(r, h, w, comparator=comp)
            kz = np.zeros_like(r) if comp is None else comp
            # the moments recomputed here from the returned regime, not read from the result
            gap0 = g.regime - kz
            ratio = np.average(np.sum(gap0**2 * r, axis=1), weights=w) / np.average(np.sum(gap0**2 * h, axis=1), weights=w)
            worst["uniform_gains: ratio at its regime vs lambda*"] = max(
                worst.get("uniform_gains: ratio at its regime vs lambda*", 0), abs(ratio - g.lambda_star) / g.lambda_star)
            # random regimes: pick a sampled point per row, many times
            idx = rng.integers(0, P.shape[0], size=(4000, n))
            pi = P[idx]                                      # (4000, n, k)
            num = np.sum(w * np.sum((pi - kz) ** 2 * r, axis=2), axis=1)
            den = np.sum(w * np.sum((pi - kz) ** 2 * h, axis=2), axis=1)
            ok = den > 1e-9
            best = np.max(num[ok] / den[ok])
            worst["uniform_gains: sampled ratio - lambda* (max)"] = max(
                worst.get("uniform_gains: sampled ratio - lambda* (max)", -np.inf), (best - g.lambda_star) / g.lambda_star)
            # Dinkelbach iteration on a fine simplex grid, an independent optimiser
            F = fine_simplex(k)
            lam = best
            for _ in range(60):
                c = r - lam * h
                vals = np.stack([quad(F, c[i], kz[i]) for i in range(n)])   # (n, |F|)
                j = vals.argmax(axis=1)
                pi = F[j]
                gap = pi - kz
                d = np.sum(w * np.sum(gap**2 * h, axis=1))
                if d <= 0:
                    break
                lam = np.sum(w * np.sum(gap**2 * r, axis=1)) / d
            key = f"uniform_gains vs fine-grid Dinkelbach |rel|, K={k}"
            worst[key] = max(worst.get(key, 0), abs(lam - g.lambda_star) / g.lambda_star)
        # natural course: deterministic rules only
        t = np.ones(n)
        g = rb.uniform_gains(r, h, w, natural=t)
        # an independent Dinkelbach iteration over per-row deterministic rules
        lam = 1.0
        for _ in range(200):
            c = r - lam * h
            j = c.argmax(axis=1)
            rows = np.arange(n)
            num = np.average(r[rows, j], weights=w) - 1
            den = np.average(h[rows, j], weights=w) - 1
            new = num / den
            if abs(new - lam) < 1e-14:
                break
            lam = new
        worst["uniform_gains natural vs Dinkelbach (rel)"] = max(
            worst.get("uniform_gains natural vs Dinkelbach (rel)", 0), abs(lam - g.lambda_star) / g.lambda_star)

for key, value in worst.items():
    print(f"{key}: {value:.3g}")
