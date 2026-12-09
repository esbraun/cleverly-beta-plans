"""Group A: capped-shift truth accuracy. Closed form (A ~ N(2, 1.58) marginally) vs library; own RQMC
shows the spread of a single 2**18 scrambled-Sobol rule on this discontinuous integrand; residual check
on generator data across seeds."""
import numpy as np
from scipy import stats, integrate
import cleverly.datasets.synthetic as syn
Qm = lambda w, a: 1 + 0.5 * a + 0.25 * a**2 + w[:, 0] - 0.5 * w[:, 1] + 0.2 * w[:, 2]
zs = []; inc = []
for seed in range(20, 26):
    df, tr = syn.make_shift_dose(400_000, seed=seed)
    W = df[["W1", "W2", "W3"]].to_numpy(); A = df.A.to_numpy(); Y = df.Y.to_numpy()
    r = Y - Qm(W, A); zs.append(r.mean() / (r.std() / np.sqrt(len(r))))
    d = np.where(A + 0.5 > 5, A, A + 0.5); inc.append(np.mean(Qm(W, d) - Qm(W, A)))
print("resid z by seed", np.round(zs, 2))
print("own-data increment mean", np.mean(inc), "+-", np.std(inc) / np.sqrt(len(inc)))
s = np.sqrt(1.58)
f = lambda a: stats.norm.pdf(a, 2, s) * 0.25 * (a + 1.25)
print("quad closed form check", integrate.quad(f, -20, 4.5, epsabs=1e-14)[0])
# own RQMC of the same integrand at 2**18 points, 32 scrambles (none = library seed)
vals = []
for sc in range(101, 133):
    u = stats.qmc.Sobol(d=4, scramble=True, seed=sc).random_base2(18)
    x = stats.norm.ppf(u); a = 2 + 0.7 * x[:, 0] - 0.3 * x[:, 1] + x[:, 3]
    d = np.where(a + 0.5 > 5, a, a + 0.5)
    vals.append(np.mean(Qm(x, d) - Qm(x, a)))
vals = np.array(vals)
print("RQMC 2^18: mean", vals.mean(), "sd across scrambles (typical error of ONE 2^18 rule)", vals.std(ddof=1))
_, tr = syn.make_shift_dose(50, seed=1)
print("library ate_policy[+0.5 vs natural course] =", tr["ate_policy[+0.5 vs natural course]"],
      " gap to closed form =", tr["ate_policy[+0.5 vs natural course]"] - integrate.quad(f, -20, 4.5, epsabs=1e-14)[0])
