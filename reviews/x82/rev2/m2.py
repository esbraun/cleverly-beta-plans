"""X82 rev 2, M2/Q1: size of the SE-free placebo t rule and of the studentized zbar rule
for an AIPW estimator whose GLM nuisances are refit on every permutation (in-sample)."""
import numpy as np
from scipy import stats
def logit_fit(X, a, it=25):
    b = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ b)); W = p * (1 - p)
        b += np.linalg.solve(X.T @ (X * W[:, None]) + 1e-9 * np.eye(X.shape[1]), X.T @ (a - p))
    return 1 / (1 + np.exp(-X @ b))
def aipw(W, A, Y):
    n = len(Y); X = np.column_stack([np.ones(n), W])
    g = np.clip(logit_fit(X, A), 0.01, 0.99)
    XQ = np.column_stack([X, A]); b = np.linalg.lstsq(XQ, Y, rcond=None)[0]
    Q1 = np.column_stack([X, np.ones(n)]) @ b; Q0 = np.column_stack([X, np.zeros(n)]) @ b; QA = XQ @ b
    ic = (A / g - (1 - A) / (1 - g)) * (Y - QA) + Q1 - Q0
    psi = ic.mean(); return psi, (ic - psi).std(ddof=1) / np.sqrt(n)
rng = np.random.default_rng(20261022)
R = 20; c_t = stats.t.ppf(0.975, R - 1); c_z = stats.norm.ppf(0.975)
for n, Yform in ((300, "linear"), (1000, "linear"), (1000, "misspecified")):
    rej_t = rej_z = 0; ratio = []; D = 2000
    for d in range(D):
        W = rng.normal(size=(n, 2)); A = rng.binomial(1, 1 / (1 + np.exp(-(W[:, 0] - 0.5 * W[:, 1]))))
        if Yform == "linear": Y = W[:, 0] + W[:, 1] + 0.5 * A + rng.normal(size=n)
        else: Y = np.exp(W[:, 0]) + W[:, 1] ** 2 + 0.5 * A * (1 + W[:, 0]) + rng.normal(size=n)
        ps, ses = [], []
        for r in range(R):
            p, s = aipw(W, rng.permutation(A), Y); ps.append(p); ses.append(s)
        ps = np.array(ps); ses = np.array(ses)
        t = ps.mean() / (ps.std(ddof=1) / np.sqrt(R)); rej_t += abs(t) > c_t
        rej_z += abs(np.sqrt(R) * np.mean(ps / ses)) > c_z
        ratio.append(ses.mean() / ps.std(ddof=1))
    print(f"n={n} outcome={Yform} D={D}: SE-free t size {rej_t / D:.4f}; zbar size {rej_z / D:.4f}; "
          f"mean(se*)/sd(psi*) median {np.median(ratio):.3f}", flush=True)
