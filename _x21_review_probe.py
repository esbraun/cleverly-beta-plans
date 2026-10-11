"""X21 plan review probe: is the one-step arm-1 under-coverage a variance-estimator rate effect?

Reuses the planning probe's functions. Reports SE/SD for both forms, coverage, and the
oracle-IC SE, at several n. Not evidence.
"""

import sys

import numpy as np
from scipy.special import expit

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-beta-plans")
from _x21_sim_probe import draw, fit_g, fluct, qr_fit  # noqa: E402

TRUTH = {0: 0.4999, 1: 0.5380}


def one(rng, n, kind, c, max_iter=50, tol=1e-8):
    w1, w2, a, y = draw(rng, n)
    g1 = fit_g(w1, w2, a, kind, n, c)
    lin = -w1 + 2 * w1 * w2
    g1_0 = expit(lin)
    out = {}
    for arm in (0, 1):
        ia = (a == arm).astype(float)
        g = np.maximum(g1 if arm == 1 else 1 - g1, 0.01)
        g0 = g1_0 if arm == 1 else 1 - g1_0
        q0 = expit(0.2 * arm + lin)
        psi0 = np.mean(ia * y / g)
        qr = qr_fit(y, ia, g)
        dg = qr / g * (ia - g)
        os_ = psi0 - dg.mean()
        se_os = (ia * y / g - dg).std(ddof=1) / np.sqrt(n)
        gs, qrs = g, qr
        rounds = 0
        for _ in range(max_iter):
            rounds += 1
            gs = fluct(ia, gs, qrs)
            qrs = qr_fit(y, ia, gs)
            dgs = qrs / gs * (ia - gs)
            if abs(dgs.mean()) <= tol:
                break
        psit = np.mean(ia * y / gs)
        se_t = (ia * y / gs - dgs).std(ddof=1) / np.sqrt(n)
        # oracle IC at g0 with Qr0 = Q0 on this law
        se_or = (ia * y / g0 - q0 / g0 * (ia - g0)).std(ddof=1) / np.sqrt(n)
        dist_n = np.sqrt(np.mean((g - g0) ** 2))
        dist_s = np.sqrt(np.mean((gs - g0) ** 2))
        out[arm] = (os_, psit, se_os, se_t, se_or, dist_n, dist_s, rounds)
    return out


def main():
    kind, c, n, reps, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    rng = np.random.default_rng(seed)
    res = {0: [], 1: []}
    for _ in range(reps):
        o = one(rng, n, kind, c)
        for arm in (0, 1):
            res[arm].append(o[arm])
    for arm in (0, 1):
        r = np.array(res[arm])
        t = TRUTH[arm]
        sd_os, sd_t = r[:, 0].std(ddof=1), r[:, 1].std(ddof=1)
        print(
            f"{kind} c={c} n={n} arm={arm} "
            f"bias/sd os={(r[:, 0].mean() - t) / sd_os:+.3f} t={(r[:, 1].mean() - t) / sd_t:+.3f} "
            f"se/sd os={r[:, 2].mean() / sd_os:.3f} t={r[:, 3].mean() / sd_t:.3f} "
            f"oracle_se/sd_t={r[:, 4].mean() / sd_t:.3f} "
            f"cov os={np.mean(np.abs(r[:, 0] - t) <= 1.96 * r[:, 2]):.3f} "
            f"t={np.mean(np.abs(r[:, 1] - t) <= 1.96 * r[:, 3]):.3f} "
            f"L2(g_n-g0)={r[:, 5].mean():.4f} L2(g*-g0)={r[:, 6].mean():.4f} rounds={r[:, 7].mean():.1f} max={r[:, 7].max():.0f}",
            flush=True,
        )


if __name__ == "__main__":
    main()
