"""X131 Part C derivation check: the sequential (observed-path) censored PIT on a discrete law
with a covariate after baseline that drives the hazard and the censoring."""
import sys
import numpy as np
from scipy.special import expit
from cleverly.survival import _pit

K = 6
def draw(rng, n):
    W = rng.normal(size=n); A = rng.binomial(1, expit(0.3 * W))
    L = 0.5 * W + rng.normal(size=n)
    alive = np.ones(n, bool); obs = np.ones(n, bool)
    rows = []  # per node: L, at-risk (alive & obs entering), C, Y
    for k in range(K):
        if k:
            L = 0.6 * L + 0.4 * A + rng.normal(size=n)
        c = expit(2.6 - 0.6 * L + 0.3 * A)            # retention at node k
        lam = expit(-2.0 + 0.8 * L - 0.5 * A + 0.2 * W)
        risk = alive & obs
        C = rng.binomial(1, c).astype(bool)
        Y = rng.binomial(1, lam).astype(bool)
        Cr = np.where(risk, C, True); Yr = risk & C & Y
        rows.append((L.copy(), risk.copy(), Cr.copy(), Yr.copy(), c, lam))
        obs &= Cr; alive &= ~Yr
    return W, A, rows

def clocks(W, A, rows, lam_of, cens_of):
    n = W.size
    S = np.ones(n); G = np.ones(n)
    s_b = np.ones(n); s_t = np.ones(n); s_stat = np.zeros(n, int); s_time = np.full(n, K)
    g_b = np.ones(n); g_t = np.ones(n); g_stat = np.ones(n, int); g_time = np.full(n, K)
    done_s = np.zeros(n, bool); done_g = np.zeros(n, bool)
    for k, (L, risk, C, Y, c, lam) in enumerate(rows):
        at = risk
        ch = 1 - cens_of(k, L, A, W)
        # censoring first: censoring clock
        cen = at & ~C
        g_b[cen] = G[cen]; g_t[cen] = G[cen] * (1 - ch[cen]); g_stat[cen] = 0; g_time[cen] = k
        done_g |= cen
        # event clock censored through k-1
        s_b[cen] = S[cen]; s_t[cen] = S[cen]; s_stat[cen] = 0; s_time[cen] = k; done_s |= cen
        G = np.where(at & C, G * (1 - ch), G)
        la = lam_of(k, L, A, W)
        ev = at & C & Y
        s_b[ev] = S[ev]; s_t[ev] = S[ev] * (1 - la[ev]); s_stat[ev] = 1; s_time[ev] = k; done_s |= ev
        g_b[ev] = G[ev]; g_t[ev] = G[ev]; g_stat[ev] = 1; g_time[ev] = k; done_g |= ev
        S = np.where(at & C & ~Y, S * (1 - la), S)
    end = ~done_s
    s_b[end] = S[end]; s_t[end] = S[end]; s_stat[end] = 0
    end = ~done_g
    g_b[end] = G[end]; g_t[end] = G[end]; g_stat[end] = 1
    return (s_b, s_t, s_time, s_stat), (g_b, g_t, g_time, g_stat)

true_lam = lambda k, L, A, W: expit(-2.0 + 0.8 * L - 0.5 * A + 0.2 * W)
true_c = lambda k, L, A, W: expit(2.6 - 0.6 * L + 0.3 * A)
def run(reps, n, lam_of, cens_of, seed):
    rng = np.random.default_rng(seed); rej = np.zeros(2); masses = []
    for _ in range(reps):
        W, A, rows = draw(rng, n)
        (sb, st, stime, sstat), (gb, gt, gtime, gstat) = clocks(W, A, rows, lam_of, cens_of)
        a = _pit.pit_reading(sb, st, stime.astype(float), sstat, 1e9, "survival")
        b = _pit.pit_reading(gb, gt, gtime.astype(float), gstat, 1e9, "censoring")
        masses.append(a.masses)
        rej += [a.p_value is not None and a.p_value < 0.05, b.p_value is not None and b.p_value < 0.05]
    return rej / reps, np.mean(masses, axis=0)

if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    print("true      ", run(reps, 2000, true_lam, true_c, 1))
    # the hazard read at the baseline L (the path's later covariates dropped) - a wrong model
    first = {}
    def base_lam(k, L, A, W):
        return expit(-2.0 + 0.8 * (0.5 * W) - 0.5 * A + 0.2 * W)
    print("no L_k haz", run(reps // 3, 2000, base_lam, true_c, 2))
    print("no L_k cen", run(reps // 3, 2000, true_lam, lambda k, L, A, W: expit(2.6 - 0.3 * W + 0.3 * A), 3))
