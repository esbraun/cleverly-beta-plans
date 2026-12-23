"""Exact residual-part loss of an in-sample sequential fit with least squares, constant known mechanisms and nested followers.

Y = Q(W) + e at the last node, W ~ N(0, I_d) at baseline, share f_t follows at node t. Every estimate and influence value is linear in e, so
given the design E[SE^2] = |B|_F^2 / n^2 and SD^2 = |a|^2 (sigma = 1). Prints SE/SD against 1 - (1 - F) d / m_K and 1 - d / m_K.
"""
import numpy as np
def maps(X, masks, F, sdr):
    n = len(X); D = np.column_stack([np.ones(n), X]); K = len(masks); T = np.eye(n) * masks[-1]  # T: e -> carried target
    IC = np.zeros((n, n)); prev = [np.ones(n, bool), *masks[:-1]]
    for t in range(K - 1, -1, -1):
        m = masks[t]; P = np.zeros((n, n)); P[:, m] = D @ np.linalg.pinv(D[m]); Q = P @ T * prev[t][:, None]
        if sdr:
            g = m.sum() / prev[t].sum(); T = Q + (m[:, None] / g) * (T - Q)
        else:
            IC += (m[:, None] / F[t]) * (T - Q); T = Q
    return (T if sdr else IC + T)
rng = np.random.default_rng(5); n = 1200
for name, f, d in (("one node, half", (.5,), 60), ("two nodes, half", (.5, .5), 30), ("two nodes, half", (.5, .5), 60), ("three nodes, .7", (.7,) * 3, 40), ("held, five visits, .95", (.5, .95, .95, .95, .95), 48), ("adherent, five visits, .9", (.9,) * 5, 70), ("nearly all follow", (.95, .95), 100)):
    for sdr in (False, True):
        out = []
        for _ in range(6):
            X = rng.normal(size=(n, d)); m = np.ones(n, bool); masks = []; F = []
            for s in f:
                idx = np.flatnonzero(m); keep = rng.permutation(idx)[:round(s * len(idx))]; m = np.zeros(n, bool); m[keep] = True; masks.append(m); F.append(m.mean())
            B = maps(X, masks, F, sdr); a = B.mean(0); B = B - a; out.append((np.sum(B ** 2) / n ** 2, np.sum(a ** 2)))
        se2, sd2 = np.mean(out, 0); r = d / masks[-1].sum()
        ex = np.sqrt((1 - r + F[-1] * r) / (1 + (1 - F[-1]) * r / (1 - r)))
        print(f"{name:<26} {'SDR  ' if sdr else 'LTMLE'} d/m_K={r:.3f} F={F[-1]:.2f} SE/SD={np.sqrt(se2 / sd2):.3f} formula={ex:.3f} first order={1 - (1 - F[-1]) * r:.3f} bound={1 - r:.3f}")
