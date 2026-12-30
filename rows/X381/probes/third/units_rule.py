"""Is the corrected requirement on units right?  Written without the earlier probes' formulas.

Six cells of W, binary Y.  One shared logistic fit along the numerators of the log-ratio scale, then
the projection, iterated.  No library code.  Every curve is a numerical derivative of the whole map.
Four settings: which of the outcome regression Q and the treatment probability g is right.
"""
import sys
import numpy as np
from scipy.special import expit, logit

W = 6
S = np.array([-.9, -.4, -.1, .3, .5, 1.1])          # a law of its own, not the test law
Z = np.array([0, 1, 0, 1, 1, 0.])
G = expit(.2 + .7 * S - .5 * Z)                      # P(A = t | W)
F = np.column_stack([np.ones(W), S, Z])              # the correct outcome model
Q = expit(np.column_stack([F @ [-.6, .5, .4], F @ [.1, .9, -.3]]))   # arms (r, t)
WRONG_Q = np.column_stack([np.full(W, .35), np.full(W, .6)])
WRONG_G = np.full(W, .5)
P = np.stack([(1 - G)[:, None] * np.stack([1 - Q[:, 0], Q[:, 0]], 1),
              G[:, None] * np.stack([1 - Q[:, 1], Q[:, 1]], 1)], 1) / W      # (w, a, y)


def newton(X, m, y, off):
    b = np.zeros(X.shape[1])
    for _ in range(200):
        mu = expit(off + X @ b)
        step = np.linalg.lstsq(X.T @ ((m * mu * (1 - mu))[:, None] * X), X.T @ (m * (y - mu)), rcond=None)[0]
        b = b + step / max(1, abs(X @ step).max() / 2)
        if abs(step).max() < 1e-13:
            break
    return b


def numerators(u, beta):
    s = u * S
    e = expit(beta[0] + beta[1] * S)                 # beta in unit 1
    one, zero = np.ones(W), np.zeros(W)
    k = max(1., abs(s).max())
    r = np.column_stack([one, zero, np.logaddexp(0, s) / k, e, S * e])
    t = np.column_stack([zero, one, np.logaddexp(0, -s) / k, e - 1, S * (e - 1)])
    return r, t


def slope(p, u, how_q, how_g):
    """The converted slope of the law p (w, a, y), nuisances by the setting."""
    na = p.sum(2); nw = na.sum(1); y = p[:, :, 1] / na
    q0 = WRONG_Q if how_q == "wrong" else np.column_stack(
        [expit(F @ newton(F, na[:, a], y[:, a], 0.)) for a in (0, 1)])
    g1 = {"wrong": WRONG_G, "known": G}.get(how_g)
    if g1 is None:
        g1 = expit(F @ newton(F, nw, na[:, 1] / nw, 0.))
    g = np.column_stack([1 - g1, g1])
    phi = np.column_stack([np.ones(W), S]); q = q0; beta = None
    for _ in range(300):
        tot = q.sum(1)
        new = newton(phi, nw * tot, q[:, 1] / tot, 0.)
        if beta is not None and abs(new - beta).max() < 1e-12:
            break
        beta = new
        r, t = numerators(u, beta)
        both = np.concatenate([r * np.sqrt(nw)[:, None], t * np.sqrt(nw)[:, None]])
        U, d, V = np.linalg.svd(both, full_matrices=False)
        M = V[d > 1e-10 * d[0]].T / d[d > 1e-10 * d[0]]
        X = np.concatenate([(r @ M) / g[:, :1], (t @ M) / g[:, 1:]])
        m = np.concatenate([na[:, 0], na[:, 1]])
        b = newton(X, m, np.concatenate([y[:, 0], y[:, 1]]), logit(q0.T.ravel()))
        q = expit(logit(q0.T.ravel()) + X @ b).reshape(2, W).T
    return beta[1]


def curve(u, q, g):
    h = 1e-5
    out = np.zeros(24)
    for i in range(24):
        atom = np.zeros(24); atom[i] = 1; atom = atom.reshape(W, 2, 2)
        out[i] = (slope(P + h * (atom - P), u, q, g) - slope(P - h * (atom - P), u, q, g)) / (2 * h)
    return out


if __name__ == "__main__":
    truth = newton(np.column_stack([np.ones(W), S]), Q.sum(1), Q[:, 1] / Q.sum(1), 0.)[1]
    print("true slope", truth)
    sd = lambda c: np.sqrt((P.ravel() * c * c).sum() - (P.ravel() * c).sum() ** 2)
    for q in ("fitted", "wrong"):
        for g in ("known", "fitted", "wrong"):
            c = {u: curve(u, q, g) for u in (1., 10., 1e-3, 1e6)}
            print(f"Q {q:6} g {g:6}", "bias", *(f"{slope(P, u, q, g) - truth:+.1e}" for u in c),
                  "| SD at 1", f"{sd(c[1.]):.4f}", "| gap SD / SD", *(f"{u:g}: {sd(c[u] - c[1.]) / sd(c[1.]):.2e}" for u in list(c)[1:]))
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    for q, g in (("fitted", "fitted"), ("fitted", "wrong"), ("wrong", "known")):
        for n in (4000, 16000, 64000):
            rng = np.random.default_rng([381, 3, n])
            x = np.array([[slope(d, u, q, g) for u in (1., 10.)] for d in
                          rng.multinomial(n, P.ravel(), size=R).reshape(-1, W, 2, 2) / n])
            print("draws", q, g, n, "SD", f"{x[:, 0].std():.4f}", "RMS gap / SD", f"{np.sqrt(np.mean((x[:, 1] - x[:, 0]) ** 2)) / x[:, 0].std():.5f}", flush=True)
