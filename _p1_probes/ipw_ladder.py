"""Re-review: can the slow_both ladder see a remainder linear in the pi error? IPW projection (no outcome fit) as the witness."""
import sys
import numpy as np
from scipy.special import expit
sys.argv = ["x", "none"]
src = open("/home/user/cleverly-beta-plans/_p1_probes/probes.py").read().split('if __name__ == "__main__" and sys.argv[1] not in')[0]
exec(src)
W, lp, lm, r = obs_law(2_000_000, seed=5)
pi1 = expit(lp); mu = lambda a: expit(lm(a))
A = r.binomial(1, pi1); Y = r.binomial(1, mu(A))
F = np.column_stack([np.ones(len(A)), W[:, 0], W[:, 2]])
M, beta0, ic = projection_parts(W, pi1, mu, A, Y, F)
sd = ic.std(0)
h = W[:, 0] ** 2 - 1 / 3 + W[:, 0] * W[:, 2]
c = 5.0
for n in (1000, 4000, 16000):
    off = c * n ** (-1 / 3)
    pin = expit(lp + off * h)
    # exact arm sum: E[phi sum_a s_a (pi0(a)/pin(a)) mu0(a)]
    t = pi1 / pin * mu(1) - (1 - pi1) / (1 - pin) * mu(0)
    b = np.linalg.solve(M, F.T @ t / len(A)) - beta0
    print(f"n={n}: IPW-projection bias/SD = {np.round(b / (sd / np.sqrt(n)), 3)}")
